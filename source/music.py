import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
import random
import ctypes
import sys
import atexit
import time

class NativeAudio:
 def __init__(self):
  if sys.platform != 'win32': raise RuntimeError('Native audio requires Windows.')
  self.dll=ctypes.WinDLL('winmm')
  self.send=self.dll.mciSendStringW
  self.send.argtypes=[ctypes.c_wchar_p,ctypes.c_wchar_p,ctypes.c_uint,ctypes.c_void_p]
  self.send.restype=ctypes.c_uint
  self.opened=False
  self.level=250
  atexit.register(self.stop)
 def command(self,command):
  buf=ctypes.create_unicode_buffer(512)
  code=self.send(command,buf,len(buf),None)
  if code:
   err=ctypes.create_unicode_buffer(512)
   self.dll.mciGetErrorStringW(code,err,len(err))
   raise RuntimeError(err.value or f'Windows audio error {code}')
  return buf.value
 def load(self,path):
  self.stop()
  if Path(path).suffix.lower() not in ('.mp3','.wav'): raise RuntimeError('Please select an MP3 or WAV file.')
  self.command(f'open "{path}" type mpegvideo alias safetube_music')
  self.opened=True
  self.command('set safetube_music time format milliseconds')
  self.duration=int(self.command('status safetube_music length'))/1000
 def play(self): self.command('play safetube_music from 0')
 def pause(self): self.command('pause safetube_music')
 def unpause(self): self.command('resume safetube_music')
 def set_volume(self,value):
  self.level=int(value*1000)
  if self.opened: self.command(f'setaudio safetube_music volume to {self.level}')
 def stop(self):
  if self.opened:
   try: self.command('close safetube_music')
   finally: self.opened=False
 def get_busy(self): return self.opened and self.command('status safetube_music mode').lower()!='stopped'

class Music:
 def __init__(self, app):
  self.app=app; self.root=app.root; self.ready=False; self.current=None; self.paused=False; self.auto_paused=False; self.left=False; self.status='Stopped'; self.window=None
  self.root.after(500,self.startup); self.root.after(1000,self.poll)
  self.root.bind('<FocusOut>',self.focus_out,add='+'); self.root.bind('<FocusIn>',self.focus_in,add='+')
 @property
 def cfg(self):
  s=self.app.d['settings'].setdefault('music',{} )
  for k,v in {'tracks':[],'autoplay':False,'volume':25,'mute':False,'shuffle':False,'repeat':'All','selected':''}.items(): s.setdefault(k,v)
  return s
 def init(self):
  if not self.ready:
   self.audio=NativeAudio(); self.ready=True
  return self.audio
 def volume(self):
  if self.ready: self.audio.set_volume(0 if self.cfg['mute'] else self.cfg['volume']/100)
 def startup(self):
  if getattr(self.app,'startup_pending',False) or self.current: return
  if self.cfg['autoplay'] and self.cfg['tracks']: self.play(self.cfg['selected'] or self.cfg['tracks'][0])
 def play(self,path):
  try:
   self.end_checks=0; m=self.init(); m.load(path); self.volume(); m.play(); self.end_due=time.monotonic()+m.duration; self.pause_at=None; self.current=path; self.paused=False; self.auto_paused=False; self.status='Playing'; self.cfg['selected']=path; self.app.save()
  except Exception as e:
   self.current=None; self.status='Unable to play'; messagebox.showerror('Music',str(e))
  self.refresh()
 def toggle(self):
  if not self.current:
   if self.cfg['tracks']: self.play(self.cfg['selected'] or self.cfg['tracks'][0])
   return
  if self.paused: self.resume_audio(); self.paused=False; self.status='Playing'
  else: self.pause_audio(); self.paused=True; self.status='Paused'
  self.auto_paused=False; self.refresh()
 def stop(self):
  if self.ready: self.audio.stop()
  self.current=None; self.paused=False; self.auto_paused=False; self.status='Stopped'; self.refresh()
 def step(self,delta=1,automatic=False):
  tracks=self.cfg['tracks']; available=[p for p in tracks if Path(p).is_file()]
  if not available: self.stop(); return
  if automatic and self.cfg['repeat']=='One' and self.current in available: self.play(self.current); return
  if self.cfg['shuffle'] and len(available)>1: self.play(random.choice([p for p in available if p!=self.current])); return
  i=available.index(self.current) if self.current in available else -1
  if automatic and self.cfg['repeat']=='Off' and i==len(available)-1: self.stop(); return
  self.play(available[(i+delta)%len(available)])
 def pause_audio(self):
  self.audio.pause(); self.pause_at=time.monotonic()
 def resume_audio(self):
  self.audio.unpause()
  if self.pause_at is not None: self.end_due+=time.monotonic()-self.pause_at
  self.pause_at=None
 def poll(self):
  try:
   if self.ready and self.current and not self.paused and time.monotonic()>=self.end_due:
    if self.audio.get_busy(): self.end_checks=0
    else:
     self.end_checks=getattr(self,'end_checks',0)+1
     if self.end_checks>=2: self.end_checks=0; self.step(automatic=True)
  except Exception as e:
   self.current=None; self.status='Audio error: '+str(e); self.refresh()
  finally: self.root.after(1000,self.poll)
 def watch(self):
  if self.current and not self.paused:
   self.pause_audio(); self.paused=True; self.auto_paused=True; self.left=False; self.status='Paused for video'; self.refresh()
 def focus_out(self,event):
  if self.auto_paused: self.root.after(150,self.check_left)
 def check_left(self):
  if self.auto_paused and self.root.focus_displayof() is None: self.left=True
 def focus_in(self,event):
  if self.auto_paused and self.left:
   self.resume_audio(); self.paused=False; self.auto_paused=False; self.status='Playing'; self.refresh()
 def refresh(self):
  if self.window is not None and self.window.winfo_exists(): self.info.config(text=self.status+' — '+(Path(self.current).name if self.current else 'No track playing'))
 def open(self):
  if self.window is not None and self.window.winfo_exists(): self.window.lift(); self.window.focus_force(); return
  a=self.app; w=self.window=tk.Toplevel(self.root); w.title('SafeTube — Menu music'); w.geometry('650x510'); w.configure(bg='#111116'); a.label(w,'Menu music',20).pack(pady=10)
  self.info=a.label(w,'',11,wraplength=600); self.info.pack(); self.refresh()
  box=tk.Listbox(w,bg='#202027',fg='#eeeeef',selectmode='extended',height=9); box.pack(fill='both',expand=True,padx=15,pady=8)
  def reload():
   box.delete(0,'end')
   for p in self.cfg['tracks']: box.insert('end',Path(p).name+(' (missing)' if not Path(p).is_file() else ''))
  def add():
   for p in filedialog.askopenfilenames(parent=w,filetypes=[('Audio','*.mp3 *.wav')]):
    if p not in self.cfg['tracks']: self.cfg['tracks'].append(p)
   a.save(); reload()
  def remove():
   for i in reversed(box.curselection()):
    p=self.cfg['tracks'].pop(i)
    if p==self.current: self.stop()
    if p==self.cfg['selected']: self.cfg['selected']=''
   a.save(); reload()
  def selected():
   if box.curselection(): self.play(self.cfg['tracks'][box.curselection()[0]])
  reload(); box.bind('<Double-Button-1>',lambda e:selected())
  bar=tk.Frame(w,bg='#111116'); bar.pack()
  for label,fn in [('Add music',add),('Remove',remove),('Play selected',selected),('Previous',lambda:self.step(-1)),('Play / pause',self.toggle),('Next',self.step),('Stop',self.stop)]: a.btn(bar,label,fn).pack(side='left')
  for k,label in [('autoplay','Play music on startup'),('shuffle','Shuffle tracks'),('mute','Mute')]:
   v=tk.BooleanVar(w,value=self.cfg[k]); tk.Checkbutton(w,text=label,variable=v,bg='#111116',fg='#eeeeef',selectcolor='#202027',command=lambda k=k,v=v:self.change(k,v.get())).pack(anchor='w',padx=15)
  row=tk.Frame(w,bg='#111116'); row.pack(fill='x',padx=15); a.label(row,'Volume').pack(side='left'); scale=tk.Scale(row,from_=0,to=100,orient='horizontal',bg='#111116',fg='#eeeeef',highlightthickness=0,command=lambda v:self.change('volume',int(float(v)))); scale.set(self.cfg['volume']); scale.pack(side='left',fill='x',expand=True)
  a.label(row,'Repeat').pack(side='left'); repeat=ttk.Combobox(row,values=['Off','All','One'],state='readonly',width=7); repeat.set(self.cfg['repeat']); repeat.pack(side='left'); repeat.bind('<<ComboboxSelected>>',lambda e:self.change('repeat',repeat.get()))
  a.btn(w,'Done',w.destroy).pack(pady=8)
  w.transient(self.root); w.lift(); w.focus_force()
  if self.root.attributes('-fullscreen'): w.attributes('-topmost',True)
  w.wait_visibility() if not w.winfo_viewable() else None
  w.grab_set()
  w.protocol('WM_DELETE_WINDOW',w.destroy)
  w.bind('<Escape>',lambda e:(w.destroy(),'break')[1])
 def change(self,k,v):
  self.cfg[k]=v
  if k in ('volume','mute'): self.volume()
  self.app.save()
