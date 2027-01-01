import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import json, os, uuid, random, datetime, urllib.request, urllib.parse, threading, webbrowser, subprocess, shutil
from pathlib import Path
from PIL import Image, ImageTk, ImageDraw, ImageColor, ImageOps, ImageFilter
import tkinter.font as tkfont
from music import Music
from account_ui import AccountGate
import traceback, sys
import math, time, re, html, io, hashlib, queue, tempfile
from html.parser import HTMLParser
from functools import lru_cache
from collections import OrderedDict
def alpha_brand(im):
 from PIL import ImageFont
 im=im.convert('RGBA')
 if BG==SKINS['Christmas Classic'][0]:return im
 bounds=im.getchannel('A').point(lambda a:255 if a>32 else 0).getbbox()
 if bounds:
  try:font=ImageFont.truetype('segoeuib.ttf',max(9,round(im.width*.06)))
  except OSError:font=ImageFont.load_default()
  d=ImageDraw.Draw(im); box=d.textbbox((0,0),'ALPHA',font=font); tw=box[2]-box[0]; th=box[3]-box[1]
  y=bounds[3]+2; canvas=Image.new('RGBA',(im.width,max(im.height,y+th+2))); canvas.alpha_composite(im)
  ImageDraw.Draw(canvas).text((max(0,bounds[2]-tw),y-box[1]),'ALPHA',font=font,fill=GOLD if BG==SKINS['Christmas Classic'][0] else '#168bea')
  im=canvas

 return im

VERSION="0.5.4"
UPDATE_ROOT="https://raw.githubusercontent.com/indramontesmx/SafeTube-Updates/main/"
BASE=Path(__file__).resolve().parent
DATA=Path(os.getenv('LOCALAPPDATA',str(Path.home())))/'SafeTube'; DATA.mkdir(exist_ok=True)
CACHE=DATA/'thumbnails'; CACHE.mkdir(exist_ok=True)
FILE=DATA/'library.json'
import platform, faulthandler
class ExitDiagnostics:
 def __init__(self):
  self.path=DATA/'exit-session.log'; self.fault_path=DATA/'exit-native.log'; self.lock=threading.RLock(); self.previous=''; self.closed=False
  try:
   if self.path.exists():
    prior=self.path.read_text(encoding='utf8',errors='replace')
    native=self.fault_path.read_text(encoding='utf8',errors='replace') if self.fault_path.exists() else ''
    status='Normal shutdown' if prior.rstrip().endswith('SESSION CLOSED NORMALLY') and not native.strip() and 'Suspicious modal lockout detected' not in prior else 'Unexpected or unconfirmed shutdown'
    self.previous=status+'\n'+prior+ ('\nNative fault output:\n'+native if native else '')
    if status.startswith('Unexpected') and not native:self.previous+='\nIf no exception is recorded, the exact cause is unknown (for example forced termination or power loss).'
    (DATA/'last-exit-report.txt').write_text(self.previous,encoding='utf8')
    if status=='Normal shutdown':self.previous=''
   self.path.write_text('',encoding='utf8')
   self.native=self.fault_path.open('w',encoding='utf8'); faulthandler.enable(file=self.native,all_threads=True)
  except Exception:pass
  self.record('Session started | SafeTube '+VERSION+' | '+platform.platform()+' | Python '+platform.python_version())
 def record(self,message):
  try:
   with self.lock:
    if self.closed:return
    with self.path.open('a',encoding='utf8') as f:f.write(datetime.datetime.now().astimezone().isoformat(timespec='seconds')+' '+message+'\n')
  except Exception:pass
 def error(self,kind,t,v,tb):
  self.record(kind+'\n'+''.join(traceback.format_exception(t,v,tb)))
 def finish(self):
  with self.lock:
   self.record('SESSION CLOSED NORMALLY'); self.closed=True
DIAG=None
BG='#141922'; PANEL='#242d39'; FG='#eeeeef'; BLUE='#168bea'; GOLD='#d6a052'; RED='#d38a98'
SKINS={
 'Classic':('#131318','#202027','#202027','#34343d','#168bea'),
 'Midnight Graphite':('#141922','#242d39','#303d4c','#405064','#168bea'),
 'Obsidian':('#080808','#19191b','#2c2c30','#49494d','#aaaaaa'),
 'Deep Ocean':('#081923','#102e3d','#194657','#285569','#36c5d8'),
 'Amethyst':('#171020','#292039','#40304e','#584568','#ad85ed'),
 'Ember':('#1a1412','#30241f','#49342a','#65483b','#d58b51'),
 'Azure Dream':('#091e59','#102c66','#193d83','#315da0','#75baff'),
 'Bliss':('#f7f4e9','#e9e7da','#f5f2e7','#c5cdbb','#57865c'),
 'Christmas Classic':('#10291f','#234536','#30533e','#857044','#a83e46')}
@lru_cache(maxsize=24)
def glass_overlay(w,h,radius):
 # Supersampled edge and soft, asymmetric studio-light reflections.
 k=2; W,H=w*k,h*k; r=radius*k
 layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
 # Broad studio-window reflection with a luminous diagonal bevel.
 sheen=Image.new('RGBA',(W,H)); sd=ImageDraw.Draw(sheen)
 for y in range(H):
  t=y/max(1,H-1); sd.line((0,y,W,y),fill=(235,247,255,round(5+25*(1-t)**2)))
 layer.alpha_composite(sheen)
 reflection=Image.new('RGBA',(W,H)); rd=ImageDraw.Draw(reflection)
 rd.polygon([(0,0),(int(W*.69),0),(int(W*.24),H),(0,H)],fill=(255,255,255,39))
 rd.polygon([(int(W*.70),0),(int(W*.75),0),(int(W*.30),H),(int(W*.25),H)],fill=(255,255,255,22))
 layer.alpha_composite(reflection.filter(ImageFilter.GaussianBlur(max(1,W*.008))))
 edge=Image.new('RGBA',(W,H)); ed=ImageDraw.Draw(edge)
 ed.rounded_rectangle((1,1,W-2,H-2),radius=r,outline=(255,255,255,160),width=max(2,round(W*.0015)))
 layer.alpha_composite(edge)
 # Three small reflected highlights, with a diffuse halo and narrow core.
 for x,y,rx,ry in [(r*.42,r*.42,W*.018,H*.017),(W*.29,2,W*.045,H*.009),(2,H*.35,W*.008,H*.035)]:
  halo=Image.new('RGBA',(W,H)); hd=ImageDraw.Draw(halo)
  hd.ellipse((x-rx,y-ry,x+rx,y+ry),fill=(255,255,255,175))
  layer.alpha_composite(halo.filter(ImageFilter.GaussianBlur(max(2,W*.007))))
  core=Image.new('RGBA',(W,H)); cd=ImageDraw.Draw(core)
  cd.ellipse((x-rx*.65,y-ry*.32,x+rx*.65,y+ry*.32),fill=(255,255,255,220))
  layer.alpha_composite(core.filter(ImageFilter.GaussianBlur(max(.7,W*.0015))))
 return layer.resize((w,h),Image.Resampling.LANCZOS)

def thumbnail_gloss(im,radius=7,enabled=True):
 im=im.convert('RGBA'); w,h=im.size; radius=min(radius,w//2,h//2)
 if enabled: im.alpha_composite(glass_overlay(w,h,radius))
 mask=Image.new('L',(w,h)); ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=radius,fill=255); im.putalpha(mask)
 return im

def mix(a,b,t):
 return '#%02x%02x%02x'%tuple(round(x+(y-x)*t) for x,y in zip(ImageColor.getrgb(a),ImageColor.getrgb(b)))
def set_palette(name):
 global BG,PANEL,BLUE,TOP,EDGE,HOVER,SELECT,RECESS,SEARCH_BUTTON,ACTIVE,LINK,FG,MUTED,GOLD,RED
 BG,PANEL,TOP,EDGE,BLUE=SKINS.get(name,SKINS['Midnight Graphite'])
 HOVER=mix(TOP,BLUE,.15); SELECT=mix(PANEL,BLUE,.35); RECESS=mix(BG,'#000000',.25); SEARCH_BUTTON=mix(PANEL,TOP,.35); ACTIVE=mix(PANEL,BLUE,.45); LINK=mix(BLUE,'#ffffff',.3)
 FG='#344b3a' if name=='Bliss' else '#eeeeef'; MUTED='#586b55' if name=='Bliss' else '#aaaaaa'
 GOLD='#91651d' if name=='Bliss' else '#d6a052'; RED='#a43e55' if name=='Bliss' else '#d38a98'
 if name=='Bliss': RECESS='#fffdf5'; LINK='#28623c'; SELECT='#cddbc5'; ACTIVE='#b9cdb0'
 if name=='Christmas Classic':
  FG='#f6edda'; MUTED='#d1c8ae'; GOLD='#e6bb65'; RED='#e47b7d'; LINK='#f3d17d'; SELECT='#802d35'; ACTIVE='#a83e46'; HOVER='#395a43'
set_palette('Midnight Graphite')
@lru_cache(maxsize=12)
def skin_surface(w,h,top,bottom,radius=0):
 # Static, deterministic graphite grain; generated once per surface size.
 a=ImageColor.getrgb(top); b=ImageColor.getrgb(bottom)
 im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im)
 for y in range(h):
  t=y/max(1,h-1); grain=(top!=bottom and y%4==0)
  color=tuple(max(0,min(255,round(x+(z-x)*t)+grain)) for x,z in zip(a,b))
  d.line((0,y,w,y),fill=color)
 if radius:
  mask=Image.new('L',(w,h)); ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=radius,fill=255); im.putalpha(mask)
 return im
@lru_cache(maxsize=5)
def metal_texture(w,h):
 # Supersampled staggered perforations with recessed holes and a brushed rim.
 k=3; tile=Image.new('RGB',(24*k,28*k),(23,23,24)); d=ImageDraw.Draw(tile)
 for row in range(-1,5):
  for col in range(-1,4):
   x=(col*12+(row%2)*6)*k; y=row*7*k
   d.ellipse((x-4.7*k,y-3.6*k,x+4.7*k,y+3.6*k),fill=(45,45,47))
   d.ellipse((x-4.2*k,y-3.5*k,x+4.2*k,y+2.8*k),fill=(7,7,8))
   d.arc((x-4.6*k,y-3.6*k,x+4.6*k,y+3.6*k),15,165,fill=(67,67,69),width=k)
 tile=tile.resize((24,28),Image.Resampling.LANCZOS)
 im=Image.new('RGB',(w,h));
 for y in range(0,h,28):
  for x in range(0,w,24):im.paste(tile,(x,y))
 # Broad, understated central light; dark edges keep the interface calm.
 light=Image.new('L',(w,1)); light.putdata([int(95+100*math.sin(math.pi*x/max(1,w-1))**2) for x in range(w)])
 return Image.composite(im,Image.new('RGB',(w,h),(6,6,7)),light.resize((w,h)))

@lru_cache(maxsize=12)
def subtle_metal(w,h,bg):
 return Image.blend(Image.new('RGB',(w,h),bg),metal_texture(w,h),.25)

@lru_cache(maxsize=8)
def christmas_texture(w,h,bg):
 artwork=BASE/'christmas-vintage-logo.png'
 if artwork.exists():
  with Image.open(artwork) as source:
   # Use the original dark evergreen grain, without duplicating the lettering.
   tile=source.convert('RGB').crop((0,0,150,source.height))
   surface=Image.new('RGB',(w,h),bg)
   for x in range(0,w,tile.width):
    for y in range(0,h,tile.height):
     surface.paste(tile if (x//tile.width)%2==0 else ImageOps.mirror(tile),(x,y))
   return Image.blend(surface,Image.new('RGB',(w,h),bg),.35)
 rng=random.Random(1225)
 tile=Image.new('RGB',(512,512),bg); d=ImageDraw.Draw(tile)
 base=ImageColor.getrgb(bg)
 for _ in range(18000):
  x=rng.randrange(512); y=rng.randrange(512); v=rng.randint(-12,12)
  d.point((x,y),fill=tuple(max(0,min(255,c+v)) for c in base))
 for _ in range(180):
  x=rng.randrange(512); y=rng.randrange(512); length=rng.randint(12,45); angle=rng.uniform(0,6.28)
  for j in range(7):
   t=j/7; xx=x+math.cos(angle)*length*t; yy=y+math.sin(angle)*length*t
   for side in (-1,1):
    a=angle+side*1.1; n=12*(1-t)+3
    d.line((xx,yy,xx+math.cos(a)*n,yy+math.sin(a)*n),fill=mix(bg,'#78916a',.22),width=1)
 for x,y in [(65,75),(310,210),(145,385),(440,445)]:
  for j in range(3):
   xx=x+j*7; yy=y+(j%2)*8
   d.ellipse((xx,yy,xx+7,yy+7),fill=mix(bg,'#a83e46',.55))
 for x,y in [(240,65),(420,115),(70,270),(290,430)]:
  d.line((x-5,y,x+5,y),fill=mix(bg,'#e6bb65',.45)); d.line((x,y-5,x,y+5),fill=mix(bg,'#e6bb65',.45))
 im=Image.new('RGB',(w,h),bg)
 for y in range(0,h,512):
  for x in range(0,w,512):im.paste(tile,(x,y))
 return im

class TextureFrame(tk.Frame):
 # A placed backing image does not participate in pack/grid geometry.
 def __init__(self,*args,**kwargs):
  super().__init__(*args,**kwargs)
  self._texture_label=None; self._texture_key=None
  self.bind('<Configure>',self._texture_resize,add='+')
 def _texture_resize(self,event=None):
  if event is not None and event.widget is not self:return
  bg=self.cget('bg'); w,h=self.winfo_width(),self.winfo_height()
  if BG not in (SKINS['Obsidian'][0],SKINS['Christmas Classic'][0]) or bg not in (BG,PANEL):
   if self._texture_label is not None:self._texture_label.place_forget()
   self._texture_key=None; return
  if w<2 or h<2:return
  key=(w,h,bg)
  if key==self._texture_key:return
  if self._texture_label is None:
   self._texture_label=tk.Label(self,bd=0,highlightthickness=0)
  self._texture_photo=ImageTk.PhotoImage(christmas_texture(w,h,bg) if BG==SKINS['Christmas Classic'][0] else subtle_metal(w,h,bg),master=self)
  self._texture_label.configure(image=self._texture_photo)
  self._texture_label.place(x=0,y=0,relwidth=1,relheight=1)
  self._texture_label.lower(); self._texture_key=key

class MetalCanvas(tk.Canvas):
 def __init__(self,*args,**kwargs):
  super().__init__(*args,**kwargs); self.metal_enabled=BG==SKINS['Obsidian'][0]; self.metal_size=None
  if self.metal_enabled:
   tag='SafeTubeMetal_'+str(self).replace('.','_'); self.bindtags((tag,)+self.bindtags()); self.bind_class(tag,'<Configure>',lambda e:self.paint_metal(),add='+')
   self.bind('<Destroy>',lambda e:self.unbind_class(tag,'<Configure>'),add='+')
 def paint_metal(self):
  if not self.metal_enabled:return
  w,h=self.winfo_width(),self.winfo_height()
  if w<2 or h<2:return
  if self.metal_size!=(w,h):
   self.metal_photo=ImageTk.PhotoImage(subtle_metal(w,h,BG) if getattr(self,"metal_strength",1)==.25 else metal_texture(w,h)); self.metal_size=(w,h)
  if not self.find_withtag('metal_bg'):self.create_image(0,self.canvasy(0),anchor='nw',image=self.metal_photo,tags='metal_bg')
  else:self.itemconfigure('metal_bg',image=self.metal_photo); self.coords('metal_bg',0,self.canvasy(0))
  self.tag_lower('metal_bg')
 def glass_panel(self,x,y,w,h,tags=(),radius=8):
  w,h=max(1,int(w)),max(1,int(h))
  if not hasattr(self,'glass_cache'):self.glass_cache={}
  key=(w,h,radius,PANEL)
  if key not in self.glass_cache:
   im=Image.new('RGBA',(w,h)); ImageDraw.Draw(im).rounded_rectangle((0,0,w-1,h-1),radius=radius,fill=(*ImageColor.getrgb(PANEL),128))
   self.glass_cache[key]=ImageTk.PhotoImage(im)
  return self.create_image(x,y,image=self.glass_cache[key],anchor='nw',tags=tags)
 def configure(self,cnf=None,**kw):
  if 'yscrollcommand' in kw and callable(kw['yscrollcommand']) and getattr(self,'metal_enabled',False):
   callback=kw['yscrollcommand']
   def scroll(a,b):callback(a,b); self.paint_metal()
   kw['yscrollcommand']=scroll
  return super().configure(cnf,**kw)
 config=configure
 def delete(self,*args):
  super().delete(*args)
  if 'all' in args and getattr(self,'metal_enabled',False):
   self.glass_cache={}; self.paint_metal()

def nav_icon(name,color):
 # Small antialiased line icons, independent of installed icon fonts.
 im=Image.new('RGBA',(96,96)); d=ImageDraw.Draw(im)
 def line(*pts): d.line([(int(x*4),int(y*4)) for x,y in pts],fill=color,width=7,joint='curve')
 def ellipse(x,y,X,Y): d.ellipse((x*4,y*4,X*4,Y*4),outline=color,width=7)
 def rect(x,y,X,Y): d.rounded_rectangle((x*4,y*4,X*4,Y*4),radius=8,outline=color,width=7)
 if name=='Updates':
  d.arc((12,12,84,84),35,315,fill=color,width=7); line((21,3),(21,10),(14,10))
 elif name=='Mini Search':
  ellipse(3,3,16,16); line((15,15),(22,22))
 elif name=='SafeTube Search':
  line((12,2),(21,6),(20,14),(17,19),(12,22),(7,19),(4,14),(3,6),(12,2)); line((7,12),(10,15),(17,8))
 elif name=='YouTube Search':
  rect(2,5,22,19); line((10,8),(16,12),(10,16),(10,8))
 elif name=='YouTube Creator Search':
  ellipse(4,2,12,10); d.arc((4,44,60,88),180,360,fill=color,width=7); ellipse(13,12,20,19); line((19,18),(23,22))
 elif name=='Add New Video':
  line((12,3),(12,21)); line((3,12),(21,12))
 elif name=='Music/Sound':
  line((10,17),(10,5),(21,2),(21,14)); line((10,8),(21,5))
  d.ellipse((3*4,15*4,10*4,21*4),fill=color); d.ellipse((14*4,12*4,21*4,18*4),fill=color)
 elif name=='Settings':
  pts=[]
  for i in range(8):
   for j,r in enumerate((8,10.5,10.5,8)):
    a=(i+(j-1.5)*.20)*math.pi/4; pts.append((12+r*math.cos(a),12+r*math.sin(a)))
  line(*(pts+[pts[0]])); ellipse(8,8,16,16)
 elif name=='Toggle fullscreen':
  line((3,9),(3,3),(9,3)); line((15,3),(21,3),(21,9)); line((21,15),(21,21),(15,21)); line((9,21),(3,21),(3,15))
 elif name=='Close SafeTube':
  line((13,3),(21,3),(21,22),(13,22)); line((2,22),(22,22))
  ellipse(6,2,10,6); line((8,8),(11,12),(16,11)); line((8,8),(5,13),(2,13)); line((8,8),(8,15),(4,21)); line((8,15),(13,20))
 elif name=='Shuffle Videos':
  line((3,7),(12,4),(16,15),(7,18),(3,7)); line((9,9),(19,7),(22,18),(12,21),(9,9))
  line((3,4),(7,2),(12,2)); line((10,0.8),(12,2),(10,3.5)); line((21,21),(17,23),(13,23)); line((15,21.5),(13,23),(15,23.5))
 elif name=='Reorder tabs':
  line((5,3),(5,21)); line((2,6),(5,3),(8,6)); line((2,18),(5,21),(8,18));
  for y in (5,12,19): line((11,y),(22,y))
 elif name=='Food':
  line((4,3),(4,9),(6,12),(6,22)); line((8,3),(8,9),(6,12)); line((6,3),(6,9)); line((17,3),(14,8),(14,13),(19,13),(19,3),(17,3)); line((19,13),(19,22))
 elif name=='Home':
  line((2,11),(12,3),(22,11)); line((5,10),(5,21),(10,21),(10,15),(14,15),(14,21),(19,21),(19,10))
 elif name=='Discover':
  ellipse(3,3,21,21); line((15,8),(13,14),(8,16),(10,10),(15,8))
 elif name=='Library':
  rect(2,4,22,20); line((10,8),(16,12),(10,16),(10,8))
 elif name=='Mehlist':
  ellipse(3,3,21,21); line((8,9),(8,10)); line((16,9),(16,10)); line((8,15),(16,15))
 elif name=='Blacklist':
  ellipse(3,3,21,21); line((6,6),(18,18))
 elif name=='Favourites': line((12,21),(3,12),(2,7),(5,4),(9,4),(12,8),(15,4),(19,4),(22,7),(21,12),(12,21))
 elif name=='Creators':
  ellipse(8,2,16,10); d.arc((12,44,84,92),180,360,fill=color,width=7); line((3,17),(3,21),(21,21),(21,17))
 elif name=='Top rated':
  pts=[(12+ (10 if i%2==0 else 4.5)*math.sin(i*math.pi/5),12-(10 if i%2==0 else 4.5)*math.cos(i*math.pi/5)) for i in range(10)]; line(*(pts+[pts[0]]))
 elif name=='Unrated': ellipse(3,3,21,21); line((8,12),(16,12))
 elif name in ('Watch later','Recently opened'):
  ellipse(3,3,21,21); line((12,6),(12,12),(17,15))
  if name=='Recently opened': line((2,3),(2,9),(8,9))
 elif name=='Recently added':
  rect(3,5,21,21); line((7,2),(7,7)); line((17,2),(17,7)); line((3,10),(21,10)); line((9,15),(15,15)); line((12,12),(12,18))
 elif name=='Playlists':
  for y in (5,11,17): line((3,y),(14,y))
  line((17,13),(22,17),(17,21),(17,13))
 elif name=='Quotes':
  for x in (4,14): line((x+4,5),(x,10),(x,16),(x+6,16),(x+6,10),(x,10))
 elif name=='Review':
  rect(3,3,16,22); line((6,7),(12,7)); line((6,11),(10,11)); line((11,18),(12,14),(20,6),(23,9),(15,17),(11,18)); line((18,8),(21,11))
 elif name=='Personal notes':
  rect(4,3,20,21); line((8,8),(16,8)); line((8,12),(16,12)); line((8,16),(13,16))
 elif name=='Skins':
  ellipse(3,3,21,21)
  for x,y in ((8,8),(15,7),(17,13),(8,16)): d.ellipse((x*4-5,y*4-5,x*4+5,y*4+5),fill=color)
 elif name in ('Book','Film','Game','Globe','Sun','Moon','Cloud','Mountain','Leaf','Flower','Coffee','Camera','Headphones','Pencil','Lightbulb','Gift','Flag','Diamond','Bolt','Anchor','Compass','Rocket','Planet','Eye','Key','Lock'):
  shapes={
   'Book':[(2,4),(12,7),(22,4),(22,19),(12,22),(2,19),(2,4),(12,7),(12,22)],
   'Mountain':[(2,20),(9,6),(14,15),(17,10),(22,20),(2,20)],'Leaf':[(3,21),(5,8),(21,3),(19,16),(12,20),(3,21),(16,9)],
   'Pencil':[(3,21),(5,14),(17,2),(22,7),(10,19),(3,21)],'Flag':[(5,22),(5,3),(20,3),(17,9),(20,15),(5,15)],'Diamond':[(12,2),(22,10),(12,22),(2,10),(12,2)],'Bolt':[(14,2),(4,14),(11,14),(9,22),(21,9),(14,9),(14,2)],'Rocket':[(4,20),(7,10),(15,3),(22,2),(21,9),(14,17),(4,20)],'Cloud':[(3,17),(2,12),(6,9),(9,9),(12,4),(17,5),(19,10),(22,12),(21,17),(3,17)]}
  if name in shapes:line(*shapes[name])
  elif name=='Book':pass
  elif name=='Film':rect(2,3,22,21); line((7,3),(7,21)); line((17,3),(17,21)); line((2,9),(7,9)); line((17,15),(22,15))
  elif name=='Game':rect(2,7,22,18); line((5,12),(11,12)); line((8,9),(8,15)); ellipse(15,10,18,13)
  elif name=='Globe':ellipse(2,2,22,22); ellipse(8,2,16,22); line((2,12),(22,12))
  elif name=='Sun':
   ellipse(7,7,17,17)
   for i in range(8):
    a=i*math.pi/4; line((12+8*math.cos(a),12+8*math.sin(a)),(12+11*math.cos(a),12+11*math.sin(a)))
  elif name=='Moon':d.arc((8,8,88,88),55,305,fill=color,width=7); d.arc((40,0,96,72),90,260,fill=color,width=7)
  elif name=='Flower':
   for x,y in ((8,2),(14,8),(8,14),(2,8)):ellipse(x,y,x+8,y+8)
  elif name=='Coffee':rect(3,7,17,19); d.arc((60,32,88,64),270,90,fill=color,width=7); line((2,22),(22,22))
  elif name=='Camera':rect(2,6,22,20); ellipse(8,9,16,17); line((7,6),(9,3),(15,3),(17,6))
  elif name=='Headphones':d.arc((12,8,84,84),180,360,fill=color,width=7); rect(3,11,7,21); rect(17,11,21,21)
  elif name=='Lightbulb':ellipse(5,2,19,16); line((9,16),(9,20),(15,20),(15,16)); line((10,23),(14,23))
  elif name=='Gift':rect(3,8,21,22); line((12,8),(12,22)); line((3,12),(21,12)); ellipse(5,2,12,8); ellipse(12,2,19,8)
  elif name=='Anchor':ellipse(9,2,15,8); line((12,8),(12,22)); line((7,11),(17,11)); line((2,15),(5,20),(12,22),(19,20),(22,15))
  elif name=='Compass':ellipse(2,2,22,22); line((16,7),(14,14),(7,17),(10,10),(16,7))
  elif name=='Planet':ellipse(5,5,19,19); line((2,17),(5,12),(19,6),(22,7),(19,12),(5,18),(2,17))
  elif name=='Eye':line((2,12),(7,6),(12,4),(17,6),(22,12),(17,18),(12,20),(7,18),(2,12)); ellipse(8,8,16,16)
  elif name=='Key':ellipse(2,3,12,13); line((10,11),(22,22),(22,17),(18,17))
  elif name=='Lock':rect(4,10,20,22); d.arc((28,4,68,60),180,360,fill=color,width=7); line((12,14),(12,18))
 return ImageTk.PhotoImage(im.resize((24,24),Image.Resampling.LANCZOS))
class DarkScrollbar(tk.Canvas):
 def __init__(self,parent,orient='vertical',command=None):
  super().__init__(parent,width=14,bg=BG,highlightthickness=0,bd=0)
  self.command=command; self.first=0.; self.last=1.; self.drag=None; self.hover=False
  self.bind('<Configure>',lambda e:self.paint()); self.bind('<Enter>',self.enter); self.bind('<Leave>',self.leave)
  self.bind('<Button-1>',self.press); self.bind('<B1-Motion>',self.motion); self.bind('<ButtonRelease-1>',self.release)
 def bounds(self):
  h=max(1,self.winfo_height()-8); length=min(h,max(24,h*(self.last-self.first))); travel=h-length
  top=4+travel*self.first/max(1e-9,1-self.last+self.first)
  return top,top+length,travel
 def paint(self):
  self.delete('all'); h=self.winfo_height(); self.create_rectangle(2,0,12,h,fill=RECESS,outline='')
  if self.last-self.first>=.999999: return
  a,b,_=self.bounds(); color=BLUE if self.hover or self.drag is not None else '#555560'; r=min(4,(b-a)/2)
  self.create_rectangle(3,a+r,11,b-r,fill=color,outline=''); self.create_oval(3,a,11,a+2*r,fill=color,outline=''); self.create_oval(3,b-2*r,11,b,fill=color,outline='')
 def set(self,first,last):
  self.first=float(first); self.last=float(last); self.paint()
 def enter(self,e): self.hover=True; self.paint()
 def leave(self,e): self.hover=False; self.paint()
 def press(self,e):
  if self.last-self.first>=.999999: return
  a,b,_=self.bounds()
  if a<=e.y<=b: self.drag=e.y-a; self.paint()
  elif self.command: self.command('scroll',-1 if e.y<a else 1,'pages')
 def motion(self,e):
  if self.drag is None or not self.command: return
  _,_,travel=self.bounds()
  if travel>0: self.command('moveto',max(0,min(1,(e.y-self.drag-4)/travel))*(1-self.last+self.first))
 def release(self,e): self.drag=None; self.paint()
def uid(): return str(uuid.uuid4())
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def date(s): return datetime.datetime.fromisoformat(s).astimezone().strftime('%d/%m/%Y')
def quote_parts(q):
 if isinstance(q,dict): return q.get('text',''),q.get('author','')
 text,sep,author=q.rpartition(' — ')
 if not sep: text,author=q,''
 return text.strip().strip('"“”'),author.strip()
def quote_display(q):
 if isinstance(q,str): return q
 text,author=quote_parts(q)
 return '“'+text+'”'+(' — '+author if author else '')
def duration_seconds(value):
 if isinstance(value,(int,float)): return max(0,int(value))
 value=str(value or '').strip()
 if re.fullmatch(r'\d+(?::\d{1,2}){0,2}',value):
  n=0
  for part in value.split(':'): n=n*60+int(part)
  return n
 m=re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',value)
 if m:return sum(int(x or 0)*k for x,k in zip(m.groups(),(3600,60,1)))
 return 0
def duration_label(value,long=False):
 n=duration_seconds(value)
 if not n:return str(value or '') if long else ''
 h,r=divmod(n,3600); m,sec=divmod(r,60)
 if long:return ', '.join(f'{x} {unit}'+('s' if x!=1 else '') for x,unit in ((h,'hour'),(m,'minute'),(sec,'second')) if x)
 return f'{h}:{m:02}:{sec:02}' if h else f'{m}:{sec:02}'
def extract_duration(raw,video_id):
 # Prefer metadata belonging to the requested video, not recommendations.
 for match in re.finditer(r'"videoDetails"\s*:\s*',raw):
  try:
   details,_=json.JSONDecoder().raw_decode(raw[match.end():])
   if details.get('videoId')==video_id and duration_seconds(details.get('lengthSeconds')):
    return duration_label(details['lengthSeconds'])
  except (ValueError,AttributeError):pass
 for match in re.finditer(r'<meta\b[^>]*>',raw,re.I):
  tag=match[0]
  if re.search(r'itemprop=["\']duration["\']',tag,re.I):
   m=re.search(r'content=["\']([^"\']+)',tag,re.I)
   if m and duration_seconds(m[1]):return duration_label(m[1])
 # The watch page can expose duration in the matching player microformat.
 for match in re.finditer(r'"playerMicroformatRenderer"\s*:\s*',raw):
  try:
   details,_=json.JSONDecoder().raw_decode(raw[match.end():])
   embed=details.get('embed',{}).get('iframeUrl','')
   if '/embed/'+video_id in embed and duration_seconds(details.get('lengthSeconds')):
    return duration_label(details['lengthSeconds'])
  except (ValueError,AttributeError):pass
 # JSON-LD VideoObject is another source, when explicitly tied to this video.
 for match in re.finditer(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',raw,re.I|re.S):
  try:
   obj=json.loads(match[1]); objects=obj if isinstance(obj,list) else [obj]
   for item in objects:
    if isinstance(item,dict) and item.get('@type')=='VideoObject' and any(video_id in str(item.get(k,'')) for k in ('embedUrl','url','contentUrl','@id')) and duration_seconds(item.get('duration')):
     return duration_label(item['duration'])
  except (ValueError,AttributeError):pass
 return ''
def fetch_duration(video_id):
 for url in ('https://www.youtube.com/watch?v='+video_id+'&hl=en', 'https://www.youtube.com/embed/'+video_id+'?hl=en', 'https://m.youtube.com/watch?v='+video_id+'&hl=en'):
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36','Accept-Language':'en-US,en;q=0.9'})
   with urllib.request.urlopen(req,timeout=10) as response: raw=response.read(12000000).decode('utf8','replace')
   value=extract_duration(raw,video_id)
   if value:return value
  except Exception:pass
 # Independent metadata extractor; never download media.
 try:
  import yt_dlp
  with yt_dlp.YoutubeDL({'quiet':True,'no_warnings':True,'skip_download':True,'noplaylist':True,'socket_timeout':10,'retries':1,'extractor_retries':1}) as ydl:
   info=ydl.extract_info('https://www.youtube.com/watch?v='+video_id,download=False)
   if info and info.get('id')==video_id and duration_seconds(info.get('duration')):return duration_label(info['duration'])
 except Exception:pass
 return ''
def rental_badge(c,v,x,y,tags):
 if not isinstance(v.get('rental_until'),(int,float)) or v['rental_until']<=time.time():return
 item=c.create_text(x+5,y-4,text='R',anchor='sw',font=('Segoe UI',9,'bold'),fill='white',tags=tags)
 bounds=c.bbox(item)
 if bounds is None:return
 a,b,d,e=bounds; bg=c.create_rectangle(a-4,b-2,d+4,e+2,fill='#151515',outline='',tags=tags); c.tag_lower(bg,item)
def duration_badge(c,v,x,y,tags):
 text=duration_label(v.get('duration'))
 if not text:return
 item=c.create_text(x-5,y-4,text=text,anchor='se',font=('Segoe UI',9,'bold'),fill='white',tags=tags)
 bounds=c.bbox(item)
 if bounds is None:return
 a,b,d,e=bounds; bg=c.create_rectangle(a-4,b-2,d+4,e+2,fill='#151515',outline='',tags=tags); c.tag_lower(bg,item)
def rating(v):
 e=v.get('entries',[]); return sum(x['rating'] for x in e)/len(e) if e else 0
@lru_cache(maxsize=512)
def star_image(r, size, bg, opacity=1):
 scale=3; h=size*scale; w=5*(h+scale*2)-scale*2
 out=Image.new('RGB',(w,h),bg)
 for i in range(5):
  mask=Image.new('L',(h,h)); d=ImageDraw.Draw(mask)
  pts=[(h/2+math.cos(-math.pi/2+j*math.pi/5)*(h*.47 if j%2==0 else h*.21),h/2+math.sin(-math.pi/2+j*math.pi/5)*(h*.47 if j%2==0 else h*.21)) for j in range(10)]
  d.polygon(pts,fill=255)
  tile=Image.new('RGB',(h,h),'#44444a'); draw=ImageDraw.Draw(tile)
  colors=['#ffe0e0','#d67c85','#982f43'] if r>5 else ['#ffe4a0','#d9a052','#982f43']
  fill=max(0,min(1,r-i)); limit=round(h*fill)
  if limit:
   for y in range(h):
    t=y/max(1,h-1)*2; k=min(1,int(t)); f=t-k; c=tuple(round(a+(b-a)*f) for a,b in zip(ImageColor.getrgb(colors[k]),ImageColor.getrgb(colors[k+1])))
    draw.line((0,y,limit-1,y),fill=c)
  out.paste(tile,(i*(h+scale*2),0),mask)
 out=out.resize((w//scale,size),Image.Resampling.LANCZOS)
 return Image.blend(Image.new('RGB',out.size,bg),out,opacity)
def videoid(url):
 p=urllib.parse.urlparse(url); h=(p.hostname or '').lower(); parts=p.path.strip('/').split('/')
 if h=='youtu.be': x=parts[0]
 elif h in ('youtube.com','www.youtube.com','m.youtube.com'): x=urllib.parse.parse_qs(p.query).get('v',[''])[0] or (parts[1] if len(parts)>1 and parts[0] in ('shorts','live','embed') else '')
 else: x=''
 import re
 return x if re.fullmatch(r'[A-Za-z0-9_-]{11}',x) else None
thumbnail_write_lock=threading.Lock()
def store_thumbnail_if_better(x,raw):
 path=CACHE/(x+'.jpg')
 with Image.open(io.BytesIO(raw)) as im:
  im.load(); score=im.width*im.height
 with thumbnail_write_lock:
  try:
   with Image.open(path) as existing:
    existing.load()
    if existing.width*existing.height>=score:return False
  except Exception:pass
  tmp=path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
  try:
   tmp.write_bytes(raw); tmp.replace(path); return True
  finally:tmp.unlink(missing_ok=True)
def upgrade_thumbnail(x):
 if not re.fullmatch(r'[A-Za-z0-9_-]{11}',x): return False
 path=CACHE/(x+'.jpg'); best=0; payload=None
 try:
  with Image.open(path) as im: best=im.width*im.height
 except Exception: pass
 for variant in ('maxresdefault','sddefault','hqdefault','mqdefault','default'):
  try:
   req=urllib.request.Request('https://i.ytimg.com/vi/'+x+'/'+variant+'.jpg',headers={'User-Agent':'Mozilla/5.0'})
   with urllib.request.urlopen(req,timeout=8) as r: raw=r.read(12000000)
   with Image.open(io.BytesIO(raw)) as im:
    im.load(); w,h=im.size
    if variant!='default' and (w<=120 or h<=90): continue
    if w*h>best: best=w*h; payload=raw
   if variant=='maxresdefault' and w>=1280 and h>=720: break
  except Exception: continue
 if payload is None: return False
 return store_thumbnail_if_better(x,payload)
class ChannelMeta(HTMLParser):
 def __init__(self): super().__init__(); self.meta={}
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta': self.meta[a.get('property') or a.get('name') or a.get('itemprop','')]=a.get('content','')
  if tag=='link' and a.get('rel')=='canonical': self.meta['canonical']=a.get('href','')
def channel_url(url):
 p=urllib.parse.urlparse(url.strip()); parts=p.path.strip('/').split('/')
 if p.scheme!='https' or p.hostname not in ('youtube.com','www.youtube.com','m.youtube.com'): raise ValueError('Paste a full HTTPS YouTube creator URL.')
 if parts[0].startswith('@') and len(parts[0])>1: path=parts[0]
 elif len(parts)>1 and parts[0] in ('channel','c','user') and parts[1]: path='/'.join(parts[:2])
 else: raise ValueError('Use a creator channel URL, not a video URL.')
 return 'https://www.youtube.com/'+path
def fetch_creator_page(url):
 url=channel_url(url); req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Accept-Language':'en-US,en;q=0.8'})
 with urllib.request.urlopen(req,timeout=15) as r: raw=r.read(8000000).decode('utf8','replace')
 parser=ChannelMeta(); parser.feed(raw); m=parser.meta
 name=m.get('og:title') or m.get('title'); avatar=m.get('og:image') or m.get('thumbnailUrl'); canonical=m.get('canonical') or m.get('og:url') or url
 match=re.search(r'"externalId"\s*:\s*"(UC[A-Za-z0-9_-]{22})"',raw) or re.search(r'/channel/(UC[A-Za-z0-9_-]{22})',canonical)
 cid=match.group(1) if match else ''
 if not name or name.lower() in ('youtube','before you continue to youtube'): raise ValueError('YouTube did not return creator metadata. Try again or add the creator manually.')
 result={'id':uid(),'name':name,'url':url,'channel_id':cid,'aliases':[url,canonical],'avatar':''}
 if avatar and urllib.parse.urlparse(avatar).hostname in ('yt3.googleusercontent.com','yt3.ggpht.com','i.ytimg.com'):
  try:
   with urllib.request.urlopen(avatar,timeout=12) as r:
     total=int(r.headers.get('Content-Length') or 0); data=bytearray()
     while True:
      chunk=r.read(16384)
      if not chunk:break
      data.extend(chunk)
      if len(data)>4000000:raise ValueError('Update too large')
      data=bytes(data)
   import base64
   with Image.open(io.BytesIO(data)) as im:
    im=ImageOps.fit(im.convert('RGB'),(128,128)); b=io.BytesIO(); im.save(b,format='PNG'); result['avatar']=base64.b64encode(b.getvalue()).decode('ascii')
  except Exception: pass
 return result
SORT_OPTIONS=('Title: A–Z','Title: Z–A','Date added: newest first','Date added: oldest first','Rating: highest first','Rating: lowest first','Last opened: newest first','Last opened: oldest first','Creator: A–Z','Creator: Z–A')
def sort_library(videos,option):
 title=lambda v:v.get('title','').casefold()
 ordered=sorted(videos,key=title)
 if option==SORT_OPTIONS[1]: return sorted(ordered,key=title,reverse=True)
 if option in SORT_OPTIONS[2:4]: return sorted(ordered,key=lambda v:v.get('created') or '',reverse=option==SORT_OPTIONS[2])
 if option in SORT_OPTIONS[4:6]:
  rated=[v for v in ordered if rating(v)]; unrated=[v for v in ordered if not rating(v)]
  return sorted(rated,key=rating,reverse=option==SORT_OPTIONS[4])+unrated
 if option in SORT_OPTIONS[6:8]:
  opened=[v for v in ordered if v.get('opened')]; unopened=[v for v in ordered if not v.get('opened')]
  return sorted(opened,key=lambda v:v['opened'],reverse=option==SORT_OPTIONS[6])+unopened
 if option in SORT_OPTIONS[8:10]:
  named=[v for v in ordered if v.get('channel')]; unnamed=[v for v in ordered if not v.get('channel')]
  return sorted(named,key=lambda v:v['channel'].casefold(),reverse=option==SORT_OPTIONS[9])+unnamed
 return ordered
def read_api_key():
 try:return (DATA/'youtube-api-key.txt').read_text(encoding='utf8').strip()
 except OSError:return ''
def youtube_api(key,endpoint,**params):
 from urllib.error import HTTPError
 params['key']=key
 url='https://www.googleapis.com/youtube/v3/'+endpoint+'?'+urllib.parse.urlencode(params)
 try:
  with urllib.request.urlopen(url,timeout=15) as r:return json.load(r)
 except HTTPError as e:
  raise ValueError(f'YouTube API returned HTTP {e.code}. Check your API key, API activation and quota.') from None
 except Exception:raise ValueError('Unable to connect to YouTube. Check your internet connection.') from None
def fetch_creator(url,known_id=''):
 url=channel_url(url); key=read_api_key(); fallback=None
 if key:
  try:
   path=urllib.parse.unquote(urllib.parse.urlparse(url).path)
   if re.fullmatch(r'UC[A-Za-z0-9_-]{22}',known_id):params={'id':known_id}
   elif path.startswith('/@'):params={'forHandle':path[1:]}
   elif path.startswith('/user/'):params={'forUsername':path.split('/')[-1]}
   elif path.startswith('/channel/'):params={'id':path.split('/')[-1]}
   else:
    fallback=fetch_creator_page(url); params={'id':fallback['channel_id']}
   rows=youtube_api(key,'channels',part='snippet,statistics',**params).get('items',[])
   if rows:
    import base64
    row=rows[0]; sn=row['snippet']; cid=row['id']; stats=row.get('statistics',{})
    result={'id':uid(),'name':sn['title'],'url':url,'channel_id':cid,'aliases':[url,'https://www.youtube.com/channel/'+cid],'avatar':''}
    if not stats.get('hiddenSubscriberCount') and 'subscriberCount' in stats:result['subscriber_count']=int(stats['subscriberCount'])
    for size in ('high','medium','default'):
     try:
      image_url=sn.get('thumbnails',{}).get(size,{}).get('url','')
      parsed=urllib.parse.urlparse(image_url)
      if parsed.scheme!='https' or parsed.hostname not in ('yt3.googleusercontent.com','yt3.ggpht.com','i.ytimg.com'):continue
      req=urllib.request.Request(image_url,headers={'User-Agent':'Mozilla/5.0'})
      with urllib.request.urlopen(req,timeout=12) as response:data=response.read(4000001)
      if len(data)>4000000:continue
      with Image.open(io.BytesIO(data)) as im:
       buf=io.BytesIO(); ImageOps.fit(im.convert('RGB'),(128,128)).save(buf,format='PNG'); result['avatar']=base64.b64encode(buf.getvalue()).decode('ascii')
      break
     except Exception:continue
    if not result['avatar']:
     try:result['avatar']=(fallback or fetch_creator_page(url)).get('avatar','')
     except Exception:pass
    return result
  except Exception:pass
 return fallback or fetch_creator_page(url)
def youtube_search(key,query,kind,page=None,creator=None,order="Latest",hover_sample=False):
 from concurrent.futures import ThreadPoolExecutor
 if creator is not None:
  cid=creator.get('channel_id','')
  if not re.fullmatch(r'UC[A-Za-z0-9_-]{22}',cid):
   url=channel_url(creator['url']); match=re.search(r'/channel/(UC[A-Za-z0-9_-]{22})',url)
   if match:cid=match.group(1)
   else:
    path=urllib.parse.urlparse(url).path
    if path.startswith('/@'): params={'forHandle':path[1:]}
    elif path.startswith('/user/'):params={'forUsername':path.split('/')[-1]}
    else:params={'id':fetch_creator(url).get('channel_id','')}
    found=youtube_api(key,'channels',part='id',**params).get('items',[])
    if not found:raise ValueError('Unable to resolve this creator’s YouTube channel.')
    cid=found[0]['id']
  if query and query!=creator['name'] and order!='Oldest':
   raw=youtube_api(key,'search',part='snippet',channelId=cid,type='video',q=query,order={'Latest':'date','Popular':'viewCount','Oldest':'date'}.get(order,'date'),maxResults=25,**({'pageToken':page} if page else {}))
  elif order=='Latest':
   channels=youtube_api(key,'channels',part='contentDetails',id=cid).get('items',[])
   if not channels:raise ValueError('YouTube channel unavailable.')
   uploads=channels[0]['contentDetails']['relatedPlaylists']['uploads']
   raw=youtube_api(key,'playlistItems',part='snippet',playlistId=uploads,maxResults=25,**({'pageToken':page} if page else {}))
   for entry in raw.get('items',[]):
    sn=entry.get('snippet',{}); entry['id']={'videoId':sn.get('resourceId',{}).get('videoId','')}; sn['channelId']=cid; sn['channelTitle']=sn.get('videoOwnerChannelTitle') or creator['name']
  else:
   # Search supports popularity but not ascending date. For oldest, enumerate
   # uploads once and paginate the reversed chronological collection locally.
   if order=='Popular':
    raw=youtube_api(key,'search',part='snippet',channelId=cid,type='video',order='viewCount',maxResults=25,**({'pageToken':page} if page else {}))
   else:
    if not isinstance(page,tuple):
     channels=youtube_api(key,'channels',part='contentDetails',id=cid).get('items',[])
     if not channels:raise ValueError('YouTube channel unavailable.')
     uploads=channels[0]['contentDetails']['relatedPlaylists']['uploads']; entries=[]; pt=None
     while True:
      batch=youtube_api(key,'playlistItems',part='snippet,contentDetails',playlistId=uploads,maxResults=50,**({'pageToken':pt} if pt else {})); entries.extend(batch.get('items',[])); pt=batch.get('nextPageToken')
      if not pt:break
     if query and query!=creator['name']:
      entries=[e for e in entries if all(word in (e.get('snippet',{}).get('title','')+' '+e.get('snippet',{}).get('description','')).casefold() for word in query.casefold().split())]
     entries.sort(key=lambda e:e.get('contentDetails',{}).get('videoPublishedAt') or e.get('snippet',{}).get('publishedAt',''))
     offset=0
    else:entries,offset=page
    raw={'items':entries[offset:offset+25],'nextPageToken':(entries,offset+25) if offset+25<len(entries) else None}
    for entry in raw['items']:
     sn=entry.get('snippet',{}); entry['id']={'videoId':sn.get('resourceId',{}).get('videoId','')}; sn['channelId']=cid; sn['channelTitle']=sn.get('videoOwnerChannelTitle') or creator['name']

 else:
  raw=youtube_api(key,'search',part='snippet',q=query,type=kind,maxResults=25,**({'pageToken':page} if page else {}))
 rows=[]
 for entry in raw.get('items',[]):
  ident=entry.get('id',{}).get(kind+'Id',''); sn=entry.get('snippet',{})
  if not re.fullmatch(r'[A-Za-z0-9_-]{11}' if kind=='video' else r'UC[A-Za-z0-9_-]{22}',ident):continue
  rows.append({'id':ident,'title':html.unescape(sn.get('title','')),'channel':html.unescape(sn.get('channelTitle','')),'channel_id':sn.get('channelId',''),'description':html.unescape(sn.get('description','')),'duration':'','thumbnails':sn.get('thumbnails',{})})
 if rows:
  details=youtube_api(key,'videos' if kind=='video' else 'channels',part='snippet,contentDetails,statistics' if kind=='video' else 'snippet,statistics',id=','.join(x['id'] for x in rows))
  lookup={x['id']:x for x in details.get('items',[])}
  for row in rows:
   detail=lookup.get(row['id'],{}); row['duration']=detail.get('contentDetails',{}).get('duration',''); row['thumbnails']=detail.get('snippet',{}).get('thumbnails') or row['thumbnails']
   if kind=='video':
    row['view_count']=detail.get('statistics',{}).get('viewCount'); row['upload_date']=detail.get('snippet',{}).get('publishedAt','')
   if kind=='channel':
    stats=detail.get('statistics',{})
    if not stats.get('hiddenSubscriberCount'):row['subscriber_count']=stats.get('subscriberCount')
   if kind=='video' and 'description' in detail.get('snippet',{}):
    row['description']=detail['snippet']['description']; row['description_complete']=True
 def image(row):
  for size in ('maxres','standard','high','medium','default'):
   url=row['thumbnails'].get(size,{}).get('url',''); parsed=urllib.parse.urlparse(url)
   if parsed.scheme!='https' or parsed.hostname not in ('i.ytimg.com','yt3.ggpht.com','yt3.googleusercontent.com'):continue
   try:
    with urllib.request.urlopen(url,timeout=6) as r:row['image']=r.read(4000000)
    break
   except Exception:continue
  return row
 if hover_sample:
  rows=[row for row in rows if row['id'] in lookup] if rows else []
  return rows,raw.get('nextPageToken')
 with ThreadPoolExecutor(max_workers=6) as pool:return list(pool.map(image,rows)),raw.get('nextPageToken')
def relative_upload_date(raw):
 uploaded=datetime.date.fromisoformat(raw[:10]); today=datetime.date.today()
 days=max(0,(today-uploaded).days)
 months=max(0,(today.year-uploaded.year)*12+today.month-uploaded.month-(today.day<uploaded.day))
 if months>=12: count,unit=months//12,'year'
 elif months>=1: count,unit=months,'month'
 elif days>=7: count,unit=days//7,'week'
 elif days>=1: count,unit=days,'day'
 else:return 'Today'
 return f'{count} {unit}{"s" if count!=1 else ""} ago'
def creator_video_dates(v):
 try:uploaded=relative_upload_date(v.get('upload_date') or '')
 except (ValueError,TypeError):uploaded='Unknown'
 try:added=date(v.get('created') or '')
 except (ValueError,TypeError):added='Unknown'
 return 'Uploaded: '+uploaded,'Added: '+added
def creator_date_key(v,field):
 try:
  raw=v.get(field) or ''
  return datetime.datetime.fromisoformat(raw.replace('Z','+00:00')).timestamp()
 except (ValueError,TypeError,OverflowError,OSError):return None
def subscriber_text(n):
 if n is None:return 'Subscriber count unavailable'
 return discovery_stats({'view_count':n}).split(' · ')[0].replace(' views',' subscribers').replace(' view',' subscriber')
def fetch_subscribers(key,c):
 cid=c.get('channel_id',''); path=urllib.parse.urlparse(channel_url(c['url'])).path
 if re.fullmatch(r'UC[A-Za-z0-9_-]{22}',cid):params={'id':cid}
 elif path.startswith('/@'):params={'forHandle':path[1:]}
 elif path.startswith('/user/'):params={'forUsername':path.split('/')[-1]}
 elif path.startswith('/channel/'):params={'id':path.split('/')[-1]}
 else:params={'id':fetch_creator(c['url']).get('channel_id','')}
 items=youtube_api(key,'channels',part='statistics',**params).get('items',[])
 if not items:raise ValueError('Channel unavailable')
 stats=items[0].get('statistics',{})
 return None if stats.get('hiddenSubscriberCount') else int(stats['subscriberCount'])
def discovery_stats(item):
 parts=[]
 try:
  n=int(item.get('view_count')); value=str(n)
  for divisor,suffix in ((1000000000,'B'),(1000000,'M'),(1000,'K')):
   if n>=divisor:
    scaled=n/divisor
    value=(('{:.1f}'.format(scaled)).rstrip('0').rstrip('.') if scaled<10 else str(int(scaled+0.5)))+suffix
    if value=='1000K':value='1M'
    if value=='1000M':value='1B'
    break
  parts.append(value+(' view' if n==1 else ' views'))
 except (ValueError,TypeError):pass
 try:parts.append(relative_upload_date(item.get('upload_date','')))
 except (ValueError,TypeError):pass
 return ' · '.join(parts)
class App:
 def __init__(self,root):
  self.root=root; root.withdraw();
  self.compact_display=root.winfo_screenheight()<=800
  if self.compact_display: root.tk.call('tk','scaling',1.0)
  root.title('SafeTube '+VERSION); root.geometry(f'{min(1100,root.winfo_screenwidth()-40)}x{min(780,root.winfo_screenheight()-100)}'); root.configure(bg=BG)
  self.d={'schema_version':1,'videos':[],'settings':{'cols':3,'rows':2,'seconds':60,'fade':2,'quote_seconds':300,'quote_fade':2,'browser':'','welcome':True,'startup_intro':True,'end':'stop','display_mode':'Windowed','startup_fullscreen':False},'quotes':[],'playlists':[],'cycle':[],'page':0}
  if FILE.exists():
   try:
    old=json.loads(FILE.read_text(encoding='utf8')); self.d['settings'].update(old.pop('settings',{})); self.d.update(old)
   except Exception as e: messagebox.showerror('Library error',str(e)); root.destroy(); return
  if not self.d['settings'].get('list_redraw_fix_0240') or '--safe-start' in sys.argv:
   self.d['settings']['library_view']='Wall'; self.d['settings']['list_redraw_fix_0240']=True
  st=self.d['settings']
  if not st.get('discover_fit_0420'):
   st['home_columns']=4; st['home_view']='Wall'; st['discover_fit_0420']=True
  for key in ('home_view','all_videos_view'):
   st.setdefault(key,st.get('library_view','Wall'))
   if '--safe-start' in sys.argv:st[key]='Wall'
  self.skin=self.d['settings'].get('skin','Obsidian'); self.skin=self.skin if self.skin in ('Obsidian','Christmas Classic') else 'Obsidian'; self.d['settings']['skin']=self.skin; set_palette(self.skin); root.configure(bg=BG)
  self.images=[]; self.thumb_cache=OrderedDict(); self.star_cache=OrderedDict(); self.active_canvas=None; self.token=0; self.view='Home'; self.query=''; self.search_mode='SafeTube Search'; self.search_drafts={}; self.discovery_sessions={}; self.quote_order=[]; self.quote_current=None; self.quote_phase="hold"; self.quote_since=time.monotonic(); self.quote_label=None; self.quote_opacity=1; self.quote_motto=True; self.quote_waiting_for_welcome=bool(self.d['settings']['welcome'] or self.d['settings'].get('startup_intro',True)); self.startup_pending=bool(self.d['settings'].get('startup_intro',True))
  self.account=AccountGate(root,DATA)
  if not self.account.gate():
   root.destroy(); return
  root.bind('<<SafeTubeSignOut>>',lambda e:self.close())
  self.header=TextureFrame(root,bg=BG); self.header.pack(fill='x',padx=16,pady=8)
  try:
   self.load_logo(); self.logo_label=tk.Label(self.header,image=self.logo,bg=BG); self.logo_label.pack(side='left')
  except Exception: self.label(self.header,'SafeTube',22).pack(side='left')
  self.header_clock=tk.Label(self.header,bg=BG,fg=FG,font=('Segoe UI',11),anchor='w',padx=0,pady=0)
  self.header_clock.pack(side='left',padx=(30,8))
  self.tick_header_clock()
  self.account.attach(self.header,self)
  self.icon_btn(self.header,'Settings',self.settings).pack(side='right',padx=3); self.icon_btn(self.header,'Music/Sound',lambda:self.music.open()).pack(side='right',padx=3); self.icon_btn(self.header,'Add New Video',self.import_dialog).pack(side='right',padx=3)
  self.footer=TextureFrame(root,bg=BG); self.footer.pack(side='bottom',fill='x',padx=15,pady=(2,8))
  self.icon_btn(self.footer,'Close SafeTube',self.close).pack(side='right')
  self.icon_btn(self.footer,'Toggle fullscreen',self.toggle_fullscreen,tooltip='Toggle fullscreen / windowed (F11)').pack(side='right',padx=(0,28))
  self.version_label=tk.Label(self.footer,text='v'+VERSION,bg=BG,fg='#ffffff',font=('Segoe UI',10),anchor='w'); self.version_label.place(x=0,rely=0.5,anchor='w'); self.version_label.lift()
  self.home_footer_widgets=[]; self.home_seen=set(); self.home_rotation_active=False
  self.spotlight=None; self.spotlight_job=None; self.spotlight_hide_job=None; self.spotlight_anim_job=None; self.spotlight_seen=set(); self.spotlight_last=None
  self.nav=TextureFrame(root,bg=PANEL,highlightbackground=EDGE,highlightthickness=1); self.nav_buttons={}; self.nav.pack(side='left',fill='y',padx=(10,0),pady=5)
  self.nav_canvas=tk.Canvas(self.nav,bg=PANEL,highlightthickness=0,width=224,yscrollincrement=16)
  self.nav_scroll=DarkScrollbar(self.nav,orient='vertical',command=self.nav_canvas.yview)
  self.nav_canvas.configure(yscrollcommand=self.nav_scroll.set)
  self.nav_list=TextureFrame(self.nav_canvas,bg=PANEL); self.nav_window=self.nav_canvas.create_window(0,0,window=self.nav_list,anchor='nw')
  self.nav_list.bind('<Configure>',lambda e:self.nav_canvas.configure(scrollregion=self.nav_canvas.bbox('all')),add='+')
  self.nav_canvas.bind('<Configure>',lambda e:self.nav_canvas.itemconfigure(self.nav_window,width=e.width),add='+')
  for name in ['Home','Discover','Library','Blacklist','Mehlist','Favourites','Creators','Friends','Top rated','Unrated','Watch later','Rented videos','Recently added','Recently opened','Playlists','Quotes','Personal notes','Skins','Updates']:
   button=self.btn(self.nav_list,name,lambda n=name:self.show(n)); button.configure(font=self.sidebar_font(),anchor='w',compound='left',width=208,padx=12,pady=3 if self.compact_display else 7); button.pack(fill='x',padx=6,pady=2); self.nav_buttons[name]=button
  self.nav_edit=False; self.nav_drag=None
  self.nav_toggle=self.icon_btn(self.nav,'Reorder tabs',self.toggle_nav_edit,'Reorder sidebar tabs'); self.nav_toggle.pack(side='bottom',anchor='w',padx=6,pady=5)
  self.nav_scroll.pack(side='right',fill='y'); self.nav_canvas.pack(side='left',fill='both',expand=True)
  for name,b in self.nav_buttons.items():
   b.bind('<ButtonPress-1>',lambda e,n=name:self.nav_press(e,n)); b.bind('<B1-Motion>',self.nav_motion); b.bind('<ButtonRelease-1>',self.nav_release)
  self.restore_nav_order(); self.refresh_nav_icons()
  self.main=TextureFrame(root,bg=BG); self.main.pack(side='left',fill='both',expand=True,padx=15,pady=5)
  root.bind('<Left>',lambda e:self.gallery_key(e,-1),add='+'); root.bind('<Right>',lambda e:self.gallery_key(e,1),add='+')
  root.bind_all('<MouseWheel>',self.wheel,add='+'); root.bind_all('<Button-4>',self.wheel,add='+'); root.bind_all('<Button-5>',self.wheel,add='+'); root.protocol('WM_DELETE_WINDOW',self.close)
  self.music=Music(self)
  root.after(12000,self.start_duration_backfill)
  root.update_idletasks(); self.window_geometry=f'{min(1100,root.winfo_screenwidth()-40)}x{min(780,root.winfo_screenheight()-100)}'; self.display_mode='Windowed'; self.home_revealed=False
  root.bind_all('<Control-w>',self.close_shortcut,add='+'); root.bind_all('<Control-W>',self.close_shortcut,add='+'); root.bind('<F11>',self.toggle_fullscreen); root.bind('<Escape>',self.exit_fullscreen)
  self.quote_since=time.monotonic(); self.quote_tick()
  if self.d['settings'].get('startup_intro',True):
   root.after(0,self.start_intro)
  elif self.d['settings']['welcome']: root.after(0,self.welcome)
  else: root.after(0,self.reveal_home)
 def refresh_header_clock(self):
  now=datetime.datetime.now()
  clock=f'{now.hour % 12 or 12}:{now.minute:02d} {"AM" if now.hour < 12 else "PM"}' if self.d['settings'].get('clock_format')=='12-hour (AM/PM)' else f'{now:%H:%M}'
  stamp=f'{now:%A}, {now.day} {now:%B %Y}   ·   {clock}'
  if self.header_clock.cget('text')!=stamp:
   self.header_clock.configure(text=stamp)
 def tick_header_clock(self):
  self.refresh_header_clock()
  now=datetime.datetime.now()
  self.root.after(max(1, 60000 - now.second * 1000 - now.microsecond // 1000),self.tick_header_clock)
 def start_intro(self):
  if '--safe-start' in sys.argv:
   self.finish_intro(); return
  try:
   from intro import Intro
   self.intro=Intro(self.root,BASE/'logo.webp',self.finish_intro,self.skin,metal_texture if self.skin=='Obsidian' else None)
  except Exception:
   self.log_startup_error()
   for child in self.root.winfo_children():
    if isinstance(child,tk.Toplevel): child.destroy()
   self.finish_intro()
 def log_startup_error(self):
  try:
   with (DATA/'startup-error.log').open('a',encoding='utf8') as f: f.write(traceback.format_exc()+'\n')
  except OSError: pass
 def finish_intro(self):
  if not self.startup_pending: return
  self.startup_pending=False
  if self.d['settings']['welcome']: self.welcome()
  else: self.reveal_home()
  self.music.startup()
 def reveal_home(self):
  if self.home_revealed:return
  self.home_revealed=True
  self.root.attributes('-alpha',0.0)
  self.root.configure(bg=BG)
  self.root.geometry(self.window_geometry)
  self.show('Home')
  self.root.attributes('-topmost',False)
  self.apply_display('Fullscreen' if self.d['settings'].get('startup_fullscreen',False) else self.d['settings'].get('display_mode','Windowed'))
  self.root.deiconify()
  self.root.update_idletasks()
  self.quote_waiting_for_welcome=False; self.quote_since=time.monotonic(); self.paint_quote()
  def reveal_ready():
   self.root.update_idletasks()
   self.root.after_idle(lambda:self.root.attributes('-alpha',1.0))
  self.root.after_idle(reveal_ready)
  if DIAG and DIAG.previous:self.root.after(700,self.exit_report)
  self._modal_last=None; self._modal_bad_since=None; self._modal_heartbeat=0
  self.root.bind_all('<Control-Shift-Escape>',self.recover_modal,add='+')
  self.root.after(1000,self.modal_watchdog)
  self.music.startup()
  self.schedule_spotlight()
  self.update_busy=False; self.update_status="Ready to check for updates."; self.update_offer=None; self.update_queue=queue.Queue()
  self.root.after(200,self.update_poll); self.root.after(350,self.update_startup)
  self.root.after(5000,self.check_redemption)
 def recover_modal(self,event=None):
  try:
   grab=self.root.grab_current()
   if grab is not None:
    if DIAG:DIAG.record('Modal recovery requested | grab='+str(grab))
    grab.grab_release()
    if grab.winfo_toplevel()!=self.root:grab.winfo_toplevel().destroy()
    self.root.lift(); self.root.focus_set()
  except Exception:
   if DIAG:DIAG.record('Modal recovery failed | '+traceback.format_exc())
  return 'break'
 def modal_watchdog(self):
  try:
   now=time.monotonic(); grab=self.root.grab_current()
   if grab is not None:
    w=grab.winfo_toplevel(); x,y=w.winfo_rootx(),w.winfo_rooty(); width,height=w.winfo_width(),w.winfo_height()
    visible=bool(w.winfo_viewable()) and w.state() not in ('withdrawn','iconic')
    offscreen=x+width<=self.root.winfo_vrootx() or y+height<=self.root.winfo_vrooty() or x>=self.root.winfo_vrootx()+self.root.winfo_vrootwidth() or y>=self.root.winfo_vrooty()+self.root.winfo_vrootheight()
    title=w.title() if isinstance(w,tk.Toplevel) else 'Main window'
    state=f'grab={grab} | title={title} | visible={visible} | geometry={width}x{height}+{x}+{y} | focus={self.root.focus_get()}'
    if state!=self._modal_last and DIAG:DIAG.record('Modal state | '+state)
    self._modal_last=state
    if not visible or offscreen:
     if self._modal_bad_since is None:self._modal_bad_since=now
     elif now-self._modal_bad_since>=3:
      if DIAG:DIAG.record('Suspicious modal lockout detected | '+state)
      if w!=self.root:
       w.geometry('+%d+%d'%(self.root.winfo_rootx()+max(0,(self.root.winfo_width()-width)//2),self.root.winfo_rooty()+max(0,(self.root.winfo_height()-height)//2)))
       w.deiconify(); w.lift()
      self.recover_modal()
      self._modal_bad_since=None
    else:self._modal_bad_since=None
   else:
    if self._modal_last is not None and DIAG:DIAG.record('Modal grab released')
    self._modal_last=None; self._modal_bad_since=None
   if now-self._modal_heartbeat>=15:
    if DIAG:DIAG.record('Heartbeat | page: '+str(getattr(self,'view','Home')).split(':')[0]+' | '+(self._modal_last or 'no modal grab'))
    self._modal_heartbeat=now
  except Exception:
   if DIAG:DIAG.record('Modal watchdog error | '+traceback.format_exc())
  finally:self.root.after(1000,self.modal_watchdog)
 def exit_report(self):
  if not DIAG or not DIAG.previous:return
  w=tk.Toplevel(self.root); w.title('SafeTube Exit Log'); w.configure(bg=BG); w.transient(self.root)
  width=min(850,self.root.winfo_screenwidth()-60); height=min(600,self.root.winfo_screenheight()-100)
  w.geometry(f'{width}x{height}+{max(0,(w.winfo_screenwidth()-width)//2)}+{max(0,(w.winfo_screenheight()-height)//2)}')
  self.label(w,'Previous session exit log',20).pack(pady=(16,6))
  self.label(w,DIAG.previous.splitlines()[0],12,fg=MUTED).pack(pady=(0,10))
  actions=tk.Frame(w,bg=BG); actions.pack(side='bottom',fill='x',padx=16,pady=12)
  body=tk.Frame(w,bg=BG); body.pack(fill='both',expand=True,padx=16)
  sb=DarkScrollbar(body,orient='vertical'); sb.pack(side='right',fill='y')
  report=tk.Text(body,wrap='word',bg='#101010',fg='#eeeeee',insertbackground='#eeeeee',font=('Consolas',10),yscrollcommand=sb.set,height=10)
  report.pack(fill='both',expand=True); sb.configure(command=report.yview); report.insert('1.0',DIAG.previous); report.configure(state='disabled')
  def copy():
   self.root.clipboard_clear(); self.root.clipboard_append(DIAG.previous); copied.configure(text='Copied')
  copied=self.btn(actions,'Copy report',copy); copied.pack(side='left')
  self.btn(actions,'Close',w.destroy).pack(side='right'); w.bind('<Escape>',lambda e:w.destroy()); w.lift()
 def dismiss_spotlight(self):
  if self.spotlight_hide_job is not None:
   self.root.after_cancel(self.spotlight_hide_job); self.spotlight_hide_job=None
  if self.spotlight_anim_job is not None:
   self.root.after_cancel(self.spotlight_anim_job); self.spotlight_anim_job=None
  if self.spotlight is not None:
   self.spotlight.destroy(); self.spotlight=None
 def spotlight_hovered(self):
  b=self.spotlight
  if b is None:return False
  x,y=b.winfo_pointerxy()
  return b.winfo_rootx()<=x<b.winfo_rootx()+b.winfo_width() and b.winfo_rooty()<=y<b.winfo_rooty()+b.winfo_height()
 def animate_spotlight(self,opening):
  b=self.spotlight
  if b is None:return
  if self.spotlight_anim_job is not None:self.root.after_cancel(self.spotlight_anim_job)
  offsets=[24,15,7,0,-4,-2,0] if opening else [0,-3,0,8,18,36,65,110,220]
  def step(i=0):
   self.spotlight_anim_job=None
   if self.spotlight is not b:return
   if not opening and self.spotlight_hovered():
    b.place_configure(y=-6); self.spotlight_hide_job=self.root.after(250,self.expire_spotlight); return
   if i==len(offsets):
    if not opening:self.dismiss_spotlight()
    return
   b.place_configure(y=-6+offsets[i]); self.spotlight_anim_job=self.root.after(22,lambda:step(i+1))
  step()
 def expire_spotlight(self):
  self.spotlight_hide_job=None
  if self.spotlight_hovered():self.spotlight_hide_job=self.root.after(250,self.expire_spotlight)
  else:self.animate_spotlight(False)
 def schedule_spotlight(self,delay=None):
  if self.spotlight_job is not None:
   self.root.after_cancel(self.spotlight_job); self.spotlight_job=None
  if self.d['settings'].get('creator_spotlight',True):
   minutes=int(self.d['settings'].get('spotlight_minutes',15))
   self.spotlight_job=self.root.after(delay if delay is not None else max(1,minutes)*60000,self.show_spotlight)
 def show_spotlight(self):
  self.spotlight_job=None
  if not self.d['settings'].get('creator_spotlight',True):return
  self.schedule_spotlight()
  focus=self.root.focus_get()
  if not self.home_revealed or not focus or focus.winfo_toplevel()!=self.root or self.root.grab_current() or isinstance(focus,(tk.Entry,ttk.Entry,tk.Text)):return
  if self.spotlight is not None:return
  creators=[c for c in self.d.get('creators',[]) if self.view!='Creator: '+c['id'] and self.creator_stats(c)[1]>0]
  if not creators:return
  available=[c for c in creators if c['id'] not in self.spotlight_seen]
  if not available:
   self.spotlight_seen.clear(); available=creators
  alternatives=[c for c in available if c['id']!=self.spotlight_last]
  c=random.choice(alternatives or available); self.spotlight_seen.add(c['id']); self.spotlight_last=c['id']
  self.dismiss_spotlight()
  bubble=tk.Frame(self.root,bg=PANEL,highlightbackground=EDGE,highlightthickness=1,padx=12,pady=8); self.spotlight=bubble
  bubble.place(in_=self.footer,relx=1,rely=0,x=-8,y=-6,anchor='se'); bubble.lift()
  top=tk.Frame(bubble,bg=PANEL); top.pack(fill='x')
  self.label(top,'Creator Spotlight',10,bg=PANEL,fg=MUTED).pack(side='left',padx=(0,12))
  self.btn(top,'×',self.dismiss_spotlight).pack(side='right')
  avatar=self.creator_avatar(bubble,c,88,PANEL); avatar.pack(pady=(6,4))
  name=self.label(bubble,c['name'],13,bg=PANEL,wraplength=210,justify='center'); name.pack(pady=(0,5))
  def visit(event=None):
   self.dismiss_spotlight()
   if any(item['id']==c['id'] for item in self.d.get('creators',[])):self.show('Creator: '+c['id'])
  for widget in (avatar,name):
   widget.configure(cursor='hand2'); widget.bind('<Button-1>',visit)
   widget.bind('<Enter>',lambda e:name.configure(fg=BLUE)); widget.bind('<Leave>',lambda e:name.configure(fg=FG))
  self.subscriber_label(bubble,c,PANEL).pack(pady=(0,3))
  count,score=self.creator_stats(c)
  self.label(bubble,self.creator_count_text(count),10,bg=PANEL,fg=MUTED).pack(pady=(0,3))
  self.creator_rating_widget(bubble,score,15,PANEL).pack(pady=(0,4))
  self.animate_spotlight(True)
  self.spotlight_hide_job=self.root.after(12000,self.expire_spotlight)
 def check_redemption(self):
  self.root.after(30000,self.check_redemption)
  st=self.d['settings']; t=time.time()
  if not st.get('redemption_enabled',True) or t-self.d.get('redemption_last',0)<86400*int(st.get('redemption_days',1)):return
  focus=self.root.focus_get()
  if not self.home_revealed or not focus or focus.winfo_toplevel()!=self.root or self.root.grab_current() or isinstance(focus,(tk.Entry,ttk.Entry,tk.Text)) or self.spotlight is not None:return
  candidates=[v for v in self.d['videos'] if not v.get('meh') and 0<rating(v)<=2.5]
  if not candidates:return
  seen=self.d.setdefault('redemption_seen',[]); available=[v for v in candidates if v['id'] not in seen]
  if not available:seen.clear(); available=candidates
  v=random.choice(available); seen.append(v['id']); self.d['redemption_last']=t; self.save()
  bubble=tk.Frame(self.root,bg=PANEL,highlightbackground=EDGE,highlightthickness=1,padx=12,pady=8); self.spotlight=bubble
  bubble.place(in_=self.footer,relx=1,rely=0,x=-8,y=-6,anchor='se'); bubble.lift()
  top=tk.Frame(bubble,bg=PANEL); top.pack(fill='x')
  self.label(top,'Give this video another chance?',11,bg=PANEL).pack(side='left',padx=(0,8))
  self.btn(top,'×',self.dismiss_spotlight).pack(side='right')
  def visit(event=None):
   self.dismiss_spotlight()
   item=next((x for x in self.d['videos'] if x['id']==v['id']),None)
   if item and not item.get('meh') and 0<rating(item)<=2.5:self.view='Blacklist'; self.video(item)
  self.thumb(bubble,v,260,visit)
  name=self.label(bubble,v['title'],12,bg=PANEL,wraplength=260,justify='center'); name.pack(pady=5)
  creator=self.creator_for(v)
  if creator:
   row=tk.Frame(bubble,bg=PANEL); row.pack(pady=3)
   if creator:self.creator_avatar(row,creator,24,PANEL).pack(side='left',padx=4)
   self.label(row,creator['name'],10,bg=PANEL,fg=MUTED,wraplength=220).pack(side='left')
  self.rating_widget(bubble,rating(v),16,PANEL).pack(pady=4)
  self.label(bubble,'Click to revisit this video',9,bg=PANEL,fg=MUTED).pack()
  def bind_tree(widget):
   if widget is top:return
   widget.configure(cursor='hand2'); widget.bind('<Button-1>',visit)
   for child in widget.winfo_children():bind_tree(child)
  bind_tree(bubble)
  self.animate_spotlight(True); self.spotlight_hide_job=self.root.after(12000,self.expire_spotlight)
 def apply_display(self,mode):
  r=self.root
  if self.display_mode=='Windowed' and r.state()=='normal': self.window_geometry=r.geometry()
  r.attributes('-topmost',False); r.attributes('-fullscreen',False); r.overrideredirect(False); r.state('normal')
  if mode=='Fullscreen': r.attributes('-fullscreen',True)
  elif mode=='Borderless window':
   # Native fullscreen covers the taskbar and lets Windows manage focus/Alt-Tab.
   # Keep the separate preference for compatibility with existing libraries.
   r.attributes('-fullscreen',True)
  elif mode=='Maximised':
   try: r.state('zoomed')
   except tk.TclError: r.geometry(f'{r.winfo_screenwidth()}x{r.winfo_screenheight()}+0+0')
  else: mode='Windowed'; r.geometry(self.window_geometry)
  self.display_mode=mode
  self.d['settings']['display_mode']=mode; self.save()
 def toggle_fullscreen(self,event=None):
  if self.display_mode in ('Fullscreen','Borderless window'): self.apply_display('Maximised')
  else: self.previous_mode=self.display_mode; self.apply_display('Fullscreen')
  return 'break'
 def exit_fullscreen(self,event=None):
  if self.display_mode in ('Fullscreen','Borderless window'): self.apply_display('Maximised')
  return 'break'
 def start_duration_backfill(self,manual=False):
  if getattr(self,'duration_busy',False):
   if manual:messagebox.showinfo('Video durations','A duration refresh is already running.',parent=self.root)
   return
  missing=[(v['id'],v['youtube_id']) for v in self.d['videos'] if not duration_seconds(v.get('duration'))]
  if not missing:
   if manual:messagebox.showinfo('Video durations','All videos have a duration.',parent=self.root)
   return
  self.duration_busy=True
  import queue
  results=queue.Queue()
  def work():
   try:
    pending=missing
    for attempt in range(2):
     failed=[]
     for ident,vid in pending:
      value=fetch_duration(vid)
      if value:results.put((ident,value))
      else:failed.append((ident,vid))
     if not failed:break
     pending=failed
     if attempt==0:time.sleep(15)
   finally:results.put(None)
  def poll():
   finished=False; changed=False
   while not results.empty():
    item=results.get()
    if item is None:finished=True; break
    for v in self.d['videos']:
     if v['id']==item[0] and not duration_seconds(v.get('duration')):v['duration']=item[1]; changed=True; break
   if changed:self.save()
   if not finished:self.root.after(1500,poll)
   else:
    self.duration_busy=False
    remaining=sum(not duration_seconds(v.get('duration')) for v in self.d['videos'])
    if manual:messagebox.showinfo('Video durations',f'Refresh complete. {remaining} video(s) still have no available duration. Reopen your library tab to see updates.',parent=self.root)
  threading.Thread(target=work,daemon=True).start(); self.root.after(1500,poll)
 def save(self):
  tmp=FILE.with_suffix('.tmp'); tmp.write_text(json.dumps(self.d,ensure_ascii=False,indent=2),encoding='utf8'); tmp.replace(FILE)
 def close_shortcut(self,event=None):
  self.close()
  return 'break'
 def close(self):
  self.save()
  if hasattr(self,'music'): self.music.stop()
  if DIAG:DIAG.finish()
  self.root.destroy()
 def label(self,p,t,size=11,**kw): return tk.Label(p,text=t,bg=kw.pop('bg',BG),fg=kw.pop('fg',FG),font=('Segoe UI',size),**kw)
 def rating_widget(self,p,r,size=16,bg=None):
  bg=BG if bg is None else bg
  frame=tk.Frame(p,bg=bg); frame.star=tk.Label(frame,bg=bg,bd=0); frame.star.pack(side='left'); frame.number=self.label(frame,'',max(7,size-3),bg=bg); frame.number.pack(side='left',padx=(4,0)); frame.star_size=size; frame.star_bg=bg; self.update_rating(frame,r); return frame
 def update_rating(self,frame,r,opacity=1):
  bg=frame.star_bg; target=RED if r>5 else GOLD if r else MUTED; c=tuple(round(a+(b-a)*opacity) for a,b in zip(ImageColor.getrgb(bg),ImageColor.getrgb(target))); fg='#%02x%02x%02x'%c
  if r:
   photo=self.cached_photo(self.star_cache,(r,frame.star_size,bg,round(opacity,2)),lambda:star_image(r,frame.star_size,bg,round(opacity,2)),512); frame.star.configure(image=photo); frame.star.image=photo; frame.star.pack(side='left',before=frame.number)
  else: frame.star.pack_forget(); frame.star.image=None
  frame.number.configure(text='S+' if r==5.5 else f'{r:.2f}'.rstrip('0').rstrip('.') if r else 'Unrated',fg=fg)
 def btn(self,p,t,f):
  def invoke():
   if DIAG:DIAG.record('Button action: '+getattr(f,'__name__','callback'))
   return f()
  b=tk.Button(p,text=t,command=invoke,bg=PANEL,fg=FG,activebackground=ACTIVE,activeforeground=FG,relief='flat',padx=10,pady=6,cursor='hand2',highlightthickness=0)
  if 'Review' in t:
   b.journal_icon=nav_icon('Review',FG); b.configure(text='  Review',image=b.journal_icon,compound='left',font=('Segoe UI',11,'bold'),padx=16,pady=9,highlightthickness=1,highlightbackground=EDGE)
  b.bind('<Enter>',lambda e:b.configure(bg=HOVER))
  b.bind('<Leave>',lambda e:b.configure(bg=SELECT if getattr(self,'nav_buttons',{}).get(self.view) is b else PANEL))
  return b
 def icon_btn(self,p,name,command,tooltip=None):
  b=self.btn(p,'',command); b.action_icon=name; b.action_image=nav_icon(name,FG)
  b.configure(image=b.action_image,width=32,height=28,padx=6,pady=4)
  state={'job':None,'tip':None}
  def hide(e=None):
   if state['job'] is not None:
    b.after_cancel(state['job']); state['job']=None
   if state['tip'] is not None:
    state['tip'].destroy(); state['tip']=None
  def show():
   state['job']=None
   if not b.winfo_exists() or not b.winfo_ismapped(): return
   tip=tk.Toplevel(b); state['tip']=tip; tip.withdraw(); tip.overrideredirect(True)
   tip.configure(bg=EDGE); tk.Label(tip,text=tooltip or name,bg=PANEL,fg=FG,font=('Segoe UI',10),padx=9,pady=5).pack(padx=1,pady=1)
   tip.update_idletasks(); w=tip.winfo_reqwidth(); h=tip.winfo_reqheight()
   x=max(0,min(b.winfo_rootx()+(b.winfo_width()-w)//2,b.winfo_screenwidth()-w)); y=b.winfo_rooty()+b.winfo_height()+5
   if y+h>b.winfo_screenheight(): y=b.winfo_rooty()-h-5
   tip.geometry(f'+{x}+{max(0,y)}'); tip.deiconify(); tip.lift()
  def enter(e):
   hide(); state['job']=b.after(450,show)
  b.bind('<Enter>',enter,add='+'); b.bind('<Leave>',hide,add='+'); b.bind('<ButtonPress-1>',hide,add='+'); b.bind('<Destroy>',hide,add='+')
  return b
 def sidebar_font(self):
  family=self.d['settings'].get('sidebar_font','Segoe UI')
  if family not in tkfont.families(self.root): family='Segoe UI'
  return (family,11 if self.compact_display else 12,'bold')
 def apply_sidebar_font(self):
  font=self.sidebar_font()
  for button in self.nav_buttons.values():button.configure(font=font)
 def restore_nav_order(self):
  saved=self.d['settings'].get('sidebar_order',[])
  if not isinstance(saved,list):saved=[]
  saved=['Library' if n=='All videos' else n for n in saved]
  self.nav_order=list(dict.fromkeys(n for n in saved if isinstance(n,str) and n in self.nav_buttons))
  self.nav_order.extend(n for n in self.nav_buttons if n not in self.nav_order)
  self.pack_nav_order()
 def pack_nav_order(self):
  for b in self.nav_buttons.values():b.pack_forget()
  for n in self.nav_order:self.nav_buttons[n].pack(side='top',fill='x',padx=6,pady=2)
 def toggle_nav_edit(self):
  self.nav_edit=not self.nav_edit; self.nav_drag=None
  self.nav_toggle.configure(relief='sunken' if self.nav_edit else 'flat',highlightthickness=1 if self.nav_edit else 0,highlightbackground=FG)
  for b in self.nav_buttons.values():b.configure(cursor='fleur' if self.nav_edit else 'hand2')
  if not self.nav_edit:self.save()
 def nav_press(self,event,name):
  if not self.nav_edit:return
  self.nav_drag=name
  return 'break'
 def nav_motion(self,event):
  if not self.nav_edit:return
  name=self.nav_drag
  if name is None:return 'break'
  target=next((n for n in self.nav_order if self.nav_buttons[n].winfo_rooty()<=event.y_root<self.nav_buttons[n].winfo_rooty()+self.nav_buttons[n].winfo_height()),None)
  if target and target!=name:
   index=self.nav_order.index(target); self.nav_order.remove(name); self.nav_order.insert(index,name); self.pack_nav_order(); self.nav.update_idletasks()
  return 'break'
 def nav_release(self,event):
  if not self.nav_edit:return
  self.nav_drag=None; self.d['settings']['sidebar_order']=list(self.nav_order); self.save()
  return 'break'
 def refresh_nav_icons(self):
  if hasattr(self,'nav_toggle'):
   self.nav_toggle.action_image=nav_icon('Reorder tabs',FG); self.nav_toggle.configure(image=self.nav_toggle.action_image,highlightbackground=FG)

  for name,b in self.nav_buttons.items():
   b.nav_image=nav_icon(name,FG); b.configure(image=b.nav_image,text="  "+name)
 def clear(self):
  self.creator_hover_close()
  # Spotlight belongs to the root, not the current page.
  if self.spotlight is not None:self.spotlight.lift()
  for widget in self.home_footer_widgets: widget.destroy()
  self.home_footer_widgets=[]
  if self.active_canvas is not None and getattr(self.active_canvas,'wheel_job',None) is not None:
   self.active_canvas.after_cancel(self.active_canvas.wheel_job)
  if getattr(self,'azure_job',None) is not None:
   self.root.after_cancel(self.azure_job); self.azure_job=None
  self.token+=1; self.active_canvas=None; self.quote_label=None
  for w in self.main.winfo_children():
   if w is not getattr(self.main,"_texture_label",None):w.destroy()
  self.images=[]
 def scroll(self,smooth=False,ambient=False):
  c=tk.Canvas(self.main,bg=BG,highlightthickness=0,yscrollincrement=1 if smooth else 0); c.smooth_wheel=smooth; c.wheel_target=None; c.wheel_job=None; s=DarkScrollbar(self.main,orient='vertical',command=lambda *args:self.direct_scroll(c,*args)); c.configure(yscrollcommand=s.set); s.pack(side='right',fill='y'); c.pack(fill='both',expand=True); f=tk.Frame(c,bg=BG); win=c.create_window((0,0),window=f,anchor='nw'); f.bind('<Configure>',lambda e:c.configure(scrollregion=c.bbox('all'))); c.bind('<Configure>',lambda e:c.itemconfigure(win,width=e.width)); self.active_canvas=c
  if ambient and self.skin=='Azure Dream':
   # Keep the content readable on its own surface, with animated open space around it.
   token=self.token; started=time.monotonic(); settings=self.d['settings']
   f.unbind('<Configure>'); c.unbind('<Configure>')
   def layout(event=None):
    w=max(1,c.winfo_width()); h=max(1,c.winfo_height()); fw=min(w,max(1,f.winfo_reqwidth()))
    c.itemconfigure(win,width=fw); c.coords(win,w//2,0); c.itemconfigure(win,anchor='n')
    c.configure(scrollregion=(0,0,w,max(h,f.winfo_reqheight())))
   def paint():
    self.azure_job=None
    if token!=self.token or not c.winfo_exists():return
    w,h=c.winfo_width(),c.winfo_height()
    if w>1 and h>1:
     frame=int((time.monotonic()-started)*12)%96 if settings.get('azure_animation',True) else 0
     key=(w,h,frame)
     if getattr(c,'azure_key',None)!=key:
      with Image.open(BASE/'azure_frames'/f'{frame:03}.jpg') as im:
       c.azure_photo=ImageTk.PhotoImage(im.resize((w,h),Image.Resampling.BILINEAR))
      c.azure_key=key
      if not c.find_withtag('azure_bg'):c.create_image(0,c.canvasy(0),anchor='nw',image=c.azure_photo,tags='azure_bg')
      else:c.itemconfigure('azure_bg',image=c.azure_photo)
      c.tag_lower('azure_bg')
     c.coords('azure_bg',0,c.canvasy(0))
    self.azure_job=self.root.after(83 if settings.get('azure_animation',True) else 250,paint)
   def scroll_update(a,b):
    s.set(a,b)
    if c.find_withtag('azure_bg'):c.coords('azure_bg',0,c.canvasy(0))
   c.configure(yscrollcommand=scroll_update); f.bind('<Configure>',layout); c.bind('<Configure>',layout)
   self.azure_job=self.root.after(0,paint)
  return f
 def welcome(self):
  w=tk.Toplevel(self.root); w.title('Welcome to SafeTube'); w.configure(bg=BG); w.attributes('-fullscreen',True); w.attributes('-topmost',False); w.lift(); w.focus_set()
  content=tk.Frame(w,bg=BG); content.place(relx=.5,rely=.5,anchor='center')
  if self.skin=='Bliss':
   im=Image.open(BASE/'bliss_logo.png'); im.thumbnail((430,140)); w.bliss_logo=ImageTk.PhotoImage(alpha_brand(im)); tk.Label(content,image=w.bliss_logo,bg=BG).pack(pady=20)
   self.label(content,'Welcome to SafeTube',26).pack(pady=(0,8))
   self.label(content,'A space for inspiration, creativity and intentional viewing.',14,fg=MUTED).pack(pady=6)
  elif self.skin=='Christmas Classic':
   im=Image.open(BASE/'christmas-vintage-logo.png'); im.thumbnail((430,145)); w.christmas_logo=ImageTk.PhotoImage(alpha_brand(im)); tk.Label(content,image=w.christmas_logo,bg=BG).pack(pady=20)
   self.label(content,'Merry Christmas & welcome to SafeTube',26,fg=GOLD).pack(pady=(0,8))
   self.label(content,'A little peace. A little wonder. Make time for what matters.',14,fg=MUTED).pack(pady=6)
  elif hasattr(self,'logo'): tk.Label(content,image=self.logo,bg=BG).pack(pady=20)
  self.label(content,'Your library. Your attention. Your choice.',19).pack(pady=10)
  self.label(content,'SafeTube was created to help you reclaim control over your digital environment and rediscover the value of intentional viewing.\n\nBuild your own video library, revisit what inspires you, record your thoughts and create a personalised space for learning, creativity and entertainment.\n\nIn a world constantly competing for your attention, SafeTube offers a space where that attention remains yours to direct.\n\nTechnology should serve you, not the other way around.',12,wraplength=min(760,int(w.winfo_screenwidth()*.8)),justify='center').pack(padx=20,pady=12)
  v=tk.BooleanVar(); tk.Checkbutton(content,text="Don't show this message again (resettable in Settings)",variable=v,bg=BG,fg=FG,selectcolor=PANEL).pack(pady=10)
  def enter():
   self.d['settings']['welcome']=not v.get(); self.save(); w.destroy(); self.root.after_idle(self.reveal_home)
   if self.quote_waiting_for_welcome:
    self.quote_waiting_for_welcome=False; self.quote_since=time.monotonic(); self.paint_quote()
  self.btn(content,'Enter SafeTube',enter).pack(pady=10)
  w.protocol('WM_DELETE_WINDOW',enter); w.bind('<Escape>',lambda e:(enter(),'break')[1]); w.bind('<F11>',lambda e:'break')
 def home_exposure(self, videos):
  if not self.home_rotation_active:return
  st=self.d['settings']; records=self.d.setdefault('home_exposures',{}); changed=False; t=time.time()
  for v in videos:
   key=v['id']
   if key in self.home_seen:continue
   self.home_seen.add(key); rec=records.setdefault(key,{'count':0,'until':0})
   if rec.get('until',0)>t:continue
   if rec.get('until',0):rec.update(count=0,until=0)
   rec['count']=rec.get('count',0)+1; changed=True
   if rec['count']>=int(st.get('home_opportunities',3)):rec['until']=t+86400*int(st.get('home_cooldown_days',30))
  if changed:self.save()
 def reshuffle(self):
  self.home_seen.clear()
  self.d['cycle']=[v['id'] for v in self.d['videos']]; random.shuffle(self.d['cycle']); self.d['page']=0; self.save(); self.show('Discover')
 def search_bar(self,name):
  bar=MetalCanvas(self.main,bg=BG,height=78,highlightthickness=0,bd=0); bar.metal_strength=.25; bar.pack(fill='x',pady=(4,6))
  q=tk.StringVar(value=self.search_drafts.get(self.search_mode,''))
  ent=tk.Entry(bar,textvariable=q,bg=RECESS,fg=FG,insertbackground=FG,relief='flat',bd=0,highlightthickness=0,font=('Segoe UI',12))
  hint='Search'; placeholder=[False]; focused=[False]; hover=[False]; clear_hover=[False]; bounds=[0,0,0]
  def show_hint():
   if not q.get(): placeholder[0]=True; ent.configure(fg=MUTED); q.set(hint)
  modes=('SafeTube Search','YouTube Search','YouTube Creator Search')
  mode=getattr(self,'search_mode',modes[0]); mode=mode if mode in modes else modes[0]
  icons={m:nav_icon(m,FG) for m in modes}
  selector=self.icon_btn(bar,mode,lambda:None,tooltip=mode)
  selector.configure(width=32,height=22,padx=4,pady=2)
  selector.icons=icons
  popup=[None]
  def remember(*args):
   if not placeholder[0]:self.search_drafts[self.search_mode]=q.get()
  q.trace_add('write',remember)
  def choose(m):
   if m==self.search_mode and name=='Discover':return
   self.search_mode=m
   if m==modes[0]:self.query=self.search_drafts.get(m,''); self.show('Discover')
   elif m in self.discovery_sessions:self.discovery_search(self.discovery_sessions[m]['query'],restore=True)
   else:self.show('Discover')
  def close_menu(event=None):
   w=popup[0]; popup[0]=None
   if w is not None and w.winfo_exists():
    if w.grab_current()==w:w.grab_release()
    w.destroy()
   return 'break'
  def select_mode(m):
   close_menu()
   if m!=self.search_mode:choose(m)
  def toggle_menu():
   if popup[0] is not None:close_menu(); return
   w=tk.Toplevel(bar); popup[0]=w; w.withdraw(); w.overrideredirect(True); w.configure(bg=EDGE); w.transient(self.root)
   for m in modes:
    item=tk.Button(w,text=m,image=icons[m],compound='left',anchor='w',bg=PANEL,fg=FG,activebackground=SELECT,activeforeground=FG,relief='flat',bd=0,padx=8,pady=4,font=('Segoe UI',10),cursor='hand2',command=lambda m=m:select_mode(m))
    item.pack(fill='x',padx=1,pady=(1,0))
   def outside(e):
    if not (w.winfo_rootx()<=e.x_root<w.winfo_rootx()+w.winfo_width() and w.winfo_rooty()<=e.y_root<w.winfo_rooty()+w.winfo_height()):return close_menu()
   w.bind('<ButtonPress-1>',outside); w.bind('<Escape>',close_menu)
   w.update_idletasks(); x=selector.winfo_rootx()+selector.winfo_width()-w.winfo_reqwidth(); y=selector.winfo_rooty()+selector.winfo_height()+2
   w.geometry(f'+{max(0,x)}+{y}'); w.deiconify(); w.lift(); w.grab_set(); w.focus_set()
  selector.configure(command=toggle_menu)
  bar.bind('<Destroy>',lambda e:close_menu() if e.widget==bar else None,add='+')
  def search(event=None):
   if getattr(self,'search_mode',modes[0])!=modes[0]:
    query='' if placeholder[0] else q.get().strip()
    if query:self.discovery_search(query)
    return 'break'
   self.query='' if placeholder[0] else q.get().strip(); self.show('Discover'); return 'break'
  def paint(event=None):
   w=bar.winfo_width(); width=min(680,max(100,int(w*.58)),max(100,w-12)); left=(w-width)//2; right=left+width; split=right-56; bounds[:]=[split,right,left]
   bar.delete('shape'); edge=BLUE if focused[0] else EDGE; y=3; h=40; r=20
   # Antialiased pill via Pillow, with a separately coloured search button.
   scale=3; im=Image.new('RGB',(width*scale,h*scale),BG); d=ImageDraw.Draw(im)
   d.rounded_rectangle((0,0,width*scale-1,h*scale-1),radius=r*scale,fill=edge)
   d.rounded_rectangle((scale,scale,width*scale-scale-1,h*scale-scale-1),radius=(r-1)*scale,fill=RECESS)
   mask=Image.new('L',im.size); md=ImageDraw.Draw(mask); md.rounded_rectangle((scale,scale,width*scale-scale-1,h*scale-scale-1),radius=(r-1)*scale,fill=255); md.rectangle((0,0,(width-56)*scale,h*scale),fill=0)
   im.paste(HOVER if hover[0] else SEARCH_BUTTON,(0,0),mask); d=ImageDraw.Draw(im); d.line(((width-56)*scale,scale,(width-56)*scale,(h-1)*scale),fill=edge,width=scale)
   cx=(width-29)*scale; cy=18*scale; d.ellipse((cx-7*scale,cy-7*scale,cx+7*scale,cy+7*scale),outline=FG,width=2*scale); d.line((cx+5*scale,cy+5*scale,cx+11*scale,cy+11*scale),fill=FG,width=2*scale)
   bar.pill=ImageTk.PhotoImage(im.resize((width,h),Image.Resampling.LANCZOS)); bar.create_image(left,y,image=bar.pill,anchor='nw',tags='shape'); bar.tag_lower('shape'); bar.tag_lower('metal_bg') if bar.find_withtag('metal_bg') else None
   if clear_hover[0] and not placeholder[0] and q.get():
    cx=split-17; cy=23
    bar.create_line(cx-5,cy-5,cx+5,cy+5,fill=FG,width=2,tags='shape')
    bar.create_line(cx-5,cy+5,cx+5,cy-5,fill=FG,width=2,tags='shape')
   if event is not None or not ent.winfo_manager():
    ent.place(x=left+17,y=10,width=max(10,split-left-48),height=26)
    selector.place(x=right,y=48,anchor='ne')
   ent.lift(); selector.lift()
  def focus_in(event):
   focused[0]=True
   if placeholder[0]: placeholder[0]=False; q.set(''); ent.configure(fg=FG)
   paint()
  def focus_out(event):
   focused[0]=False; show_hint(); paint()
  def motion(event):
   inside=bounds[0]<=event.x<=bounds[1] and 3<=event.y<=43
   clear_inside=bounds[0]-32<=event.x<bounds[0] and 3<=event.y<=43 and not placeholder[0] and bool(q.get())
   if inside!=hover[0] or clear_inside!=clear_hover[0]:
    hover[0]=inside; clear_hover[0]=clear_inside; bar.configure(cursor='hand2' if inside or clear_inside else ''); paint()
  def leave(event):
   if hover[0] or clear_hover[0]:
    hover[0]=False; clear_hover[0]=False; bar.configure(cursor=''); paint()
  def activate_entry(event=None):
   ent.focus_set()
   if ent.focus_get()!=ent: ent.focus_force()
  def click(event):
   if bounds[0]-32<=event.x<bounds[0] and 3<=event.y<=43 and not placeholder[0] and q.get():
    q.set(''); self.query=''; self.discovery_sessions.pop(self.search_mode,None); self.show('Discover'); self.discover_entry.focus_set(); return 'break'
   if bounds[0]<=event.x<=bounds[1] and 3<=event.y<=43: return search()
   if bounds[2]<=event.x<bounds[0] and 3<=event.y<=43: activate_entry(); return 'break'
  self.discover_entry=ent
  show_hint(); bar.bind('<Configure>',paint); bar.bind('<Motion>',motion); bar.bind('<Leave>',leave); bar.bind('<Button-1>',click)
  ent.bind('<Button-1>',activate_entry,add='+'); ent.bind('<FocusIn>',focus_in); ent.bind('<FocusOut>',focus_out); ent.bind('<Return>',search)
 def discovery_search(self,query,restore=False,creator=None,toolbar=None):
  key=read_api_key()
  if not key:
   if messagebox.askyesno('YouTube Search','A YouTube Data API key is required. Open Settings now?',parent=self.root):self.settings()
   return
  kind='channel' if creator is None and self.search_mode=='YouTube Creator Search' else 'video'
  order='Latest' if creator is None else self.creator_order.get(creator['id'],'Latest')
  search_mode=self.search_mode if creator is None else 'creator:'+creator['id']+':'+order
  session=self.discovery_sessions.get(search_mode)
  if not restore or session is None or session['query']!=query:
   session={'query':query,'items':[],'page':[None],'busy':[False],'loaded':False,'error':None,'index':[0]}
   self.discovery_sessions[search_mode]=session
  if creator is None:self.show('Discover',render_search=False)
  token=self.token
  statusbar=TextureFrame(self.main,bg=BG,height=38); statusbar.pack(fill='x'); statusbar.pack_propagate(False)
  status=self.label(statusbar,'',12,fg=MUTED); status.place(relx=.5,rely=.5,anchor='center')
  spinner=tk.Canvas(statusbar,width=22,height=22,bg=BG,highlightthickness=0); angle=[0]; spinning=[False]
  def spin():
   if token!=self.token or not spinner.winfo_exists():return
   if not busy[0]:spinner.place_forget(); spinning[0]=False; return
   spinner.delete('all'); spinner.create_oval(4,4,18,18,outline=EDGE,width=2); spinner.create_arc(4,4,18,18,start=angle[0],extent=100,style='arc',outline=FG,width=2); angle[0]=(angle[0]-30)%360; spinner.after(65,spin)
  def loading():
   status.configure(text=''); spinner.place(relx=.5,rely=.5,anchor='center')
   if not spinning[0]:spinning[0]=True; spin()
  import queue
  blocked={v['youtube_id'] for v in self.d['videos'] if v.get('meh') or (creator is None and 0<rating(v)<=2.5)} if kind=='video' else set()
  items=[i for i in session['items'] if i['id'] not in blocked]; page=session['page']; busy=session['busy']; mode=[self.d['settings'].get('discovery_view','Wall') if kind=='video' else 'List']; index=session['index']
  creator_sorts=('Subscribers: highest to lowest','Subscribers: lowest to highest','Channel name: A–Z','Channel name: Z–A','Search relevance')
  selected_sort=self.d['settings'].get('creator_search_sort_v3',creator_sorts[0])
  sort_choice=[selected_sort if selected_sort in creator_sorts else creator_sorts[0]]
  def sort_creators():
   if kind!='channel':return
   needle=query.casefold()
   items[:]=[i for i in session['items'] if i['id'] not in blocked and needle in i.get('title','').casefold()]
   choice=sort_choice[0]
   if choice in creator_sorts[:2]:
    def count_key(item):
     try:return (0,int(item['subscriber_count'])*(-1 if choice==creator_sorts[0] else 1))
     except (KeyError,ValueError,TypeError):return (1,0)
    items.sort(key=count_key)
   elif choice in creator_sorts[2:4]:
    items.sort(key=lambda i:i.get('title','').casefold(),reverse=choice==creator_sorts[3])
  sort_creators()
  if toolbar is None:
   toolbar=TextureFrame(self.main,bg=BG); toolbar.pack(fill='x')
  c=MetalCanvas(self.main,bg=BG,highlightthickness=0,yscrollincrement=24); self.active_canvas=c
  sb=DarkScrollbar(self.main,orient='vertical',command=c.yview); sb.pack(side='right',fill='y'); c.pack(fill='both',expand=True)
  cache=OrderedDict(); pending=[None]; state=[None]; visible=[]
  def photo(item,w,h):
   k=(item['id'],w,h)
   if k not in cache:
    try:
     with Image.open(io.BytesIO(item['image'])) as im: cache[k]=ImageTk.PhotoImage(ImageOps.fit(im.convert('RGB'),(w,h)))
    except Exception:return None
   cache.move_to_end(k)
   if len(cache)>180:cache.popitem(last=False)
   return cache[k]
  def add(item,button_id,back):
   if self.discovery_added(item,kind):return
   class Proxy:
    def configure(self,**kw):pass
   self.discovery_add(item,kind,Proxy())
   if not self.discovery_added(item,kind):return
   c.itemconfigure(button_id,text='✓ Added',fill=LINK)
   def pulse(step=0):
    if token!=self.token or not c.winfo_exists() or not c.type(button_id):return
    strength=max(0,1-step/8)
    c.itemconfigure(button_id,fill=mix(LINK,FG,strength),font=('Segoe UI',12 if step<3 else 11,'bold'))
    c.itemconfigure(back,outline=mix(EDGE,LINK,strength),width=1+int(strength*2))
    if step<8:c.after(35,lambda:pulse(step+1))
    else:
     current=c.find_withtag('current'); hovered=bool(current and (tag_for(item) in c.gettags(current[0]) or tag_for(item)+'add' in c.gettags(current[0])))
     c.itemconfigure(back,outline=LINK if hovered else EDGE,width=1)
   pulse()
  def tag_for(item):return 'result'+item['id']
  def draw(item,x,y,w,h,layout,side=0):
   tag=tag_for(item)
   if c.metal_enabled:c.glass_panel(x,y,w,h,tag)
   back=c.create_rectangle(x,y,x+w,y+h,fill='' if c.metal_enabled else PANEL,outline=EDGE,tags=tag)
   def enter(e):c.itemconfigure(back,outline=LINK); c.configure(cursor='hand2')
   def leave(e):c.itemconfigure(back,outline=EDGE); c.configure(cursor='')
   c.tag_bind(tag,'<Enter>',enter); c.tag_bind(tag,'<Leave>',leave)
   iw,ih=(112,63) if kind=='video' else (64,64)
   if layout!='List':iw=w-16; ih=int(iw*9/16)
   im=photo(item,iw,ih)
   if im:visible.append(im); c.create_image(x+8,y+8,image=im,anchor='nw',tags=tag)
   if im and kind=='video':
    duration_badge(c,item,x+8+iw,y+8+ih,tag)
    saved=next((v for v in self.d['videos'] if v.get('youtube_id')==item['id']),None)
    if saved:rental_badge(c,saved,x+8,y+8+ih,tag)
   tx=x+iw+20 if layout=='List' else x+8; ty=y+9 if layout=='List' else y+ih+15
   title=item['title']; titlefont=tkfont.Font(font=('Segoe UI',11,'bold')); limit=max(40,w-iw-120 if layout=='List' else w-16)
   lines=['']
   for word in title.split():
    candidate=(lines[-1]+' '+word).strip()
    if titlefont.measure(candidate)<=limit:lines[-1]=candidate
    elif len(lines)<2:lines.append(word)
    else:
     while lines[-1] and titlefont.measure(lines[-1]+'…')>limit:lines[-1]=lines[-1][:-1]
     lines[-1]+='…'; break
   for j,line in enumerate(lines):
    if titlefont.measure(line)>limit:
     while line and titlefont.measure(line+'…')>limit:line=line[:-1]
     lines[j]=line+'…'
   title='\n'.join(lines)
   c.create_text(tx,ty,text=title,width=max(40,w-iw-120 if layout=='List' else w-16),anchor='nw',fill=FG,font=('Segoe UI',11,'bold'),tags=tag)
   if not side:
    c.create_text(tx,y+h-39 if layout=='List' else y+h-66,text=self.discovery_creator_name(item) if kind=='video' else (subscriber_text(item['subscriber_count']) if item.get('subscriber_count') is not None else 'YouTube creator'),width=max(40,w-iw-120 if layout=='List' else w-16),anchor='nw',fill=MUTED,font=('Segoe UI',10),tags=tag)
    if kind=='video':
     c.create_text(tx,y+h-20 if layout=='List' else y+h-46,text=discovery_stats(item),width=max(40,w-iw-120 if layout=='List' else w-16),anchor='nw',fill=MUTED,font=('Segoe UI',10),tags=tag)
     c.tag_bind(tag,'<Button-1>',lambda e,i=item:self.discovery_preview(i))
    else:c.tag_bind(tag,'<Button-1>',lambda e,i=item:self.discovery_channel_preview(i))
    added=self.discovery_added(item,kind); at=tag+'add'; button_id=c.create_text(x+w-12,y+h/2 if layout=='List' else y+h-14,text='✓ Added' if added else '+ Add',anchor='e',fill=LINK if added else BLUE,font=('Segoe UI',11,'bold'),tags=at)
    def add_enter(e):
     enter(e); c.itemconfigure(button_id,fill=LINK if self.discovery_added(item,kind) else mix(LINK,FG,.55))
    def add_leave(e):
     leave(e); c.itemconfigure(button_id,fill=LINK if self.discovery_added(item,kind) else BLUE)
    c.tag_bind(at,'<Enter>',add_enter); c.tag_bind(at,'<Leave>',add_leave)
    c.tag_bind(at,'<Button-1>',lambda e:add(item,button_id,back))
   else:c.tag_bind(tag,'<Button-1>',lambda e,d=side:move(d))
  def render():
   pending[0]=None
   if token!=self.token or not c.winfo_exists():return
   W,H=c.winfo_width(),c.winfo_height(); m=mode[0]
   if W<20 or H<20:return
   cols=(4 if creator is not None else max(1,W//270)) if m=='Wall' else 1; cw=W//cols; rh=int((cw-24)*9/16)+132 if m=='Wall' else 96
   region=(0,0,W,H if m=='Gallery' else max(H,((len(items)+cols-1)//cols)*rh))
   if tuple(map(float,c.cget('scrollregion').split()))!=tuple(map(float,region)):c.configure(scrollregion=region)
   first=max(0,int(c.canvasy(0)//rh)-1); last=min((len(items)+cols-1)//cols,int((c.canvasy(0)+H)//rh)+2)
   st=(W,H,m,first,last,len(items),index[0])
   if state[0]==st:return
   state[0]=st; c.delete('all'); visible.clear()
   if m=='Gallery':
    w=max(100,min(int(W*.55),int(max(100,H-145)*1.45))); h=int((w-16)*9/16)+132
    for d in (-1,1,0):
     j=index[0]+d
     if 0<=j<len(items):
      ww=w if not d else int(w*.55); hh=int((ww-16)*9/16)+132; draw(items[j],int((W-ww)/2+d*w*.57),max(0,(H-hh)//2),ww,hh,m,d)
    c.create_text(W/2,H-12,text=f'{index[0]+1} / {len(items)}' if items else '',fill=MUTED)
   else:
    for j in range(first*cols,min(len(items),last*cols)):
     draw(items[j],(j%cols)*cw+4,(j//cols)*rh+4,cw-8,rh-8,m)
  def schedule(*args):
   if pending[0] is None and token==self.token:pending[0]=c.after(16,render)
  def maybe_more():
   if token!=self.token or not c.winfo_exists() or busy[0] or session['error'] or not session['loaded'] or not page[0]:return
   if mode[0]=='Gallery':return
   if c.yview()[1]>=.999:load()
  def scrolled(a,b):
   sb.set(a,b); schedule()
   if float(b)>=.999 and mode[0]!='Gallery':c.after_idle(maybe_more)
  def move(d):
   if items:
    index[0]=max(0,min(len(items)-1,index[0]+d)); schedule()
    if d>0 and index[0]>=len(items)-1 and page[0] and not session['error']:load()
  def change(m):
   mode[0]=m; self.d['settings']['discovery_view']=m; self.save(); state[0]=None; c.yview_moveto(0)
   if m=='Gallery':c.gallery_move=move; c.gallery_wheel=move
   else:
    for attr in ('gallery_move','gallery_wheel'):
     if hasattr(c,attr):delattr(c,attr)
   schedule()
  if kind=='video':
   for m in ('List','Gallery','Wall'):self.btn(toolbar,m,lambda m=m:change(m)).pack(side='right',padx=2)
  if kind=='channel':
   sort_var=tk.StringVar(value=sort_choice[0])
   def change_creator_sort(value):
    sort_choice[0]=value; self.d['settings']['creator_search_sort_v3']=value; self.save()
    sort_creators(); state[0]=None; c.yview_moveto(0); schedule()
   sort_menu=tk.OptionMenu(toolbar,sort_var,*creator_sorts,command=change_creator_sort)
   sort_menu.configure(bg=PANEL,fg=FG,activebackground=SELECT,activeforeground=FG,highlightthickness=0,relief='flat',font=('Segoe UI',10))
   sort_menu['menu'].configure(bg=PANEL,fg=FG,activebackground=SELECT,activeforeground=FG,font=('Segoe UI',10))
   sort_menu.pack(side='right',padx=8,pady=3)
   self.label(toolbar,'Sort by:',10,fg=MUTED).pack(side='right')
  c.configure(yscrollcommand=scrolled); c.bind('<Configure>',schedule)
  def cleanup(e):
   if pending[0] is not None:c.after_cancel(pending[0]); pending[0]=None
  c.bind('<Destroy>',cleanup)
  def load():
   if token!=self.token or busy[0] or (session['loaded'] and not page[0]):return
   busy[0]=True; session['error']=None; loading(); result=queue.Queue(); nextpage=page[0]
   def work():
    try:result.put((youtube_search(key,query,kind,nextpage,creator,order),None))
    except Exception as e:result.put((None,str(e)))
   def poll():
    try:data,error=result.get_nowait()
    except queue.Empty:self.root.after(80,poll); return
    busy[0]=False
    session['error']=error
    if not error:
     rows,page[0]=data; seen={i['id'] for i in session['items']}; session['items'].extend(i for i in rows if i['id'] not in seen); items[:]=[i for i in session['items'] if i['id'] not in blocked]; sort_creators(); session['loaded']=True
    if token==self.token:refresh()
   threading.Thread(target=work,daemon=True).start(); self.root.after(80,poll)
  status.bind('<Button-1>',lambda e:load() if session['error'] else None)
  if kind=='video':change(mode[0])
  def refresh():
   if token!=self.token:return
   if busy[0]:loading()
   else:
    spinner.place_forget(); status.configure(text=(session['error']+' — click to retry') if session['error'] else f'{len(items)} results for {query}',cursor='hand2' if session['error'] else '')
   schedule()
   if not busy[0] and not session['error']:c.after(40,maybe_more)
   if busy[0]:self.root.after(100,refresh)
  if not session['loaded'] and not busy[0] and not session['error']:load()
  else:refresh()
 def discovery_channel_preview(self,item):
  url='https://www.youtube.com/channel/'+item['id']
  saved=next((c for c in self.d.get('creators',[]) if c.get('channel_id')==item['id'] or url.lower() in [a.rstrip('/').lower() for a in c.get('aliases',[])+[c.get('url','')]]),None)
  if saved:return self.show('Creator: '+saved['id'])
  import base64
  avatar=''
  try:
   with Image.open(io.BytesIO(item['image'])) as im:
    buf=io.BytesIO(); ImageOps.fit(im.convert('RGB'),(128,128)).save(buf,format='PNG'); avatar=base64.b64encode(buf.getvalue()).decode('ascii')
  except Exception:pass
  c={'id':'preview-'+item['id'],'name':item['title'],'url':url,'channel_id':item['id'],'aliases':[url],'avatar':avatar}
  self.clear(); self.view='Discover'
  if not hasattr(self,'creator_online'):self.creator_online={}
  self.creator_online[c['id']]=True
  self.creator_page(c,preview=item)
 def discovery_preview(self,item,upgrade=False):
  saved=next((v for v in self.d['videos'] if v.get('youtube_id')==item['id']),None)
  if saved is not None:
   for field in ('view_count','upload_date'):
    if item.get(field) not in (None,''):saved[field]=item[field]
   self.save(); return self.video(saved)
  v={'youtube_id':item['id'],'url':'https://www.youtube.com/watch?v='+item['id'],'title':item['title'],'description':item.get('description',''),'duration':item.get('duration',''),'channel':item.get('channel',''),'channel_url':'https://www.youtube.com/channel/'+item.get('channel_id',''),'entries':[],'preview_image':item.get('image')}
  v.update({k:item.get(k) for k in ('view_count','upload_date')}); self.video(v,preview=item)
  if upgrade:
   token=self.token; result=queue.Queue()
   def work():
    try:
     upgrade_thumbnail(item['id']); result.put((CACHE/(item['id']+'.jpg')).read_bytes())
    except Exception:result.put(None)
   def poll():
    if token!=self.token:return
    try:raw=result.get_nowait()
    except queue.Empty:self.root.after(80,poll); return
    if raw:item['image']=raw; v['preview_image']=raw; self.video(v,preview=item)
   threading.Thread(target=work,daemon=True).start(); self.root.after(80,poll)
 def discovery_added(self,item,kind):
  if kind=='video':return any(v.get('youtube_id')==item['id'] for v in self.d['videos'])
  url='https://www.youtube.com/channel/'+item['id']
  return any(c.get('channel_id')==item['id'] or url.lower() in [a.rstrip('/').lower() for a in c.get('aliases',[])+[c.get('url','')]] for c in self.d.get('creators',[]))
 def rental_choice(self):
  w=tk.Toplevel(self.root); w.withdraw(); w.title('Add to SafeTube'); w.configure(bg=BG); w.transient(self.root); w.resizable(False,False)
  result=[None]
  self.label(w,'How would you like to add this video?',16).pack(padx=24,pady=16)
  def choose(value):
   result[0]=value; w.destroy()
  self.btn(w,'Add permanently',lambda:choose(False)).pack(fill='x',padx=24,pady=6)
  self.btn(w,'Rent for 30 days',lambda:choose(True)).pack(fill='x',padx=24,pady=6)
  self.btn(w,'Watch once',lambda:choose('once')).pack(fill='x',padx=24,pady=6)
  self.label(w,'Rentals expire after 30 days of inactivity. Watch Now resets the timer.',10,fg=MUTED,wraplength=360).pack(padx=24,pady=8)
  self.btn(w,'Cancel',w.destroy).pack(pady=10)
  w.update_idletasks(); w.geometry('+%d+%d'%(max(0,self.root.winfo_rootx()+(self.root.winfo_width()-w.winfo_reqwidth())//2),max(0,self.root.winfo_rooty()+(self.root.winfo_height()-w.winfo_reqheight())//2)))
  w.deiconify(); w.grab_set(); w.wait_window(); return result[0]
 def keep_rental(self,v):
  v.pop('rental_until',None); self.save(); self.video(v)
 def stop_rental(self,v):
  if 'rental_until' not in v:return
  if not messagebox.askyesno('Stop renting','Stop renting this video and remove it from SafeTube?',parent=self.root):return
  ident=v['id']; self.d['videos'].remove(v)
  self.d['cycle']=[i for i in self.d.get('cycle',[]) if i!=ident]
  self.d.get('home_exposures',{}).pop(ident,None)
  for p in self.d.get('playlists',[]):p['videos']=[i for i in p.get('videos',[]) if i!=ident]
  self.save(); self.show('Rented videos')
 def rental_days(self,v):
  return max(0,math.ceil((v.get('rental_until',0)-time.time())/86400))
 def expire_rentals(self):
  protected={i for p in self.d.get('playlists',[]) for i in p.get('videos',[])}
  expired=set(); changed=False
  for v in self.d['videos']:
   if 'rental_until' not in v:continue
   if v.get('entries') or v.get('fav') or v.get('meh') or v['id'] in protected:
    v.pop('rental_until',None); changed=True
   elif isinstance(v['rental_until'],(int,float)) and v['rental_until']<=time.time():expired.add(v['id'])
  if expired:
   self.d['videos'][:]=[v for v in self.d['videos'] if v['id'] not in expired]
   self.d['cycle']=[i for i in self.d.get('cycle',[]) if i not in expired]
   for i in expired:self.d.get('home_exposures',{}).pop(i,None)
   changed=True
  if changed:self.save()
 def discovery_add(self,item,kind,button):
  if self.discovery_added(item,kind):button.configure(text='✓ Added',state='disabled'); return
  if kind=='video':
   rental=self.rental_choice()
   if rental is None:return
   if rental=='once':
    self.once_permission=(item['id'],time.monotonic()+60); return
   x=item['id']; v={'id':uid(),'youtube_id':x,'url':'https://www.youtube.com/watch?v='+x,'title':item['title'],'description':item['description'],'description_complete':item.get('description_complete',False),'duration':item['duration'],'created':now(),'entries':[],'channel':item['channel'],'channel_url':'https://www.youtube.com/channel/'+item['channel_id']}
   v.update({k:item.get(k) for k in ('view_count','upload_date')})
   if item.get('image'):
    try:
     store_thumbnail_if_better(x,item['image'])
    except Exception:pass
   if rental:v['rental_until']=time.time()+30*86400
   self.d['videos'].append(v); threading.Thread(target=upgrade_thumbnail,args=(x,),daemon=True).start()
  else:
   import base64
   avatar=''
   if item.get('image'):
    try:
     with Image.open(io.BytesIO(item['image'])) as im:
      buf=io.BytesIO(); ImageOps.fit(im.convert('RGB'),(128,128)).save(buf,format='PNG'); avatar=base64.b64encode(buf.getvalue()).decode('ascii')
    except Exception:pass
   url='https://www.youtube.com/channel/'+item['id']; self.d.setdefault('creators',[]).append({'id':uid(),'name':item['title'],'url':url,'channel_id':item['id'],'aliases':[url],'avatar':avatar,'subscriber_count':item.get('subscriber_count')})
  self.save(); button.configure(text='✓ Added',state='disabled'); self.import_toast('Added successfully')
 def show(self,name='Home',render_search=True):
  if DIAG:DIAG.record('Page: '+name.split(':')[0])
  self.expire_rentals()
  if render_search and name=='Discover' and self.search_mode in self.discovery_sessions:
   self.discovery_search(self.discovery_sessions[self.search_mode]['query'],restore=True); return
  self.clear(); self.view=name; self.home_rotation_active=False
  self.sync_update_notice_visibility()
  for n,b in self.nav_buttons.items(): b.configure(bg=SELECT if n==name else PANEL)
  if name in ('Library','Blacklist','Mehlist'):
   sort_key={'Blacklist':'blacklist_sort','Mehlist':'mehlist_sort'}.get(name,'all_videos_sort')
   heading=TextureFrame(self.main,bg=BG); heading.pack(fill='x')
   self.label(heading,name,22).pack(side='left')
   current=self.d['settings'].get(sort_key,SORT_OPTIONS[0]); current=current if current in SORT_OPTIONS else SORT_OPTIONS[0]
   def change_sort(option):
    self.d['settings'][sort_key]=option; self.save(); self.show(name)
   control=tk.Menubutton(heading,text=current+'  ▾',bg=PANEL,fg=FG,activebackground=HOVER,activeforeground=FG,relief='flat',padx=12,pady=7,cursor='hand2',font=('Segoe UI',10))
   menu=tk.Menu(control,tearoff=False,bg=PANEL,fg=FG,activebackground=SELECT,activeforeground=FG,font=('Segoe UI',10))
   for option in SORT_OPTIONS: menu.add_command(label=option,command=lambda o=option:change_sort(o))
   control.configure(menu=menu); control.pack(side='right'); self.label(heading,'Sort by',10,fg=MUTED).pack(side='right',padx=8)
   if name=='Library':
    search=tk.StringVar(master=heading,value=getattr(self,'library_query',''))
    field=tk.Entry(heading,textvariable=search,width=24,bg=PANEL,fg=FG,insertbackground=FG,relief='flat',highlightthickness=1,highlightbackground=EDGE,font=('Segoe UI',11))
    def apply_search(event=None):
     self.library_query=search.get().strip(); self.show('Library')
    def clear_search(event=None):
     self.library_query=''; self.show('Library')
    self.btn(heading,'×',clear_search).pack(side='right',padx=(2,12))
    self.btn(heading,'Search',apply_search).pack(side='right',padx=3)
    field.pack(side='right',ipady=5); field.bind('<Return>',apply_search); field.bind('<Escape>',clear_search)
    self.label(heading,'Library search',10,fg=MUTED).pack(side='right',padx=6)
  else: self.label(self.main,name,22).pack(anchor='w')
  if name=='Friends': self.friends_page(); return
  if name=='My Profile': self.profile_page(); return
  if name=='Updates': self.updates_page(); return
  if name=='Creators': self.creators_page(); return
  if name.startswith('Creator: '):
   creator=next((x for x in self.d.get('creators',[]) if x['id']==name[9:]),None)
   if creator: self.clear(); self.creator_page(creator); return
   self.show('Creators'); return
  if name=='Skins': self.skins_page(); return
  if name=='Quotes': self.quotes(); return
  if name=='Playlists': self.playlists(); return
  if name.startswith('Playlist: '):
   playlist=next((p for p in self.d['playlists'] if p['name']==name[10:]),None)
   if playlist: self.btn(self.main,'Edit playlist / reorder',lambda:self.playlist_editor(playlist)).pack(anchor='w',pady=5)
  if name=='Home': self.home_page(); return
  if name=='Discover': self.search_bar(name)
  if name=='Discover' and self.search_mode!='SafeTube Search': return
  vs=[v for v in self.d['videos'] if (bool(v.get('meh')) if name=='Mehlist' else not v.get('meh') and (0<rating(v)<=2.5)==(name=='Blacklist'))]; lookup={v['id']:v for v in vs}; st=self.d['settings']; count=st['cols']*st['rows']
  if name=='Discover':
   if set(self.d['cycle'])!={v['id'] for v in self.d['videos']}: self.d['cycle']=[v['id'] for v in self.d['videos']]; random.shuffle(self.d['cycle']); self.d['page']=0; self.save()
   self.d['page']=0; vs=[lookup[i] for i in self.d['cycle'] if i in lookup]
   if self.search_mode=='SafeTube Search' and self.query: vs=[v for v in vs if self.query.lower() in json.dumps(v,ensure_ascii=False).lower()]
   else:
    self.home_rotation_active=True; records=self.d.setdefault('home_exposures',{}); t=time.time()
    vs=[v for v in vs if not 0<rating(v)<=2.5 and records.get(v['id'],{}).get('until',0)<=t]
    if not vs and self.d['videos']:self.label(self.main,'No eligible videos in Discover rotation. Browse Library or Blacklist.',11,fg=MUTED).pack(pady=8)
   nav=tk.Frame(self.footer,bg=BG); self.home_footer_widgets.append(nav)
   self.footer.update_idletasks(); self.nav.update_idletasks()
   offset=max(0,self.nav.winfo_rootx()+self.nav.winfo_width()+15-self.footer.winfo_rootx())
   nav.pack(side='left',padx=(offset,0))
   self.icon_btn(nav,'Shuffle Videos',self.reshuffle).pack(side='left')
   if st.get('home_view','Wall')=='Wall':
    size=tk.IntVar(value=max(2,min(8,int(st.get('home_columns',4)))))
    def resize_cards(value):
     st['home_columns']=int(float(value))
     if self.active_canvas is not None and hasattr(self.active_canvas,'resize_cards'): self.active_canvas.resize_cards()
    slider=tk.Scale(nav,from_=8,to=2,orient='horizontal',resolution=1,variable=size,showvalue=False,length=150,width=8,sliderlength=18,bg=BG,fg=FG,troughcolor=PANEL,activebackground=LINK,highlightthickness=0,bd=0,command=resize_cards)
    slider.pack(side='left',padx=4); slider.bind('<ButtonRelease-1>',lambda e:self.save()); slider.bind('<KeyRelease>',lambda e:self.save())
  elif name=='Favourites': vs=[v for v in vs if v.get('fav')]
  elif name=='Rented videos': vs=sorted([v for v in vs if 'rental_until' in v],key=lambda v:v['rental_until'])
  elif name=='Watch later': vs=[v for v in vs if v.get('later')]
  elif name=='Top rated': vs=sorted([v for v in vs if rating(v)],key=rating,reverse=True)
  elif name=='Unrated': vs=[v for v in vs if not rating(v)]
  elif name=='Recently added': vs=sorted(vs,key=lambda v:v['created'],reverse=True)
  elif name=='Recently opened': vs=sorted([v for v in vs if v.get('opened')],key=lambda v:v['opened'],reverse=True)
  elif name=='Personal notes': vs=[v for v in vs if v.get('entries')]
  elif name in ('Library','Blacklist','Mehlist'): vs=sort_library(vs,st.get(sort_key,SORT_OPTIONS[0]))
  elif name.startswith('Playlist: '): vs=[lookup[i] for i in next((p['videos'] for p in self.d['playlists'] if p['name']==name[10:]),[]) if i in lookup]
  if True:  # Keep the motto visible even with an empty quote library.
   self.quote_label=self.label(self.main,'',11,fg=MUTED,wraplength=800); self.quote_label.configure(height=3); self.quote_label.pack(pady=5)
   self.paint_quote()
  if name=='Library':
   library_total=len(vs); query=getattr(self,'library_query','').casefold().split()
   if query:
    def matches(v):
     creator=self.creator_for(v)
     haystack=' '.join(str(v.get(k) or '') for k in ('title','channel','description'))+' '+(creator.get('name','') if creator else '')
     return all(word in haystack.casefold() for word in query)
    vs=[v for v in vs if matches(v)]
    if not vs:self.label(self.main,'No matching videos in your library.',11,fg=MUTED).pack(pady=8)
   self.footer.update_idletasks(); self.main.update_idletasks()
   count_label=self.label(self.footer,(f'{len(vs):,} of {library_total:,} videos match' if query else f'{len(vs):,} video'+('' if len(vs)==1 else 's')+' in your library'),10,fg=MUTED)
   self.home_footer_widgets.append(count_label)
   count_label.place(x=max(0,self.main.winfo_rootx()-self.footer.winfo_rootx()),rely=0.5,anchor='w'); count_label.lift()
  self.virtual_grid(vs,st)
 def home_page(self):
  today=datetime.datetime.now().astimezone(); month=today.strftime('%B'); key=(today.year,today.month)
  body=TextureFrame(self.main,bg=BG); body.pack(fill='both',expand=True,pady=(12,4))
  board=TextureFrame(body,bg=PANEL,padx=12,pady=12,width=350); board.pack(side='right',fill='y',padx=(12,0)); board.pack_propagate(False)
  board_heading=self.label(board,'Hottest videos from '+month,16,bg=PANEL,justify='left'); board_heading.pack(anchor='w',pady=(0,4))
  def resize_board(e):
   width=max(190,min(350,int(e.width*.30))); board.configure(width=width); board_heading.configure(wraplength=max(140,width-24))
  body.bind('<Configure>',resize_board,add='+')
  self.label(board,'Monthly leaderboard · Top 25',10,bg=PANEL,fg=MUTED).pack(anchor='w',pady=(0,10))
  c=tk.Canvas(board,bg=PANEL,highlightthickness=0,yscrollincrement=1); c.smooth_wheel=True; c.wheel_target=None; c.wheel_job=None
  sb=DarkScrollbar(board,orient='vertical',command=lambda *args:self.direct_scroll(c,*args)); sb.pack(side='right',fill='y'); c.configure(yscrollcommand=sb.set); c.pack(fill='both',expand=True); self.active_canvas=c
  rows=tk.Frame(c,bg=PANEL); win=c.create_window(0,0,window=rows,anchor='nw'); rows.bind('<Configure>',lambda e:c.configure(scrollregion=c.bbox('all'))); c.bind('<Configure>',lambda e:c.itemconfigure(win,width=e.width))
  ranked=[]
  for v in self.d['videos']:
   if v.get('meh') or 0<rating(v)<=2.5:continue
   scores=[]
   for e in v.get('entries',[]):
    try:
     t=datetime.datetime.fromisoformat(e['created']).astimezone()
     if (t.year,t.month)==key:scores.append(float(e['rating']))
    except (ValueError,KeyError,TypeError):continue
   if scores:ranked.append((sum(scores)/len(scores),len(scores),v))
  ranked.sort(key=lambda x:(-x[0],-x[1],x[2]['title'].casefold(),x[2]['id']))
  if self.skin=='Obsidian':
   rows.destroy(); c.destroy()
   c=MetalCanvas(board,bg=BG,highlightthickness=0,yscrollincrement=1); c.smooth_wheel=True; c.wheel_target=None; c.wheel_job=None; c.pack(fill='both',expand=True); sb.command=lambda *args:self.direct_scroll(c,*args); c.configure(yscrollcommand=sb.set); self.active_canvas=c
   refs=[]
   def board_layout(e):
    c.delete('all'); refs.clear(); w=e.width
    if not ranked:c.create_text(8,15,text='Rate a video this month to start your leaderboard.',width=max(40,w-16),anchor='nw',fill=MUTED)
    for i,(score,count,v) in enumerate(ranked[:25]):
     y=i*66+2; tag='rank'+str(i); c.glass_panel(0,y,w,62,tag); color=('#d67c85',GOLD,'#c0c0c0','#b87946')[i] if i<4 else GOLD
     c.create_text(7,y+30,text=('🏆' if i<4 else '●')+' '+str(i+1),fill=color,anchor='w',tags=tag,font=('Segoe UI Symbol',10))
     try:
      photo=ImageTk.PhotoImage(thumbnail_gloss(ImageOps.fit(Image.open(CACHE/(v['youtube_id']+'.jpg')).convert('RGB'),(64,36)),4,False)); refs.append(photo); c.create_image(47,y+13,image=photo,anchor='nw',tags=tag)
     except Exception:pass
     title=v['title']; title=title if len(title)<=48 else title[:45]+'…'; c.create_text(119,y+5,text=title,width=max(40,w-124),anchor='nw',fill=FG,font=('Segoe UI',10),tags=tag)
     r=min(5.5,score); c.create_text(119,y+48,text='★'*min(5,int(r))+' '+('S+' if r==5.5 else f'{r:.2f}'.rstrip('0').rstrip('.')),fill=RED if r>5 else GOLD,anchor='w',tags=tag,font=('Segoe UI',10)); c.tag_bind(tag,'<Button-1>',lambda ev,v=v:self.video(v)); c.tag_bind(tag,'<Enter>',lambda ev:c.configure(cursor='hand2')); c.tag_bind(tag,'<Leave>',lambda ev:c.configure(cursor=''))
    c.configure(scrollregion=(0,0,w,max(e.height,len(ranked[:25])*66)))
   c.bind('<Configure>',board_layout)
  else:
   if not ranked:self.label(rows,'Rate a video this month to start your leaderboard.',11,bg=PANEL,fg=MUTED,wraplength=260,justify='left').pack(anchor='w',pady=12)
   for i,(score,count,v) in enumerate(ranked[:25]):
    row=tk.Frame(rows,bg=PANEL); row.pack(fill='x',pady=4)
    color=('#d67c85',GOLD,'#c0c0c0','#b87946')[i] if i<4 else GOLD
    medal=tk.Canvas(row,width=26,height=28,bg=PANEL,highlightthickness=0); medal.pack(side='left')
    if i<4:
     medal.create_polygon(7,3,19,3,18,13,13,17,8,13,fill=color); medal.create_arc(2,4,12,14,start=90,extent=180,style='arc',outline=color,width=2); medal.create_arc(14,4,24,14,start=-90,extent=180,style='arc',outline=color,width=2); medal.create_line(13,15,13,22,fill=color,width=2); medal.create_line(7,23,19,23,fill=color,width=3)
    else:
     medal.create_polygon(6,2,11,2,15,12,10,12,fill=color); medal.create_polygon(15,2,20,2,16,12,11,12,fill=color); medal.create_oval(6,10,20,24,fill=color,outline='')
    self.label(row,str(i+1),9,bg=PANEL,fg=color,width=2).pack(side='left')
    thumb=tk.Frame(row,bg=PANEL,width=66,height=40); thumb.pack(side='left',padx=4); thumb.pack_propagate(False); self.thumb(thumb,v,64,lambda v=v:self.video(v))
    info=tk.Frame(row,bg=PANEL); info.pack(side='left',fill='x',expand=True)
    title=self.label(info,v['title'] if len(v['title'])<=48 else v['title'][:45]+'…',10,bg=PANEL,wraplength=180,justify='left',anchor='w',cursor='hand2'); title.pack(fill='x'); title.bind('<Button-1>',lambda e,v=v:self.video(v))
    self.rating_widget(info,min(5.5,int(score*2+.5)/2),11,PANEL).pack(anchor='w')
  center=tk.Frame(body,bg=BG); center.pack(side='left',fill='both',expand=True)
  if self.skin=='Obsidian':
   dock=MetalCanvas(center,bg=BG,height=184,highlightthickness=0); dock.pack(side='bottom',fill='x',pady=(12,0)); creators=self.d.get('creators',[]); chosen=random.sample(creators,min(5,len(creators))); dock_refs=[]
   def dock_layout(e):
    dock.delete('all'); dock_refs.clear(); dock.glass_panel(0,0,e.width,e.height); dock.create_text(15,20,text='Creators',fill=FG,font=('Segoe UI',16),anchor='nw'); link=dock.create_text(e.width-20,24,text='View all',fill=FG,anchor='ne'); dock.tag_bind(link,'<Button-1>',lambda ev:self.show('Creators'))
    for i,creator in enumerate(chosen):
     x=(i+.5)*e.width/len(chosen); tag='dock'+str(i); photo=self.creator_photo(creator,64,PANEL); dock_refs.append(photo); dock.create_image(x,92,image=photo,tags=tag); dock.create_text(x,140,text=creator['name'],width=max(60,e.width/len(chosen)-12),justify='center',fill=FG,font=('Segoe UI',10),anchor='n',tags=tag); dock.tag_bind(tag,'<Button-1>',lambda ev,cr=creator:self.show('Creator: '+cr['id'])); dock.tag_bind(tag,'<Enter>',lambda ev:dock.configure(cursor='hand2')); dock.tag_bind(tag,'<Leave>',lambda ev:dock.configure(cursor=''))
   dock.bind('<Configure>',dock_layout)
  else:
   dock=tk.Frame(center,bg=PANEL,padx=12,pady=14); dock.pack(side='bottom',fill='x',pady=(12,0))
   heading=tk.Frame(dock,bg=PANEL); heading.pack(fill='x'); self.label(heading,'Creators',16,bg=PANEL).pack(side='left'); self.btn(heading,'View all',lambda:self.show('Creators')).pack(side='right')
   strip=tk.Frame(dock,bg=PANEL); strip.pack(fill='x',pady=(12,0)); creators=self.d.get('creators',[])
   for i,creator in enumerate(random.sample(creators,min(5,len(creators)))):
    strip.grid_columnconfigure(i,weight=1,uniform='creator'); tile=tk.Frame(strip,bg=PANEL); tile.grid(row=0,column=i,sticky='nsew',padx=3)
    avatar=self.creator_avatar(tile,creator,64,PANEL); avatar.pack(); name=self.label(tile,creator['name'],10,bg=PANEL,wraplength=100,justify='center'); name.pack(pady=(6,0))
    for widget in (avatar,name):widget.configure(cursor='hand2'); widget.bind('<Button-1>',lambda e,cr=creator:self.show('Creator: '+cr['id']))
   if not creators:self.label(strip,'Add your favourite creators to make this space your own.',11,bg=PANEL,fg=MUTED,wraplength=320).pack(pady=8)
  greeting=tk.Frame(center,bg=BG); greeting.pack(fill='both',expand=True); content=tk.Frame(greeting,bg=BG); content.place(relx=.5,rely=.45,anchor='center')
  home_logo=Image.open(BASE/('christmas-vintage-logo.png' if self.skin=='Christmas Classic' else 'bliss_logo.png' if self.skin=='Bliss' else 'logo.webp')).convert('RGBA')
  bounds=home_logo.getchannel('A').point(lambda a:255 if a>32 else 0).getbbox()
  if bounds:home_logo=home_logo.crop(bounds)
  if self.skin=='Obsidian':
   content.destroy(); gc=MetalCanvas(greeting,bg=BG,highlightthickness=0); gc.pack(fill='both',expand=True)
   brand=gc.create_image(0,0); quote=gc.create_text(0,0,text='',fill='#d8c49a',font=('Segoe UI',11),width=380,justify='center')
   class QuoteProxy:
    def winfo_exists(self):return gc.winfo_exists()
    def configure(self,**kw):gc.itemconfigure(quote,text=kw.get('text',''),fill=kw.get('fg','#d8c49a'))
   def layout_greeting(e):
    x=e.width/2; y=e.height*.45; im=home_logo.copy(); im.thumbnail((max(1,min(620,int(e.width*.68))),max(1,int(e.height*.30))),Image.Resampling.LANCZOS)
    gc.brand_photo=ImageTk.PhotoImage(alpha_brand(im),master=gc); gc.itemconfigure(brand,image=gc.brand_photo); gc.coords(brand,x,y-25); gc.coords(quote,x,y-25+gc.brand_photo.height()/2+34); gc.itemconfigure(quote,width=max(80,min(600,e.width-40)))
   gc.bind('<Configure>',layout_greeting); self.quote_label=QuoteProxy(); self.paint_quote()
  else:
   brand=tk.Label(content,bg=BG,bd=0,highlightthickness=0); brand.pack()
   def resize_brand(e):
    im=home_logo.copy(); im.thumbnail((max(1,min(620,int(e.width*.68))),max(1,int(e.height*.30))),Image.Resampling.LANCZOS); brand.photo=ImageTk.PhotoImage(alpha_brand(im),master=brand); brand.configure(image=brand.photo)
   greeting.bind('<Configure>',resize_brand,add='+')
   self.quote_label=self.label(content,'',11,fg=MUTED,wraplength=380,justify='center'); self.quote_label.pack(pady=18); self.paint_quote()

 def lounge_preview(self,parent):
  c=tk.Canvas(parent,bg='#151b24',highlightthickness=1,highlightbackground='#343d48',height=230)
  c.pack(fill='both',expand=True,padx=12,pady=(4,8))
  pos=[3,5]; seated=[False]; geom={}
  def draw(event=None):
   c.delete('all')
   W=c.winfo_width(); H=c.winfo_height()
   if W<40 or H<40:return
   scale=min(W/640,H/350); ox=W/2; oy=H*.24
   def p(x,y,z=0):return (round(ox+(x-y)*24*scale),round(oy+(x+y)*12*scale-z*scale))
   def poly(points,color,outline='#222a32'):
    c.create_polygon([q for pt in points for q in p(*pt)],fill=color,outline=outline)
   def block(x,y,w,d,h,top,front,side,z=0):
    poly([(x,y,z+h),(x+w,y,z+h),(x+w,y+d,z+h),(x,y+d,z+h)],top)
    poly([(x,y+d,z),(x+w,y+d,z),(x+w,y+d,z+h),(x,y+d,z+h)],front)
    poly([(x+w,y,z),(x+w,y+d,z),(x+w,y+d,z+h),(x+w,y,z+h)],side)
   poly([(0,0,0),(8,0,0),(8,8,0),(0,8,0)],'#8c7661')
   poly([(0,0,0),(0,8,0),(0,8,96),(0,0,96)],'#465463')
   poly([(0,0,0),(8,0,0),(8,0,96),(0,0,96)],'#344351')
   for x in range(8):
    for y in range(8):poly([(x,y,0),(x+1,y,0),(x+1,y+1,0),(x,y+1,0)],'#8b7764' if (x+y)%2 else '#937e69','#756454')
   poly([(2,3,1),(6,3,1),(6,6,1),(2,6,1)],'#354e62','#587386')
   block(2,.45,3.8,.65,20,'#71604e','#493c32','#574638')
   block(2.5,.55,2.8,.22,42,'#35424b','#121b25','#222d37',20)
   poly([(2.65,.79,24),(5.15,.79,24),(5.15,.79,57),(2.65,.79,57)],'#183b55','#66879b')
   block(.5,2.6,1.4,3.5,17,'#54788d','#324f63','#3b5c71')
   block(.5,2.6,.35,3.5,39,'#7294a6','#426477','#38566a')
   block(.5,2.6,1.4,.35,28,'#7294a6','#426477','#38566a')
   block(.5,5.75,1.4,.35,28,'#7294a6','#426477','#38566a')
   block(3,6.3,3.3,1.2,17,'#54788d','#324f63','#3b5c71')
   block(3,7.2,3.3,.3,39,'#7294a6','#426477','#38566a')
   block(3.2,3.8,2,1.2,16,'#a68b68','#69523e','#7e654b')
   block(6.8,.7,.7,.7,18,'#a58a6c','#6e5341','#81654c')
   for dx,dy,z in [(0,0,30),(.2,.2,44),(-.2,.1,38)]:
    X,Y=p(7.15+dx,1.05+dy,z); rr=9*scale;c.create_oval(X-rr,Y-rr,X+rr,Y+rr,fill='#4c805d',outline='#365c43')
   X,Y=p(*pos); k=max(.4,scale)
   c.create_oval(X-12*k,Y-5*k,X+12*k,Y+5*k,fill='#554a42',outline='')
   c.create_rectangle(X-7*k,Y-15*k,X-1*k,Y,fill='#25323d',outline='')
   c.create_rectangle(X+1*k,Y-15*k,X+7*k,Y,fill='#25323d',outline='')
   c.create_rectangle(X-10*k,Y-35*k,X+10*k,Y-13*k,fill='#416f9c',outline='#243c55')
   c.create_rectangle(X-8*k,Y-49*k,X+8*k,Y-33*k,fill='#d6ad8d',outline='#765b49')
   c.create_rectangle(X-9*k,Y-53*k,X+9*k,Y-44*k,fill='#514236',outline='')
   c.create_rectangle(X-5*k,Y-42*k,X-3*k,Y-39*k,fill='#20242a',outline='')
   c.create_rectangle(X+3*k,Y-42*k,X+5*k,Y-39*k,fill='#20242a',outline='')
   geom.update(scale=scale,ox=ox,oy=oy)
   c.create_text(12,12,anchor='nw',text='SafeTube Lounge',fill='#dbe5ee',font=('Segoe UI',11,'bold'))
   c.create_text(W-12,12,anchor='ne',text='LOCAL PREVIEW',fill='#91a5b8',font=('Segoe UI',9))
   c.create_text(W/2,H-12,text='Click the floor to move your avatar',fill='#a9b8c5',font=('Segoe UI',9))
  def move(e):
   if not geom:return
   k=geom['scale']; a=(e.x-geom['ox'])/(24*k); b=(e.y-geom['oy'])/(12*k)
   x=int((a+b)/2); y=int((b-a)/2)
   if 0<=x<8 and 0<=y<8 and (x,y) not in {(3,4),(4,4),(3,5),(4,5)}:
    pos[:]=[x+.5,y+.5]; draw()
  c.bind('<Configure>',draw); c.bind('<Button-1>',move)

 def load_logo(self):
  im=Image.open(BASE/('christmas-vintage-logo.png' if self.skin=='Christmas Classic' else 'bliss_logo.png' if self.skin=='Bliss' else 'logo.webp')).convert('RGBA')
  im.thumbnail((185,65),Image.Resampling.LANCZOS)
  self.logo=ImageTk.PhotoImage(alpha_brand(im))

 def apply_skin(self,name):
  if name not in ('Obsidian','Christmas Classic'):return
  self.skin=name; set_palette(name); self.d['settings']['skin']=name; self.save()
  self.root.configure(bg=BG)
  self.load_logo()
  if hasattr(self,'logo_label'): self.logo_label.configure(image=self.logo)
  for frame in (self.header,self.footer,self.main,self.nav):
   frame.configure(bg=PANEL if frame is self.nav else BG)
   if frame is self.nav: frame.configure(highlightbackground=EDGE)
   if isinstance(frame,TextureFrame):frame._texture_resize()
   if frame is not self.main:
    for child in frame.winfo_children():
     if child is getattr(frame,"_texture_label",None):continue
     if isinstance(child,tk.Button):
      child.configure(bg=PANEL,fg=FG,activebackground=ACTIVE,activeforeground=FG)
      if hasattr(child,'action_icon'):
       child.action_image=nav_icon(child.action_icon,FG); child.configure(image=child.action_image)
     elif isinstance(child,tk.Label): child.configure(bg=BG,fg=FG)
  self.nav_canvas.configure(bg=PANEL); self.nav_list.configure(bg=PANEL); self.nav_list._texture_resize()
  self.refresh_nav_icons(); self.thumb_cache.clear(); self.star_cache.clear(); self.show('Skins')
 def skins_page(self):
  self.label(self.main,'Choose a look for your library. Changes apply immediately and are saved.',11).pack(anchor='w',pady=(4,12))
  f=self.scroll(); f.grid_columnconfigure(0,weight=1); f.grid_columnconfigure(1,weight=1)
  for i,(name,palette) in enumerate([('Obsidian',SKINS['Obsidian']),('Christmas Classic',SKINS['Christmas Classic'])]):
   bg,panel,top,edge,accent=palette
   tile=tk.Frame(f,bg=panel,highlightbackground=accent if name==self.skin else edge,highlightthickness=1,padx=12,pady=10); tile.grid(row=i//2,column=i%2,sticky='nsew',padx=6,pady=6)
   preview=tk.Canvas(tile,width=260,height=115,bg=bg,highlightthickness=0); preview.pack(fill='x')
   if name=='Azure Dream':
    with Image.open(BASE/'azure_frames'/'000.jpg') as im: photo=ImageTk.PhotoImage(im.resize((260,115)))
    self.images.append(photo); preview.create_image(0,0,image=photo,anchor='nw')
   preview.create_rectangle(8,8,50,107,fill=panel,outline=edge); preview.create_rectangle(12,15,46,27,fill=accent,outline='')
   for y in range(36,100,12):preview.create_line(17,y,40,y,fill=MUTED)
   preview.create_rectangle(100,10,210,21,fill=panel,outline=edge)
   for x in (59,125,191):
    im=ImageTk.PhotoImage(skin_surface(60,72,top,panel,5)); self.images.append(im); preview.create_image(x,32,image=im,anchor='nw'); preview.create_rectangle(x+4,37,x+56,76,fill=mix(panel,accent,.22),outline=''); preview.create_line(x+5,84,x+49,84,fill='#344b3a' if name=='Bliss' else '#eeeeef'); preview.create_line(x+5,94,x+33,94,fill=accent)
   self.label(tile,'Classic' if name=='Obsidian' else 'Christmas Vintage' if name=='Christmas Classic' else name,15,bg=panel,fg='#344b3a' if name=='Bliss' else '#eeeeef').pack(anchor='w',pady=(8,2))
   button=self.btn(tile,'Applied' if name==self.skin else 'Apply skin',lambda n=name:self.apply_skin(n)); button.pack(anchor='e'); button.configure(state='disabled' if name==self.skin else 'normal',disabledforeground=MUTED)
 def discovery_creator_name(self,item):
  cid=item.get('channel_id',''); creator=self.creator_for({'channel':item.get('channel',''),'channel_url':'https://www.youtube.com/channel/'+cid if cid else ''})
  return creator['name'] if creator else ''
 def creator_for(self,v):
  creators=self.d.get('creators',[]); url=v.get('channel_url','').rstrip('/').lower(); name=v.get('channel','').strip().casefold()
  if v.get('creator_id'): return next((c for c in creators if c['id']==v['creator_id']),None)
  matches=[c for c in creators if url and (url in [a.rstrip('/').lower() for a in c.get('aliases',[])] or (c.get('channel_id') and url.endswith('/'+c['channel_id'].lower())))]
  if not matches and name: matches=[c for c in creators if c['name'].strip().casefold()==name]
  return matches[0] if len(matches)==1 else None
 def creator_stats(self,c):
  videos=[v for v in self.d['videos'] if self.creator_for(v)==c]
  scores=[rating(v) for v in videos if v.get('entries')]
  return len(videos),round(sum(scores)/len(scores),2) if scores else 0
 def creator_rating_widget(self,p,score,size,bg):
  frame=self.rating_widget(p,score,size,bg)
  if score:frame.number.configure(text="S+" if score==5.5 else f"{score:g}")
  return frame
 def creator_count_text(self,count):
  return f"{count} {'video' if count==1 else 'videos'} in your library"
 def creator_photo(self,creator,size,bg=None):
  bg=PANEL if bg is None else bg
  import base64
  gloss=bool(self.d['settings'].get('thumbnail_gloss',True))
  def make():
   im=Image.new('RGB',(size,size),EDGE)
   try:
    with Image.open(io.BytesIO(base64.b64decode(creator.get('avatar','')))) as src: im=ImageOps.fit(src.convert('RGB'),(size,size))
   except Exception: pass
   im=im.convert('RGBA')
   if gloss: im.alpha_composite(glass_overlay(size,size,size//2))
   mask=Image.new('L',(size*3,size*3)); ImageDraw.Draw(mask).ellipse((0,0,size*3-1,size*3-1),fill=255); im.putalpha(mask.resize((size,size),Image.Resampling.LANCZOS)); return im
  if not hasattr(self,'creator_cache'): self.creator_cache=OrderedDict()
  return self.cached_photo(self.creator_cache,(creator['id'],creator.get('avatar',''),size,bg,gloss),make,256)
 def creator_avatar(self,p,c,size=56,bg=None):
  bg=PANEL if bg is None else bg
  photo=self.creator_photo(c,size,bg); l=tk.Label(p,image=photo,bg=bg,bd=0); l.image=photo; return l
 def creator_categories(self):
  categories=self.d.setdefault('creator_categories',[{'id':k,'name':n,'icon':i} for k,n,i in (
   ('comedy','Comedy','😂'),('food','Food','🍴'),('sports','Sports','⚽'),('spirituality','Spirituality','☀'),('education','Education','🎓'),('art','Art','🎨'),('news','News','📰'),('music','Music','♫'),('gaming','Gaming','🎮'),('science','Science','🔬'),('technology','Technology','💻'),('fitness','Health & Fitness','💪'),('film','Film','🎬'),('travel','Travel','✈'),('nature','Nature','🌿'),('history','History','🏛'))])
  for category in categories:
   if category['id']=='fitness':category['name']='Health & Fitness'
  for k,n,i in (('kids','Kids','👶'),('entertainment','Entertainment','🍿'),('documentary','Documentary','📹'),('pranks','Pranks','🤡'),('vlog','Vlog','🎥'),('mental_health','Mental Health','🧠'),('therapy','Therapy','💬'),('conspiracy_theory','Conspiracy Theory','👁'),('occult_knowledge','Occult Knowledge','🔮'),('creative_writing','Creative Writing','✍'),('lifestyle','Lifestyle','🌱')):
   if not any(x['id']==k or x['name'].casefold()==n.casefold() for x in categories):categories.append({'id':k,'name':n,'icon':i})
  return categories
 def edit_creator_categories(self,c):
  win=tk.Toplevel(self.root); win.withdraw(); win.configure(bg=EDGE); win.overrideredirect(True); win.attributes('-topmost',True)
  w,h=min(760,self.root.winfo_width()-24),min(780,self.root.winfo_height()-24); win.geometry(f'{w}x{h}+{self.root.winfo_rootx()+max(0,(self.root.winfo_width()-w)//2)}+{self.root.winfo_rooty()+max(0,(self.root.winfo_height()-h)//2)}')
  area=tk.Frame(win,bg=BG); area.pack(fill='both',expand=True,padx=1,pady=1)
  canvas=tk.Canvas(area,bg=BG,highlightthickness=0); sb=tk.Scrollbar(area,command=canvas.yview,width=9,bg='#454545',troughcolor='#171717',activebackground='#606060',relief='flat',bd=0,highlightthickness=0,elementborderwidth=0); sb.pack(side='right',fill='y'); canvas.pack(side='left',fill='both',expand=True); canvas.configure(yscrollcommand=sb.set)
  body=tk.Frame(canvas,bg=BG); window=canvas.create_window((0,0),window=body,anchor='nw')
  body.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all'))); canvas.bind('<Configure>',lambda e:canvas.itemconfigure(window,width=e.width))
  self.label(body,'Categories for '+c['name'],16).pack(pady=16)
  checks=tk.Frame(body,bg=BG); checks.pack(fill='x',padx=20)
  selected=set(c.get('category_ids',[]))
  def toggle(k,v):
   if v:selected.add(k)
   else:selected.discard(k)
   c['category_ids']=sorted(selected); self.save()
  def redraw():
   for child in checks.winfo_children():child.destroy()
   for i,cat in enumerate(sorted(self.creator_categories(),key=lambda x:x['name'].casefold())):
    v=tk.BooleanVar(value=cat['id'] in selected)
    b=tk.Checkbutton(checks,text=cat['icon']+'  '+cat['name'],variable=v,command=lambda k=cat['id'],v=v:toggle(k,v.get()),bg=BG,fg=FG,selectcolor=PANEL,activebackground=PANEL,activeforeground=FG,anchor='w',font=('Segoe UI',11))
    b.grid(row=i//2,column=i%2,sticky='ew',padx=5,pady=3)
   checks.columnconfigure(0,weight=1); checks.columnconfigure(1,weight=1)
  redraw()
  self.label(body,'Create a custom category',12).pack(pady=(10,4))
  icons='😂 🍴 ⚽ ☀ 🎓 🎨 📰 ♫ 🎮 🔬 💻 💪 🎬 ✈ 🌿 🏛 ★ ♥ 📚 🐾 🚗 🔧 🏠 💡 🎭 🎸 🎤 🧘 🌎 🧠 💰 📷 🎯 🍎 ☕ 🏆 ⚙ ✎ 👶 🍿 📹 🤡 🎥'.split()
  icon=tk.StringVar(value=icons[0]); palette=tk.Frame(body,bg=BG); palette.pack(padx=10)
  for i,symbol in enumerate(icons):
   tk.Radiobutton(palette,text=symbol,variable=icon,value=symbol,indicatoron=False,bg=PANEL,fg=FG,selectcolor=SELECT,activebackground=HOVER,activeforeground=FG,width=3,font=('Segoe UI Emoji',12)).grid(row=i//10,column=i%10,padx=1,pady=1)
  name=tk.StringVar(); entry=tk.Entry(body,textvariable=name,bg=PANEL,fg=FG,insertbackground=FG); entry.pack(fill='x',padx=20,pady=6)
  def create():
   n=name.get().strip()
   if not n:return
   if any(x['name'].casefold()==n.casefold() for x in self.creator_categories()):messagebox.showerror('Category','That category already exists.',parent=win); return
   k=uid(); self.creator_categories().append({'id':k,'name':n,'icon':icon.get()}); toggle(k,True); name.set(''); redraw()
  self.btn(body,'+ Create category',create).pack(pady=3)
  def close():
   win.destroy(); self.show('Creator: '+c['id'])
  self.btn(body,'Done',close).pack(pady=8); win.protocol('WM_DELETE_WINDOW',close); win.bind('<Escape>',lambda e:close())
  def wheel(e):
   canvas.yview_scroll(-int(e.delta/120) if abs(e.delta)>=120 else (-1 if e.delta>0 else 1),'units'); return 'break'
  win.bind('<MouseWheel>',wheel)
  win.update_idletasks(); win.deiconify(); win.lift(); win.focus_force()
  # Non-modal: a hidden dialog must never lock the main application.
  win.after(100,lambda:win.lift() if win.winfo_exists() else None)
 def sorted_saved_creators(self):
  rows=list(self.d.get('creators',[]))
  active=getattr(self,'creator_category_filter','')
  if active:rows=[c for c in rows if active in c.get('category_ids',[])]
  choice=self.d['settings'].get('saved_creator_sort','Alphabetical: A–Z')
  if choice=='Recently added':return list(reversed(rows))
  if choice=='Oldest added':return rows
  if choice.startswith('Subscribers:'):
   def key(c):
    try:return (0,int(c['subscriber_count'])*(-1 if choice=='Subscribers: highest to lowest' else 1),c['name'].casefold())
    except (KeyError,ValueError,TypeError):return (1,0,c['name'].casefold())
   return sorted(rows,key=key)
  return sorted(rows,key=lambda c:c['name'].casefold(),reverse=choice=='Alphabetical: Z–A')
 def creators_page(self):
  toolbar=TextureFrame(self.main,bg=BG); toolbar.pack(fill='x',pady=10)
  self.btn(toolbar,'+  Add new creator',self.add_creator).pack(side='right')
  options=('Alphabetical: A–Z','Alphabetical: Z–A','Recently added','Oldest added','Subscribers: highest to lowest','Subscribers: lowest to highest')
  current=self.d['settings'].get('saved_creator_sort',options[0])
  def change_sort(value):
   self.d['settings']['saved_creator_sort']=value; self.save(); self.show('Creators')
  control=tk.Menubutton(toolbar,text=current+'  ▾',bg=PANEL,fg=FG,activebackground=HOVER,activeforeground=FG,relief='flat',padx=12,pady=7,cursor='hand2',font=('Segoe UI',10))
  menu=tk.Menu(control,tearoff=False,bg=PANEL,fg=FG,activebackground=SELECT,activeforeground=FG,font=('Segoe UI',10))
  for option in options:menu.add_command(label=option,command=lambda o=option:change_sort(o))
  control.configure(menu=menu); control.pack(side='right',padx=8); self.label(toolbar,'Sort by',10,fg=MUTED).pack(side='right')
  active=getattr(self,'creator_category_filter','')
  used={k for c in self.d.get('creators',[]) for k in c.get('category_ids',[])}
  cats=sorted([x for x in self.creator_categories() if x['id'] in used],key=lambda x:x['name'].casefold())
  chosen=next((x for x in cats if x['id']==active),None)
  if not chosen:self.creator_category_filter=''
  filter_btn=tk.Menubutton(toolbar,text=(chosen['icon']+' '+chosen['name'] if chosen else '☷')+'  ▾',bg=PANEL,fg=FG,activebackground=HOVER,activeforeground=FG,relief='flat',padx=10,pady=7,font=('Segoe UI',10))
  filter_menu=tk.Menu(filter_btn,tearoff=False,bg=PANEL,fg=FG,activebackground=SELECT,activeforeground=FG)
  def filter_by(k):
   self.creator_category_filter=k; self.show('Creators')
  filter_menu.add_command(label='All creators',command=lambda:filter_by(''))
  for cat in cats:filter_menu.add_command(label=cat['icon']+'  '+cat['name'],command=lambda k=cat['id']:filter_by(k))
  filter_btn.configure(menu=filter_menu); filter_btn.pack(side='right',padx=5)
  creators=self.sorted_saved_creators(); total=len(self.d.get('creators',[]))
  counter=self.label(self.footer,f'{len(creators):,} of {total:,} creators' if len(creators)!=total else f'{total:,} creator'+('' if total==1 else 's'),10,fg=MUTED)
  self.footer.update_idletasks(); self.main.update_idletasks()
  self.home_footer_widgets.append(counter)
  counter.place(x=max(0,self.main.winfo_rootx()-self.footer.winfo_rootx()),rely=0.5,anchor='w'); counter.lift()
  mode=self.d['settings'].get('creators_view','Spotlight View')
  def change(value):
   self.d['settings']['creators_view']=value; self.save(); self.show('Creators')
  for value in ('List','Spotlight View'):
   b=self.btn(toolbar,value,lambda v=value:change(v)); b.pack(side='left',padx=(0,4))
   if mode==value:
    b.configure(bg=SELECT); b.bind('<Leave>',lambda e,b=b:b.configure(bg=SELECT))
  def toggle_hover_source():
   settings=self.d['settings']; settings['creator_hover_source']='library' if settings.get('creator_hover_source','youtube')=='youtube' else 'youtube'
   self.creator_hover_close(); self.save(); self.show('Creators')
  source=self.d['settings'].get('creator_hover_source','youtube')
  source_btn=self.btn(toolbar,'▣' if source=='library' else '▶',toggle_hover_source)
  source_btn.pack(side='left',padx=(4,0))
  self.label(toolbar,'SafeTube View' if source=='library' else 'YouTube View',10,fg=MUTED).pack(side='left',padx=6)
  if mode=='Spotlight View':return self.creators_spotlight_grid()
  canvas=MetalCanvas(self.main,bg=BG,highlightthickness=0,yscrollincrement=1)
  canvas.smooth_wheel=True; canvas.wheel_target=None; canvas.wheel_job=None
  sb=DarkScrollbar(self.main,orient='vertical',command=lambda *args:self.direct_scroll(canvas,*args)); sb.pack(side='right',fill='y'); canvas.pack(fill='both',expand=True); canvas.configure(yscrollcommand=sb.set); self.active_canvas=canvas
  creators=self.sorted_saved_creators(); photos=[]; rows=[]
  rh=122
  for i,c in enumerate(creators):
   y=i*rh+5; tag=f'creator{i}'; rect=canvas.create_rectangle(5,y,10,y+112,fill=PANEL,outline=''); rows.append(rect)
   avatar=self.creator_photo(c,56,PANEL); photos.append(avatar); canvas.create_image(19,y+56,image=avatar,anchor='w',tags=tag)
   name=canvas.create_text(91,y+24,text=c['name'],fill=FG,font=('Segoe UI',16),anchor='w',tags=tag)
   count,score=self.creator_stats(c); canvas.create_text(91,y+49,text=self.creator_count_text(count)+' · '+(subscriber_text(c['subscriber_count']) if c.get('subscriber_count') is not None else 'Subscribers unavailable'),fill=MUTED,font=('Segoe UI',10),anchor='w')
   if score:
    stars=self.cached_photo(self.star_cache,(score,15,PANEL,1),lambda:star_image(score,15,PANEL),512); photos.append(stars); canvas.create_image(91,y+76,image=stars,anchor='w'); canvas.create_text(91+stars.width()+8,y+76,text='S+' if score==5.5 else f'{score:g}',fill=RED if score>5 else GOLD,font=('Segoe UI',11),anchor='w')
   else: canvas.create_text(91,y+76,text='Unrated',fill=MUTED,font=('Segoe UI',11),anchor='w')
   canvas.tag_bind(tag,'<Button-1>',lambda e,c=c:self.show('Creator: '+c['id']))
   canvas.tag_bind(tag,'<Enter>',lambda e,n=name:(canvas.itemconfigure(n,fill=BLUE),canvas.configure(cursor='hand2')))
   canvas.tag_bind(tag,'<Leave>',lambda e,n=name:(canvas.itemconfigure(n,fill=FG),canvas.configure(cursor='')))
  canvas.creator_photos=photos
  empty=canvas.create_text(0,40,text='Add a YouTube creator to begin your collection.',fill=MUTED,font=('Segoe UI',12)) if not creators else None
  def layout(e):
   canvas.delete('creator_glass')
   for i,rect in enumerate(rows):
    canvas.coords(rect,5,i*rh+5,max(6,e.width-5),i*rh+117)
    if canvas.metal_enabled:
     canvas.itemconfigure(rect,fill=''); panel=canvas.glass_panel(5,i*rh+5,e.width-10,112,'creator_glass'); canvas.tag_lower(panel,rect)
   if empty is not None: canvas.coords(empty,e.width/2,40)
   canvas.configure(scrollregion=(0,0,e.width,max(e.height,len(creators)*rh)))
  canvas.bind('<Configure>',layout)
 def creator_hover_close(self):
  job=getattr(self,'creator_hover_job',None)
  if job is not None:
   self.root.after_cancel(job); self.creator_hover_job=None
  popup=getattr(self,'creator_hover_popup',None)
  if popup is not None:
   popup.destroy(); self.creator_hover_popup=None
  self.creator_hover_id=None
 def creator_hover_prepare(self,c,urgent=False):
  if self.d['settings'].get('creator_hover_source','youtube')=='library':return
  from concurrent.futures import ThreadPoolExecutor
  if not hasattr(self,'creator_hover_pool'):
   self.creator_hover_pool=ThreadPoolExecutor(max_workers=3)
   self.creator_hover_fast_pool=ThreadPoolExecutor(max_workers=2)
   self.creator_hover_ready={}; self.creator_hover_pending={}; self.creator_hover_last={}
  ident=c['id']; ready=self.creator_hover_ready.get(ident)
  if ready and time.monotonic()-ready[0]<900:return
  if ident in self.creator_hover_pending:return
  def work():
   key=read_api_key()
   if not key:raise ValueError('Set your YouTube API key in Settings.')
   rows,_=youtube_search(key,'','video',creator=dict(c),hover_sample=True)
   if not rows:raise ValueError('No public videos available.')
   random.shuffle(rows)
   def load(item):
    item=dict(item)
    try:
     with urllib.request.urlopen('https://i.ytimg.com/vi/'+item['id']+'/mqdefault.jpg',timeout=4) as response:raw=response.read(500000)
     with Image.open(io.BytesIO(raw)) as im:im.verify()
     item['image']=raw; return item
    except Exception:return item
   with ThreadPoolExecutor(max_workers=3) as pool:return list(pool.map(load,rows[:6]))
  self.creator_hover_pending[ident]=(self.creator_hover_fast_pool if urgent else self.creator_hover_pool).submit(work)
  def finish():
   future=self.creator_hover_pending.get(ident)
   if future is None:return
   if not future.done():self.root.after(60,finish); return
   self.creator_hover_pending.pop(ident,None)
   try:self.creator_hover_ready[ident]=(time.monotonic(),future.result(),None)
   except Exception as exc:self.creator_hover_ready[ident]=(time.monotonic(),None,str(exc))
  self.root.after(60,finish)
 def creator_hover_open(self,c,canvas):
  self.creator_hover_job=None
  if self.view!='Creators' or not canvas.winfo_exists():return
  self.creator_hover_close(); self.creator_hover_id=c['id']
  w=tk.Toplevel(self.root); self.creator_hover_popup=w; w.withdraw(); w.overrideredirect(True); w.configure(bg=EDGE); w.attributes('-topmost',True)
  panel=TextureFrame(w,bg=PANEL,padx=10,pady=8); panel.pack(fill='both',expand=True,padx=1,pady=1)
  self.creator_avatar(panel,c,92,PANEL).pack()
  self.label(panel,c['name'],19,bg=PANEL,wraplength=280,justify='center').pack(pady=4)
  self.label(panel,subscriber_text(c.get('subscriber_count')),10,bg=PANEL,fg=MUTED).pack()
  tags='   '.join(x['icon']+' '+x['name'] for x in self.creator_categories() if x['id'] in c.get('category_ids',[]))
  if tags:self.label(panel,tags,10,bg=PANEL,fg=MUTED,wraplength=280).pack(pady=3)
  count,score=self.creator_stats(c)
  self.label(panel,self.creator_count_text(count),10,bg=PANEL,fg=MUTED).pack(pady=3)
  self.creator_rating_widget(panel,score,16,PANEL).pack()
  library_mode=self.d['settings'].get('creator_hover_source','youtube')=='library'
  saved=[v for v in self.d['videos'] if self.creator_for(v)==c and not v.get('meh') and not 0<rating(v)<=2.5] if library_mode else []
  video=None
  if not library_mode or saved:
   video=MetalCanvas(panel,bg=PANEL,width=288,height=224,highlightthickness=0); video.pack(pady=(8,0))
   video.glass_panel(0,0,288,224,'preview')
   status=video.create_text(144,105,text='Loading a video…',fill=MUTED,width=260,justify='center')
  w.update_idletasks(); px,py=canvas.winfo_pointerxy(); ww,hh=w.winfo_reqwidth(),w.winfo_reqheight()
  x=px+18 if px+18+ww<self.root.winfo_screenwidth() else px-ww-18
  y=max(0,min(py-40,self.root.winfo_screenheight()-hh-45))
  w.geometry(f'+{max(0,x)}+{y}'); w.deiconify()
  def render(item,saved_video=None):
   video.delete(status)
   try:
    source=CACHE/(saved_video['youtube_id']+'.jpg') if saved_video else io.BytesIO(item['image'])
    with Image.open(source) as im: photo=ImageOps.fit(im.convert('RGB'),(272,153))
    video.photo=ImageTk.PhotoImage(photo); video.create_image(8,8,image=video.photo,anchor='nw',tags='play')
   except Exception:pass
   duration=duration_label(item.get('duration',''))
   if duration:
    label=video.create_text(276,157,text=duration,anchor='se',fill='white',font=('Segoe UI',9,'bold'),tags='play')
    bounds=video.bbox(label)
    if bounds:
     rect=video.create_rectangle(bounds[0]-3,bounds[1]-1,bounds[2]+3,bounds[3]+1,fill='#101010',outline='',tags='play'); video.tag_lower(rect,label)
   font=tkfont.Font(root=self.root,family='Segoe UI',size=10,weight='bold')
   remaining=' '.join(item.get('title','').split()); lines=[]
   for index in range(2):
    if not remaining:break
    if font.measure(remaining)<=268:lines.append(remaining); remaining=''; break
    n=1
    while n<len(remaining) and font.measure(remaining[:n+1]+('...' if index==1 else ''))<=268:n+=1
    if index==0:
     split=remaining.rfind(' ',0,n+1)
     if split>0:n=split
    lines.append(remaining[:n].rstrip()+('...' if index==1 else '')); remaining=remaining[n:].lstrip()
   video.create_text(10,169,text='\n'.join(lines),anchor='nw',fill=FG,font=font,tags='play')
   views=discovery_stats(item).split(' · ')[0] if item.get('view_count') is not None else 'Views unavailable'
   if not library_mode:
    views=discovery_stats(item) or 'Video statistics unavailable'
   video.create_text(10,213,text=views,anchor='w',fill=MUTED,font=('Segoe UI',9),tags='play')
   def visit(e):
    self.creator_hover_close()
    if saved_video:self.video(saved_video)
    else:self.discovery_preview(item,upgrade=True)
   video.bind('<Button-1>',visit); video.configure(cursor='hand2')
  if library_mode:
   if saved:
    if not hasattr(self,'creator_hover_library_last'):self.creator_hover_library_last={}
    choices=[v for v in saved if v['id']!=self.creator_hover_library_last.get(c['id'])] or saved
    item=random.choice(choices); self.creator_hover_library_last[c['id']]=item['id']; render(item,item)
  else:
   self.creator_hover_prepare(c,True)
   def poll():
    if self.creator_hover_popup is not w:return
    ready=self.creator_hover_ready.get(c['id'])
    if c['id'] in self.creator_hover_pending or not ready:self.root.after(40,poll); return
    _,items,error=ready
    blocked={v.get('youtube_id') for v in self.d['videos'] if v.get('meh')}
    items=[v for v in (items or []) if v['id'] not in blocked]
    if error or not items:
     video.delete(status); video.create_text(144,105,text=error or 'No public videos available.',fill=MUTED,width=260,justify='center'); return
    choices=[v for v in items if v['id']!=self.creator_hover_last.get(c['id'])] or items
    item=random.choice(choices); self.creator_hover_last[c['id']]=item['id']; render(item)
   poll()
  def monitor():
   if self.creator_hover_popup is not w:return
   px,py=self.root.winfo_pointerxy()
   inside=w.winfo_rootx()<=px<w.winfo_rootx()+w.winfo_width() and w.winfo_rooty()<=py<w.winfo_rooty()+w.winfo_height()
   tags=canvas.gettags(canvas.find_withtag('current')[0]) if canvas.winfo_exists() and canvas.find_withtag('current') else ()
   if inside or getattr(self,'creator_hover_tag',None) in tags:self.root.after(100,monitor)
   else:self.creator_hover_close()
  self.root.after(350,monitor)
 def creators_spotlight_grid(self):
  canvas=MetalCanvas(self.main,bg=BG,highlightthickness=0,yscrollincrement=1)
  canvas.smooth_wheel=True; canvas.wheel_target=None; canvas.wheel_job=None
  sb=DarkScrollbar(self.main,orient='vertical',command=lambda *args:self.direct_scroll(canvas,*args)); sb.pack(side='right',fill='y'); canvas.pack(fill='both',expand=True); canvas.configure(yscrollcommand=sb.set); self.active_canvas=canvas
  creators=self.sorted_saved_creators()
  stats=[self.creator_stats(c) for c in creators]; canvas.creator_photos=[]; canvas.grid_width=0
  def warm(index=0):
   if not canvas.winfo_exists() or self.view!='Creators' or index>=len(creators):return
   self.creator_hover_prepare(creators[index]); self.root.after(180,warm,index+1)
  self.root.after(100,warm)
  def layout(e):
   if e.width<2:return
   if canvas.grid_width==e.width:return
   canvas.grid_width=e.width; canvas.delete('spotcard'); canvas.creator_photos=[]
   cols=min(10,max(1,(e.width-8)//120)); gap=6; cw=(e.width-8-gap*(cols-1))//cols; ch=174
   for i,(c,(count,score)) in enumerate(zip(creators,stats)):
    row,col=divmod(i,cols); n=min(cols,len(creators)-row*cols); x=(e.width-n*cw-(n-1)*gap)//2+col*(cw+gap); y=4+row*(ch+gap); cx=x+cw/2
    tag=f'spotcreator{i}'; tags=('spotcard',tag)
    if canvas.metal_enabled:canvas.glass_panel(x,y,cw,ch,tags)
    rect=canvas.create_rectangle(x,y,x+cw,y+ch,fill='' if canvas.metal_enabled else PANEL,outline=EDGE,tags=tags)
    avatar=self.creator_photo(c,72,PANEL); canvas.creator_photos.append(avatar); canvas.create_image(cx,y+44,image=avatar,tags=tags)
    name=canvas.create_text(cx,y+99,text=c['name'],width=cw-12,justify='center',fill=FG,font=('Segoe UI',10,'bold'),tags=tags)
    canvas.create_text(cx,y+132,text=f"{count} {'video' if count==1 else 'videos'} in library",fill=MUTED,font=('Segoe UI',9),tags=tags)
    if score:
     stars=self.cached_photo(self.star_cache,(score,12,PANEL,1),lambda:star_image(score,12,PANEL),512); canvas.creator_photos.append(stars)
     canvas.create_image(cx-14,y+153,image=stars,tags=tags); canvas.create_text(cx+stars.width()/2-8,y+153,text='S+' if score==5.5 else f'{score:g}',anchor='w',fill=RED if score>5 else GOLD,font=('Segoe UI',9),tags=tags)
    else:canvas.create_text(cx,y+153,text='Unrated',fill=MUTED,font=('Segoe UI',10),tags=tags)
    canvas.tag_bind(tag,'<Button-1>',lambda e,c=c:self.show('Creator: '+c['id']))
    def enter(e,c=c,n=name,r=rect,t=tag):
     canvas.itemconfigure(n,fill=BLUE); canvas.itemconfigure(r,outline=BLUE); canvas.configure(cursor='hand2')
     if getattr(self,'creator_hover_id',None)==c['id']:return
     self.creator_hover_close(); self.creator_hover_tag=t
     self.creator_hover_job=self.root.after(180,lambda:self.creator_hover_open(c,canvas) if t in canvas.gettags('current') else None)
    canvas.tag_bind(tag,'<Enter>',enter)
    canvas.tag_bind(tag,'<Leave>',lambda e,n=name,r=rect:(canvas.itemconfigure(n,fill=FG),canvas.itemconfigure(r,outline=EDGE),canvas.configure(cursor='')))
   if not creators:canvas.create_text(e.width/2,40,text='Add a YouTube creator to begin your collection.',fill=MUTED,font=('Segoe UI',12),tags='spotcard')
   canvas.configure(scrollregion=(0,0,e.width,max(e.height,((len(creators)+cols-1)//cols)*(ch+gap)+4)))
  canvas.bind('<Configure>',layout)
 def add_creator(self):
  url=simpledialog.askstring('Add new creator','Paste the YouTube creator page URL:',parent=self.root)
  if not url:return
  try: url=channel_url(url)
  except ValueError as e: messagebox.showerror('Creator',str(e)); return
  if getattr(self,'creator_importing',False): return
  self.creator_importing=True; self.import_toast('Retrieving creator…')
  def work():
   try: c=fetch_creator(url); error=None
   except Exception as e: c=None; error=str(e)
   def done():
    self.creator_importing=False
    nonlocal c
    if c is None:
     name=simpledialog.askstring('Creator metadata unavailable', 'Enter the creator name manually (or Cancel):',parent=self.root)
     if not name or not name.strip():return
     c={'id':uid(),'name':name.strip(),'url':url,'aliases':[url],'channel_id':'','avatar':''}
    creators=self.d.setdefault('creators',[])
    if any((c['channel_id'] and x.get('channel_id')==c['channel_id']) or set(a.lower() for a in c['aliases'])&set(a.lower() for a in x.get('aliases',[])) for x in creators): messagebox.showerror('Creator','This creator is already in your library.'); return
    creators.append(c); self.save(); self.show('Creators'); self.import_toast('Creator added successfully')
   try:self.root.after(0,done)
   except RuntimeError:pass
  threading.Thread(target=work,daemon=True).start()
 def subscriber_label(self,parent,c,bg=BG):
  label=self.label(parent,subscriber_text(c.get('subscriber_count')) if 'subscriber_count' in c else 'Subscribers: loading…',11,bg=bg,fg=MUTED)
  key=read_api_key()
  if not key:
   label.configure(text=subscriber_text(c.get('subscriber_count')) if 'subscriber_count' in c else 'Subscribers unavailable (API key required)'); return label
  def work():
   try: n=fetch_subscribers(key,c); ok=True
   except Exception: n=None; ok=False
   def done():
    if ok and c in self.d.get('creators',[]):
     c['subscriber_count']=n; self.save()
    if label.winfo_exists():label.configure(text=subscriber_text(n) if ok else (subscriber_text(c.get('subscriber_count'))+' (last known)' if c.get('subscriber_count') is not None else 'Subscriber count unavailable'))
   try:self.root.after(0,done)
   except (RuntimeError,tk.TclError):pass
  threading.Thread(target=work,daemon=True).start()
  return label
 def friends_page(self):
  import accounts, base64
  from tkinter import simpledialog
  self.clear()
  bar=TextureFrame(self.main,bg=BG); bar.pack(fill='x')
  self.label(bar,'Friends',22).pack(side='left')
  if not self.account.online:
   self.label(self.main,'Go online to connect with friends.',12,fg=MUTED).pack(pady=20)
   return
  def call(fn):
   return self.account.run(self.root,fn)
  try:
   token=self.account.access()
   rows=call(lambda:accounts.connections(token))
   presence=call(lambda:accounts.friends_presence(token))
  except Exception as exc:
   self.label(self.main,str(exc),12,fg=MUTED).pack(pady=20); return
  def action(p,a):
   if a in ('block','remove') and not messagebox.askyesno('Friends',a.title()+' '+p['display_name']+'?',parent=self.root): return
   try:
    t=self.account.access()
    call(lambda:accounts.friend_action(t,p['id'],a))
    self.show('Friends')
   except Exception as exc: messagebox.showerror('Friends',str(exc),parent=self.root)
  def avatar(p):
   raw=''
   if p.get('avatar_url'):
    try: raw=base64.b64encode(call(lambda:accounts.avatar_download(token,p['id']))).decode('ascii')
    except Exception: pass
   return {'id':'social-'+p['id'],'avatar':raw}
  def visit(p):
   if not self.account.online: return
   self.clear()
   self.btn(self.main,'‹ Back to Friends',lambda:self.show('Friends')).pack(anchor='w')
   try: raw=call(lambda:accounts.banner_download(token,p['id']))
   except Exception:raw=b''
   self.profile_banner(self.main,p,avatar(p)['avatar'],raw,bool(presence.get(p['id'])) if p.get('relationship')=='friend' else None)
   controls=TextureFrame(self.main,bg=BG); controls.pack(pady=4)
   buttons(p,controls)
   self.video_shelves(self.scroll(),p['id'],False,lambda:visit(p))
  def buttons(p,parent):
   rel=p.get('relationship','')
   choices={'friend':[('Remove friend','remove'),('Block','block')],'incoming':[('Accept','accept'),('Decline','decline'),('Block','block')],'outgoing':[('Cancel request','cancel'),('Block','block')],'blocked':[('Unblock','unblock')]}.get(rel,[('Add Friend','send'),('Block','block')])
   for label,a in choices: self.btn(parent,label,lambda a=a:action(p,a)).pack(side='left',padx=3)
  def search():
   identity=simpledialog.askstring('Add Friend','Enter their SafeTube ID (username#12345)',parent=self.root)
   if not identity: return
   try:
    p=call(lambda:accounts.find_user(token,identity))
    if not p: messagebox.showinfo('Add Friend','No matching user found.',parent=self.root); return
    p.update(next((x for x in rows if x['id']==p['id']),{}))
    visit(p)
   except Exception as exc: messagebox.showerror('Add Friend',str(exc),parent=self.root)
  self.btn(bar,'Add Friend',search).pack(side='right')
  self.btn(bar,'Refresh',lambda:self.show('Friends')).pack(side='right',padx=5)
  filters=TextureFrame(self.main,bg=BG); filters.pack(fill='x',pady=10)
  area=TextureFrame(self.main,bg=BG); area.pack(fill='both',expand=True)
  def render(mode):
   self.social_filter=mode
   for child in area.winfo_children(): child.destroy()
   matches=[p for p in rows if (p['relationship']=='friend' and (mode=='All friends' or mode=='Online' and presence.get(p['id']))) or (mode=='Pending' and p['relationship'] in ('incoming','outgoing')) or (mode=='Blocked' and p['relationship']=='blocked')]
   if not matches: self.label(area,'No users in this section.',12,fg=MUTED).pack(pady=20)
   for p in matches:
    line=TextureFrame(area,bg=PANEL); line.pack(fill='x',pady=3)
    pic=self.creator_avatar(line,avatar(p),56,PANEL); pic.pack(side='left',padx=8,pady=6); pic.bind('<Button-1>',lambda e,p=p:visit(p))
    info=TextureFrame(line,bg=PANEL); info.pack(side='left',fill='x',expand=True)
    label=self.label(info,p['display_name'],14,bg=PANEL); label.pack(anchor='w'); label.bind('<Button-1>',lambda e,p=p:visit(p))
    status=('Online' if presence.get(p['id']) else 'Offline') if p['relationship']=='friend' else p['relationship'].title()
    self.label(info,p['safetube_id']+' · '+status,10,bg=PANEL,fg=MUTED).pack(anchor='w')
    controls=TextureFrame(line,bg=PANEL); controls.pack(side='right',padx=8); buttons(p,controls)
  pending=sum(p['relationship']=='incoming' for p in rows)
  for mode in ('All friends','Online','Pending','Blocked'):
   self.btn(filters,mode+(f' ({pending})' if mode=='Pending' and pending else ''),lambda m=mode:render(m)).pack(side='left',padx=3)
  render(getattr(self,'social_filter','All friends'))
 def render_video_shelf(self,parent,items,on_open,title='',on_shelf=None):
  canvas=tk.Canvas(parent,bg=BG,height=250,highlightthickness=0)
  canvas.pack(pady=(3,12))
  parent.bind('<Configure>',lambda e:canvas.configure(width=max(100,e.width//2)) if canvas.winfo_exists() else None,add='+')
  canvas.configure(width=max(100,parent.winfo_width()//2))
  items=sorted(items,key=lambda x:(x['position'],x['id']))
  photos={}
  state={'active':-1,'popup':None,'step':9,'offset':0,'fade':None,'shade':0}
  def fade(n=0):
   state['shade']=max(0,255-int(n*255/10)); draw()
   state['fade']=canvas.after(35,lambda:fade(n+1)) if n<10 else None
  def reveal():
   if state['fade'] is not None:canvas.after_cancel(state['fade'])
   state['shade']=255
   state['fade']=canvas.after(1000,fade)
   draw()
  missing=[v['youtube_id'] for v in items if not (CACHE/(v['youtube_id']+'.jpg')).exists()]
  def fetch_missing():
   for x in missing:
    try: upgrade_thumbnail(x)
    except Exception: pass
  if missing: threading.Thread(target=fetch_missing,daemon=True).start()
  def hide():
   if state['popup'] is not None:
    state['popup'].destroy(); state['popup']=None
   state['active']=-1
   draw()
  def draw(event=None):
   canvas.delete('all')
   w=max(1,canvas.winfo_width())
   step=9
   state['step']=step
   state['offset']=min(state['offset'],max(0,len(items)*step-w+20))
   canvas.create_line(5,211,w-5,211,fill='#45494f',width=2)
   canvas.create_line(5,213,w-5,213,fill='#191b1f')
   if state['shade']:
    base=canvas.winfo_rgb(BG); f=state['shade']/255; color='#%02x%02x%02x'%tuple(round(c/257*(1-f)+220*f) for c in base)
    canvas.create_text(w//2,232,text=title,fill=color,font=('Segoe UI',12))
   for i,v in enumerate(items):
    x=10+i*step-state['offset']
    if x+step<8 or x>w-8 or i==state['active']: continue
    canvas.create_rectangle(x,10,x+5,210,fill='#323b43',outline='#737d86')
    canvas.create_line(x+1,12,x+1,208,fill='#b5c0c9')
    canvas.create_line(x+4,13,x+4,207,fill='#46515a')
    canvas.create_line(x+1,11,x+4,11,fill='#e0e6eb')
  def hover(event):
   reveal()
   i=(event.x-10+state['offset'])//state['step']
   if not (0<=i<len(items) and 10<=event.y<=210):
    if state['active']!=-1: hide()
    return
   if i==state['active']: return
   hide(); state['active']=i; draw()
   v=items[i]
   popup=tk.Toplevel(canvas); popup.overrideredirect(True); popup.attributes('-topmost',True)
   popup.configure(bg=BG)
   state['popup']=popup
   width=300
   local=next((x for x in self.d['videos'] if x['youtube_id']==v['youtube_id']),None)
   tile=skin_surface(width,200,TOP,PANEL,12).copy()
   if self.d['settings'].get('thumbnail_gloss',True):tile.alpha_composite(glass_overlay(width,200,12))
   if not photos.get(i):photos[i]=self.hero_thumbnail(popup,v,284,canvas_only=True)
   c=tk.Canvas(popup,width=width,height=200,bg=BG,highlightthickness=0); c.pack()
   c.image=ImageTk.PhotoImage(tile); c.create_image(0,0,image=c.image,anchor='nw')
   if photos[i]:c.create_image(8,6,image=photos[i],anchor='nw')
   d=duration_label(v.get('duration'))
   if d:c.create_text(284,160,text=d,anchor='se',fill='white',font=('Segoe UI',9))
   c.create_text(150,169,text=v['title'][:85],width=284,fill=FG,font=('Segoe UI',9,'bold'),anchor='n',justify='center')
   score=rating(local) if local else 0
   c.create_text(150,193,text=(v.get('creator','')[:28]+' · '+(f'★ {score:g}' if score else 'Unrated')),fill=MUTED,font=('Segoe UI',8))
   popup.update_idletasks()
   x=max(0,min(canvas.winfo_screenwidth()-width,canvas.winfo_rootx()+10+i*state['step']-state['offset']-width//2))
   y=max(0,canvas.winfo_rooty()-popup.winfo_reqheight()-5)
   popup.geometry(f'{width}x200+{x}+{max(0,canvas.winfo_rooty()-205)}')
  def scroll(event):
   hide()
   state['offset']=max(0,min(max(0,len(items)*state['step']-canvas.winfo_width()+20),state['offset']+(-1 if event.delta>0 else 1)*state['step']*3))
   draw(); return 'break'
  canvas.bind('<Configure>',draw)
  canvas.bind('<Motion>',hover)
  canvas.bind('<Leave>',lambda e:hide())
  canvas.bind('<MouseWheel>',scroll)
  canvas.bind('<Button-1>',lambda e:(hide(),on_shelf()) if on_shelf else (on_open(items[state['active']]) if state['active']>=0 else None))
  canvas.bind('<Destroy>',lambda e:state['popup'].destroy() if state['popup'] is not None and state['popup'].winfo_exists() else None)
 def video_shelves(self,parent,owner,editable,reload):
  import accounts
  from tkinter import simpledialog
  if not self.account.online: return
  bar=TextureFrame(parent,bg=BG); bar.pack(fill='x',pady=(6,3))

  def run(fn):
   token=self.account.access()
   return self.account.run(self.root,lambda:fn(token))
  def change(fn):
   try: run(fn); reload()
   except Exception as exc: messagebox.showerror('Video Shelves',str(exc),parent=self.root)
  def settings(shelf=None):
   title=simpledialog.askstring('Video Shelf','Shelf name',initialvalue=shelf['title'] if shelf else '',parent=self.root)
   if not title or not title.strip(): return
   visibility=simpledialog.askstring('Visibility','Enter friends, public or private',initialvalue=shelf['visibility'] if shelf else 'friends',parent=self.root)
   if visibility is None:return
   visibility=visibility.strip().lower()
   if visibility not in ('friends','public','private') or len(title.strip())>80:
    messagebox.showerror('Video Shelf','Use a valid visibility and a name up to 80 characters.'); return
   change(lambda t:accounts.edit_shelf(t,shelf['id'],title.strip(),visibility) if shelf else accounts.create_shelf(t,owner,title.strip(),visibility))
  if editable:self.btn(bar,'+',settings).pack(side='right')
  page_token=self.token
  try: shelves=run(lambda t:accounts.get_shelves(t,owner))
  except Exception as exc:
   if self.token==page_token and parent.winfo_exists():self.label(parent,str(exc),11,fg=MUTED).pack()
   return
  if self.token!=page_token or not parent.winfo_exists():return
  if not shelves:self.label(parent,'No visible shelves yet.',11,fg=MUTED).pack(pady=6)
  def manage(shelf):
   win=tk.Toplevel(self.root); win.title('Manage '+shelf['title']); win.geometry('680x520'); win.configure(bg=BG)
   win.grab_set()
   items=sorted(shelf.get('shelf_videos',[]),key=lambda v:(v['position'],v['id']))
   self.label(win,'On this shelf',14).pack(anchor='w',padx=12)
   current=tk.Listbox(win,height=7,bg=PANEL,fg=FG,exportselection=False); current.pack(fill='both',expand=True,padx=12)
   for v in items:current.insert('end',v['title'])
   def finish(fn):
    try:run(fn); win.destroy(); reload()
    except Exception as exc:messagebox.showerror('Video Shelf',str(exc),parent=win)
   def remove():
    sel=current.curselection()
    if sel:finish(lambda t:accounts.remove_shelf_video(t,items[sel[0]]['id']))
   def move(delta):
    sel=current.curselection()
    if not sel:return
    i=sel[0]; j=i+delta
    if not 0<=j<len(items):return
    items[i],items[j]=items[j],items[i]
    def update(t):
     for n,v in enumerate(items):accounts.move_shelf_video(t,v['id'],n)
    finish(update)
   controls=TextureFrame(win,bg=BG); controls.pack(fill='x',padx=12)
   for label,fn in [('Remove',remove),('Move up',lambda:move(-1)),('Move down',lambda:move(1))]:self.btn(controls,label,fn).pack(side='left',padx=3)
   self.label(win,'Add from your library',14).pack(anchor='w',padx=12)
   query=tk.StringVar(); entry=tk.Entry(win,textvariable=query); entry.pack(fill='x',padx=12)
   library=tk.Listbox(win,height=8,bg=PANEL,fg=FG,exportselection=False); library.pack(fill='both',expand=True,padx=12)
   available=[]
   def filter_v(*args):
    available[:]=[v for v in self.d['videos'] if v['youtube_id'] not in {x['youtube_id'] for x in items} and query.get().lower() in v.get('title','').lower()]
    library.delete(0,'end')
    for v in available:library.insert('end',v.get('title',v['youtube_id']))
   query.trace_add('write',filter_v); filter_v()
   def add():
    sel=library.curselection()
    if not sel:return
    v=available[sel[0]]
    data={'youtube_id':v['youtube_id'],'title':v.get('title') or v['youtube_id'],'creator':v.get('channel') or '','duration':str(v.get('duration') or '')}
    finish(lambda t:accounts.add_shelf_video(t,shelf['id'],data,max([x['position'] for x in items]+[-1])+1))
   self.btn(win,'Add selected video',add).pack(pady=8)
  def open_video(v):
   existing=next((x for x in self.d['videos'] if x['youtube_id']==v['youtube_id']),None)
   if existing:self.video(existing);return
   url='https://www.youtube.com/watch?v='+v['youtube_id']
   win=tk.Toplevel(self.root); win.title('Video Shelf'); win.configure(bg=BG)
   self.hero_thumbnail(win,v,360)
   self.label(win,v['title'],14,wraplength=360).pack(padx=12,pady=8)
   def save_video():
    if not any(x['youtube_id']==v['youtube_id'] for x in self.d['videos']):
     self.d['videos'].append({'id':uid(),'youtube_id':v['youtube_id'],'url':url,'title':v['title'],'channel':v.get('creator',''),'duration':v.get('duration',''),'description':'','created':now(),'entries':[]})
     self.save(); self.import_toast('Video saved to your library')
    win.destroy()
   self.btn(win,'Watch Now',lambda:self.watch({'url':url})).pack(pady=5)
   self.btn(win,'Save to my library',save_video).pack(pady=5)
   self.btn(win,'Close',win.destroy).pack(pady=5)
  def shelf_page(shelf):
   self.clear()
   row=TextureFrame(self.main,bg=BG); row.pack(fill='x')
   self.btn(row,'‹ Back to profile',reload).pack(side='left')
   self.label(row,shelf['title'],20).pack(side='left',padx=12)
   if editable:
    self.btn(row,'Edit shelf',lambda:settings(shelf)).pack(side='right')
    self.btn(row,'Manage videos',lambda:manage(shelf)).pack(side='right')
    def delete():
     if messagebox.askyesno('Delete shelf','Delete '+shelf['title']+'? Your library will be kept.',parent=self.root):change(lambda t:accounts.delete_shelf(t,shelf['id']))
    self.btn(row,'Delete shelf',delete).pack(side='right')
   body=self.scroll()
   self.render_video_shelf(body,shelf.get('shelf_videos',[]),open_video,shelf['title'])
   for v in sorted(shelf.get('shelf_videos',[]),key=lambda x:(x['position'],x['id'])):
    line=TextureFrame(body,bg=PANEL); line.pack(fill='x',pady=3,padx=20)
    self.btn(line,v['title'],lambda v=v:open_video(v)).pack(side='left')
  for shelf in shelves:
   self.render_video_shelf(parent,shelf.get('shelf_videos',[]),open_video,shelf['title'],lambda s=shelf:shelf_page(s))

 def profile_banner(self,parent,p,avatar,raw,online):
  header=tk.Canvas(parent,bg=BG,highlightthickness=0,height=410)
  header.pack(fill='x',padx=18,pady=(8,16))
  def paint(event=None):
   W=header.winfo_width()
   if W<20:return
   w=max(1,min(W-12,int(W*.82))); h=400; x=(W-w)//2
   try:
    with Image.open(io.BytesIO(raw)) as im: banner=ImageOps.fit(im.convert('RGB'),(w,h))
   except Exception:banner=Image.new('RGB',(w,h),PANEL)
   banner=thumbnail_gloss(banner,12,True)
   cw=min(w-12, max(230,min(360,int(w*.27)))); ch=h-24; cx=(w-cw)//2; cy=12
   panel=banner.crop((cx,cy,cx+cw,cy+ch)).convert('RGB')
   panel=Image.blend(panel,Image.new('RGB',panel.size,PANEL),.7)
   panel=thumbnail_gloss(panel,10,True); banner.alpha_composite(panel,(cx,cy))
   header.banner_photo=ImageTk.PhotoImage(banner)
   header.delete('all'); header.create_image(x,5,image=header.banner_photo,anchor='nw')
   center=W//2
   try:
    import base64
    with Image.open(io.BytesIO(base64.b64decode(avatar))) as im: face=ImageOps.fit(im.convert('RGB'),(136,136)).convert('RGBA')
   except Exception:
    face=Image.new('RGBA',(136,136),PANEL)
    ImageDraw.Draw(face).text((60,60),p.get('display_name','?')[:1],fill=FG)
   mask=Image.new('L',(136,136)); ImageDraw.Draw(mask).ellipse((0,0,135,135),fill=255); face.putalpha(mask)
   header.face_photo=ImageTk.PhotoImage(face); header.create_image(center,28,image=header.face_photo,anchor='n')
   header.create_text(center,188,text=p['display_name'],fill=FG,font=('Segoe UI',23),width=cw-16)
   header.create_text(center,226,text=p['safetube_id'],fill=MUTED,font=('Segoe UI',12),width=cw-16)
   if online is not None:header.create_text(center,252,text='● Online' if online else '● Offline',fill='#36c775' if online else MUTED,font=('Segoe UI',11))
   header.create_text(center,275,text=p.get('bio') or '',fill=FG,font=('Segoe UI',11),width=cw-20,anchor='n',justify='center')
  header.bind('<Configure>',paint)
  return header
 def profile_page(self):
  self.clear()
  toolbar=TextureFrame(self.main,bg=BG); toolbar.pack(fill='x')
  self.btn(toolbar,'‹  Back to Home',lambda:self.show('Home')).pack(side='left')
  self.btn(toolbar,'Edit profile',self.account.edit).pack(side='right')
  p=self.account.profile
  token=self.token
  avatar=self.account.avatar()
  if self.token!=token or self.view!='My Profile':return
  raw=self.account.banner()
  if self.token!=token or self.view!='My Profile':return
  self.profile_banner(self.main,p,avatar,raw,self.account.online)
  self.video_shelves(self.scroll(),p['id'],True,lambda:self.show('My Profile'))
 def creator_page(self,c,preview=None):
  toolbar=TextureFrame(self.main,bg=BG); toolbar.pack(fill='x')
  self.btn(toolbar,'‹  Back to Discover' if preview else '‹  Back to Creators',lambda:self.show('Discover' if preview else 'Creators')).pack(side='left')
  if preview:
   def add_preview():
    class Proxy:
     def configure(self,**kw):pass
    self.discovery_add(preview,'channel',Proxy()); self.discovery_channel_preview(preview)
   self.btn(toolbar,'+ Add creator',add_preview).pack(side='right')
  else:
   self.btn(toolbar,'Remove creator',lambda:self.remove_creator(c)).pack(side='right')
   self.btn(toolbar,'Edit creator',lambda:self.edit_creator(c)).pack(side='right',padx=5)
   self.btn(toolbar,'+ Add category',lambda:self.edit_creator_categories(c)).pack(side='right',padx=5)
  header=TextureFrame(self.main,bg=BG); header.pack(fill='x',pady=(20,20))
  avatar_label=self.creator_avatar(header,c,136,BG); avatar_label.pack(anchor='center',pady=(0,10))
  def refresh_avatar():
   if getattr(self,'avatar_pending',None) is None:self.avatar_pending=set()
   if c['id'] in self.avatar_pending:return
   self.avatar_pending.add(c['id'])
   def work():
    try: fresh=fetch_creator(c['url'],c.get('channel_id','')).get('avatar','')
    except Exception:fresh=''
    def done():
     self.avatar_pending.discard(c['id'])
     if fresh and c in self.d.get('creators',[]):
      c['avatar']=fresh; self.save()
      if avatar_label.winfo_exists():
       avatar_label.image=self.creator_photo(c,136,BG); avatar_label.configure(image=avatar_label.image)
    try:self.root.after(0,done)
    except (RuntimeError,tk.TclError):pass
   threading.Thread(target=work,daemon=True).start()
  avatar_label.bind('<Button-1>',lambda e:refresh_avatar()); avatar_label.configure(cursor='hand2')
  if not c.get('avatar'):refresh_avatar()
  self.label(header,c['name'],26,justify='center').pack(anchor='center')
  self.subscriber_label(header,c,BG).pack(anchor='center',pady=(4,0))
  if not preview:
   tags='   '.join(x['icon']+' '+x['name'] for x in self.creator_categories() if x['id'] in c.get('category_ids',[]))
   if tags:self.label(header,tags,11,fg=MUTED,wraplength=700,justify='center').pack(pady=4)
  vs=[v for v in self.d['videos'] if self.creator_for(v)==c and not v.get('meh') and not 0<rating(v)<=2.5]
  count=self.creator_stats(c)[0]; self.label(header,f"{count} {'video' if count==1 else 'videos'} in your library",11,fg=MUTED).pack(anchor='center',pady=(5,0))
  self.creator_rating_widget(header,self.creator_stats(c)[1],20,BG).pack(anchor='center',pady=(5,0))
  switches=TextureFrame(self.main,bg=BG); switches.pack(fill='x')
  if not hasattr(self,'creator_online'):self.creator_online={}
  online=self.creator_online.get(c['id'],False)
  def toggle(value):
   self.creator_online[c['id']]=value; (self.discovery_channel_preview(preview) if preview else self.show('Creator: '+c['id']))
  if not hasattr(self,'creator_order'):self.creator_order={}
  b=self.icon_btn(switches,'YouTube Search' if online else 'SafeTube Search',lambda:toggle(not online),tooltip='YouTube view' if online else 'SafeTube view'); b.pack(side='left',padx=3)
  if preview:b.pack_forget()
  if online:
   def set_order(value):
    self.creator_order[c['id']]=value; (self.discovery_channel_preview(preview) if preview else self.show('Creator: '+c['id']))
   for value in ('Latest','Popular','Oldest'):
    btn=self.btn(switches,value,lambda v=value:set_order(v)); btn.pack(side='left',padx=3)
    if value==self.creator_order.get(c['id'],'Latest'):
     btn.configure(bg=SELECT); btn.bind('<Leave>',lambda e,b=btn:b.configure(bg=SELECT))

  if not hasattr(self,'creator_queries'):self.creator_queries={}
  qkey=(c['id'],online); query=self.creator_queries.get(qkey,'')
  controls=TextureFrame(switches,bg=BG); controls.pack(side='right')
  mini=MetalCanvas(switches,bg=BG,width=252,height=34,highlightthickness=0,bd=0); mini.metal_strength=.25; mini.pack(side='right',padx=8)
  q=tk.StringVar(value=query); hint='Search videos'; placeholder=[not bool(query)]; focused=[False]; hover=['']
  if placeholder[0]:q.set(hint)
  entry=tk.Entry(mini,textvariable=q,bg=RECESS,fg=MUTED if placeholder[0] else FG,insertbackground=FG,relief='flat',bd=0,highlightthickness=0,font=('Segoe UI',10))
  entry.place(x=13,y=6,width=169,height=22)
  def submit(event=None):
   self.creator_queries[qkey]='' if placeholder[0] else q.get().strip(); (self.discovery_channel_preview(preview) if preview else self.show('Creator: '+c['id'])); return 'break'
  def reset(event=None):
   placeholder[0]=False; q.set(''); return submit()
  def paint(event=None):
   mini.delete('pill'); scale=3; w,h=252,32; edge=BLUE if focused[0] else EDGE
   im=Image.new('RGBA',(w*scale,h*scale)); d=ImageDraw.Draw(im)
   d.rounded_rectangle((0,0,w*scale-1,h*scale-1),radius=16*scale,fill=edge)
   d.rounded_rectangle((scale,scale,w*scale-scale-1,h*scale-scale-1),radius=15*scale,fill=RECESS)
   mask=Image.new('L',im.size); md=ImageDraw.Draw(mask); md.rounded_rectangle((scale,scale,w*scale-scale-1,h*scale-scale-1),radius=15*scale,fill=255); md.rectangle((0,0,213*scale,h*scale),fill=0)
   im.paste(HOVER if hover[0]=='search' else SEARCH_BUTTON,(0,0),mask); d=ImageDraw.Draw(im)
   d.line((213*scale,scale,213*scale,(h-1)*scale),fill=edge,width=scale)
   cx,cy=231*scale,14*scale; d.ellipse((cx-6*scale,cy-6*scale,cx+6*scale,cy+6*scale),outline=FG,width=2*scale); d.line((cx+4*scale,cy+4*scale,cx+9*scale,cy+9*scale),fill=FG,width=2*scale)
   color=FG if hover[0]=='clear' else MUTED
   d.line((192*scale,11*scale,202*scale,21*scale),fill=color,width=scale*2); d.line((202*scale,11*scale,192*scale,21*scale),fill=color,width=scale*2)
   mini.pill=ImageTk.PhotoImage(im.resize((w,h),Image.Resampling.LANCZOS),master=mini); mini.create_image(0,1,image=mini.pill,anchor='nw',tags='pill'); mini.tag_lower('pill');
   if mini.find_withtag('metal_bg'):mini.tag_lower('metal_bg')
   entry.lift()
  def focus_in(event):
   focused[0]=True
   if placeholder[0]:placeholder[0]=False; q.set(''); entry.configure(fg=FG)
   paint()
  def focus_out(event):
   focused[0]=False
   if not q.get():placeholder[0]=True; q.set(hint); entry.configure(fg=MUTED)
   paint()
  def motion(event):
   zone='search' if event.x>=213 else 'clear' if event.x>=183 else ''
   if zone!=hover[0]:hover[0]=zone; mini.configure(cursor='hand2' if zone else ''); paint()
  def leave(event):
   hover[0]=''; mini.configure(cursor=''); paint()
  def activate_entry(event=None):
   entry.focus_set()
   if entry.focus_get()!=entry:entry.focus_force()
  def click(event):
   if event.x>=213:return submit()
   if event.x>=183:return reset()
   activate_entry(); return 'break'
  mini.bind('<Configure>',paint); mini.bind('<Motion>',motion); mini.bind('<Leave>',leave); mini.bind('<Button-1>',click)
  entry.bind('<Button-1>',activate_entry,add='+'); entry.bind('<FocusIn>',focus_in); entry.bind('<FocusOut>',focus_out); entry.bind('<Return>',submit); entry.bind('<Escape>',reset); paint()
  if online:self.discovery_search(query or c['name'],restore=True,creator=c,toolbar=controls)
  else:
   if query:vs=[v for v in vs if all(word in (v.get('title','')+' '+v.get('description','')).casefold() for word in query.casefold().split())]
   options=('Upload date: newest first','Upload date: oldest first','Date added: newest first','Date added: oldest first','Title: A–Z')
   settings=self.d['settings']; orders=settings.setdefault('creator_local_orders',{})
   order=orders.get(c['id'],options[0])
   if order not in options:order=options[0]
   def change_local_order(value):
    orders[c['id']]=value; self.save(); self.show('Creator: '+c['id'])
   control=tk.Menubutton(switches,text=order+' ▾',bg=PANEL,fg=FG,activebackground=SELECT,activeforeground=FG,relief='flat',padx=10,pady=7)
   menu=tk.Menu(control,tearoff=False,bg=PANEL,fg=FG,activebackground=SELECT,activeforeground=FG)
   for value in options:menu.add_command(label=value,command=lambda value=value:change_local_order(value))
   control.configure(menu=menu); control.pack(side='right',padx=4)
   vs.sort(key=lambda v:v['title'].casefold())
   if order!=options[4]:
    field='upload_date' if order.startswith('Upload') else 'created'
    known=[v for v in vs if creator_date_key(v,field) is not None]
    unknown=[v for v in vs if creator_date_key(v,field) is None]
    vs=sorted(known,key=lambda v:creator_date_key(v,field),reverse='newest' in order)+unknown
   self.virtual_grid(vs,settings,toolbar=controls)
   self.backfill_upload_dates(vs,c['id'])
 def edit_creator(self,c):
  name=simpledialog.askstring('Edit creator','Creator name:',initialvalue=c['name'],parent=self.root)
  if name and name.strip():
   for v in self.d['videos']:
    if self.creator_for(v)==c:v['creator_id']=c['id']
   c['name']=name.strip(); self.save(); self.show('Creator: '+c['id'])
 def remove_creator(self,c):
  if messagebox.askyesno('Remove creator','Remove this creator? Your videos and journals will remain.'):
   self.d['creators'].remove(c)
   for v in self.d['videos']:
    if v.get('creator_id')==c['id']:v.pop('creator_id',None)
   self.save(); self.show('Creators')
 def next_quote(self):
  quotes=self.d['quotes']
  if not quotes: return None
  if not self.quote_order:
   self.quote_order=list(quotes); random.shuffle(self.quote_order)
   if len(self.quote_order)>1 and self.quote_order[-1]==self.quote_current:
    self.quote_order[0],self.quote_order[-1]=self.quote_order[-1],self.quote_order[0]
  return self.quote_order.pop()
 def paint_quote(self):
  label=self.quote_label
  if label is not None and label.winfo_exists():
   color=tuple(round(a+(b-a)*self.quote_opacity) for a,b in zip(ImageColor.getrgb(BG),ImageColor.getrgb('#d8c49a' if self.skin=='Obsidian' else MUTED)))
   label.configure(text='Your library. Your attention. Your choice.' if self.quote_motto else (quote_display(self.quote_current) if self.quote_current is not None else ''),fg='#%02x%02x%02x'%color)
 def quote_tick(self):
  t=time.monotonic(); st=self.d['settings']; elapsed=t-self.quote_since
  duration=10 if self.quote_motto else max(1,st.get('quote_seconds',300)); fade=max(.1,st.get('quote_fade',2))
  if self.quote_waiting_for_welcome:
   self.quote_since=t
  elif not self.d['quotes']:
   self.quote_motto=True; self.quote_current=None; self.quote_order=[]; self.quote_phase='hold'; self.quote_since=t; self.quote_opacity=1
  elif self.quote_current is None and not self.quote_motto:
   self.quote_motto=False; self.quote_current=self.next_quote(); self.quote_phase='hold'; self.quote_since=t; self.quote_opacity=1
  elif self.quote_phase=='hold' and elapsed>=duration:
   self.quote_phase='out'; self.quote_since=t
  elif self.quote_phase=='out':
   self.quote_opacity=max(0,1-elapsed/fade)
   if elapsed>=fade:
    if self.quote_motto:
     self.quote_current=self.next_quote(); self.quote_motto=False
    else:
     self.quote_motto=True
    self.quote_phase='in'; self.quote_since=t
  elif self.quote_phase=='in':
   self.quote_opacity=min(1,elapsed/fade)
   if elapsed>=fade: self.quote_phase='hold'; self.quote_since=t
  self.paint_quote()
  self.root.after(50 if self.quote_phase!='hold' else 250,self.quote_tick)
 def cached_photo(self,cache,key,make,limit):
  if key in cache: cache.move_to_end(key); return cache[key]
  photo=ImageTk.PhotoImage(make()); cache[key]=photo
  if len(cache)>limit: cache.popitem(last=False)
  return photo
 def wheel(self,event):
  w=self.root.winfo_containing(event.x_root,event.y_root)
  while w is not None and w is not self.nav_canvas:w=getattr(w,'master',None)
  if w is self.nav_canvas:
   delta=getattr(event,'delta',0); num=getattr(event,'num',0)
   self.nav_canvas.yview_scroll(-3 if num==4 or delta>0 else 3,'units'); return 'break'
  c=self.active_canvas
  if c is None or not c.winfo_exists(): return
  w=self.root.winfo_containing(event.x_root,event.y_root)
  while w is not None and w!=c: w=getattr(w,'master',None)
  if w!=c: return
  delta=getattr(event,'delta',0); num=getattr(event,'num',0)
  units=-1 if num==4 else 1 if num==5 else -int(delta/120) if abs(delta)>=120 else (-1 if delta>0 else 1 if delta<0 else 0)
  if hasattr(c,'gallery_move'):
   if units: c.gallery_wheel(units)
   return 'break'
  if getattr(c,'smooth_wheel',False):
   movement=(-1 if num==4 else 1 if num==5 else -delta/120)*60
   if movement: self.smooth_scroll(c,movement)
  elif units: c.yview_scroll(units*3,'units')
  return 'break'
 def direct_scroll(self,c,*args):
  if getattr(c,'wheel_job',None) is not None:
   c.after_cancel(c.wheel_job); c.wheel_job=None; c.wheel_target=None
  c.yview(*args)
 def smooth_scroll(self,c,movement):
  region=c.bbox('all')
  if not region: return
  height=max(1,region[3]-region[1]); limit=max(0,height-c.winfo_height())
  current=c.yview()[0]*height
  target=c.wheel_target if c.wheel_target is not None else current
  if (target-current)*movement<0: target=current
  c.wheel_target=max(0,min(limit,current+max(-180,min(180,target-current+movement))))
  if c.wheel_job is None: self.smooth_scroll_tick(c)
 def smooth_scroll_tick(self,c):
  c.wheel_job=None
  if self.active_canvas is not c or not c.winfo_exists(): return
  region=c.bbox('all')
  if not region or c.wheel_target is None: return
  height=max(1,region[3]-region[1]); current=c.yview()[0]*height
  target=max(0,min(max(0,height-c.winfo_height()),c.wheel_target)); remaining=target-current
  if abs(remaining)<=2:
   c.yview_moveto(target/height); c.wheel_target=None; return
  c.yview_moveto((current+remaining*.28)/height)
  c.wheel_job=c.after(16,lambda:self.smooth_scroll_tick(c))
 def gallery_key(self,event,direction):
  c=self.active_canvas
  if c is not None and hasattr(c,'gallery_move') and not isinstance(event.widget,(tk.Entry,ttk.Entry,tk.Text,tk.Scale,ttk.Scale)) and event.widget.winfo_toplevel()==self.root:
   c.gallery_move(direction); return 'break'
 def gallery(self,vs):
  c=MetalCanvas(self.main,bg=BG,highlightthickness=0); c.pack(fill='both',expand=True); self.active_canvas=c
  if not hasattr(self,'gallery_positions'): self.gallery_positions={}
  key=self.view; saved=self.gallery_positions.get(key); index=next((i for i,v in enumerate(vs) if v['id']==saved),0)
  photos=[]; cache=OrderedDict(); pending=[None]; wheel_pending=[None]; wheel_steps=[0]; warm_job=[None]
  fonts={side:tkfont.Font(root=c,family="Segoe UI",size=11 if side else 16,weight="bold") for side in (False,True)}
  cf=tkfont.Font(root=c,family="Segoe UI",size=11)
  def card_image(v,w,h,side):
   path=CACHE/(v['youtube_id']+'.jpg')
   try: stamp=path.stat().st_mtime_ns
   except OSError: stamp=None
   k=(v['youtube_id'],stamp,w,h,side,TOP,PANEL,EDGE,self.d['settings'].get('thumbnail_gloss',True),duration_label(v.get('duration')),v.get('rental_until'))
   if k in cache: cache.move_to_end(k); return cache[k]
   tile=skin_surface(w,h,TOP,PANEL,12).copy();
   if self.skin=='Obsidian':tile.putalpha(tile.getchannel('A').point(lambda a:a//2))
   if self.d['settings'].get('thumbnail_gloss',True):
    # Reflect across the whole glass sheet, behind the thumbnail and text.
    mask=Image.new('L',(w,h)); ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=12,fill=255)
    reflection=glass_overlay(w,h,12).copy()
    from PIL import ImageChops
    reflection.putalpha(ImageChops.multiply(reflection.getchannel('A'),mask))
    tile.alpha_composite(reflection)
   d=ImageDraw.Draw(tile)
   if not self.d['settings'].get('thumbnail_gloss',True):d.rounded_rectangle((0,0,w-1,h-1),radius=12,outline=EDGE,width=2)
   iw=w-16; ih=round(iw*9/16)
   try:
    with Image.open(CACHE/(v['youtube_id']+'.jpg')) as src:
     im=ImageOps.contain(src.convert('RGB'),(iw,ih),Image.Resampling.LANCZOS)
    thumb=Image.new('RGB',(iw,ih),'#19191f'); thumb.paste(im,((iw-im.width)//2,(ih-im.height)//2)); thumb=thumbnail_gloss(thumb,7,self.d['settings'].get('thumbnail_gloss',True)); tile.paste(thumb,(8,8),thumb)
   except Exception: d.rectangle((8,8,8+iw,8+ih),fill=RECESS)
   label=duration_label(v.get('duration'))
   if label:
    from PIL import ImageFont
    font=ImageFont.truetype('segoeui.ttf',max(10,w//45)) if os.name=='nt' else ImageFont.load_default(); box=d.textbbox((0,0),label,font=font); tw=box[2]-box[0]; th=box[3]-box[1]; xx=iw+4-tw; yy=ih+4-th; d.rounded_rectangle((xx-4,yy-3,iw+7,ih+7),radius=3,fill='#151515'); d.text((xx,yy-box[1]),label,font=font,fill='white')
   if isinstance(v.get('rental_until'),(int,float)) and v['rental_until']>time.time():
    from PIL import ImageFont
    font=ImageFont.truetype('segoeui.ttf',max(10,w//45)) if os.name=='nt' else ImageFont.load_default()
    box=d.textbbox((0,0),'R',font=font); tw=box[2]-box[0]; th=box[3]-box[1]; yy=ih+4-th
    d.rounded_rectangle((9,yy-3,17+tw,ih+7),radius=3,fill='#151515'); d.text((13,yy-box[1]),'R',font=font,fill='white')
   if side:
    shift=int(h*.09); tile=tile.transform((w,h+shift),Image.Transform.AFFINE,(1,0,0,-side*shift/max(1,w),1,-shift if side<0 else 0),Image.Resampling.BICUBIC)
   photo=ImageTk.PhotoImage(tile); cache[k]=photo
   if len(cache)>36:cache.popitem(last=False)
   return photo
  def render(event=None):
   if pending[0] is not None: c.after_cancel(pending[0]); pending[0]=None
   c.delete('all'); photos.clear(); W=c.winfo_width(); H=c.winfo_height()
   if W<20 or H<20:return
   if not vs: c.create_text(W/2,H/2,text='No videos in this collection',fill=MUTED,font=('Segoe UI',16)); return
   reserve=max(165,fonts[False].metrics('linespace')*2+cf.metrics('linespace')+90)
   w=max(80,min(int(W*.57),int(max(45,H-reserve-55)*16/9),1000)); h=int(w*9/16)+reserve; y=max(4,(H-h-45)//2)
   def draw(i,side):
    if not 0<=i<len(vs):return
    v=vs[i]; cw=w if not side else int(w*.57); ch=h if not side else int(h*.72); x=(W-cw)//2 if not side else int(W/2+side*w*.57-cw/2); yy=y+(h-ch)//2
    tag='gallery'+str(i); photo=card_image(v,cw,ch,side)
    photos.append(photo); c.create_image(x,yy,image=photo,anchor='nw',tags=tag)
    ty=yy+round((cw-16)*9/16)+20+(12 if side else 0)
    title=v['title']; title=title if len(title)<(65 if side else 120) else title[:(62 if side else 117)]+'…'
    font=fonts[bool(side)]
    # Fit at most two lines, including unusually long unbroken words.
    def title_lines(text):
     lines=[]; line=''
     for char in text:
      if font.measure(line+char)>cw-26 and line:
       lines.append(line.rstrip()); line=char.lstrip()
      else: line+=char
     if line: lines.append(line.rstrip())
     if len(lines)>2:
      last=lines[1]
      while last and font.measure(last+'…')>cw-26:last=last[:-1]
      lines=lines[:1]+[last.rstrip()+'…']
     return '\n'.join(lines)
    title_item=c.create_text(x+cw/2,ty,text=title_lines(title),anchor='n',justify='center',fill=FG,font=font,tags=tag)
    if not side:
     creator=self.creator_for(v); r=rating(v)
     bottom=c.bbox(title_item)[3]; cy=bottom+19
     if creator:
      name=creator['name']
      while name and cf.measure(name)>cw-62:name=name[:-1]
      if name!=creator['name']:name=name.rstrip()+'…'
      total=24+7+cf.measure(name); left=x+(cw-total)/2
      avatar=self.creator_photo(creator,24,PANEL); photos.append(avatar)
      ct=tag+'creator'; c.create_image(left+12,cy,image=avatar,tags=ct)
      ni=c.create_text(left+31,cy,text=name,anchor='w',fill=MUTED,font=cf,tags=ct)
      c.tag_bind(ct,'<Button-1>',lambda e,cr=creator:self.show('Creator: '+cr['id']))
      c.tag_bind(ct,'<Enter>',lambda e,n=ni:(c.itemconfigure(n,fill='#55b9ff'),c.configure(cursor='hand2')))
      c.tag_bind(ct,'<Leave>',lambda e,n=ni:(c.itemconfigure(n,fill=MUTED),c.configure(cursor='')))
     c.create_text(x+cw/2,cy+29 if creator else bottom+22,text=('★'*min(5,int(r))+'  '+f'{r:.2f}'.rstrip('0').rstrip('.')) if r else 'Unrated',fill=GOLD if r else MUTED,font=('Segoe UI',13),tags=tag)
    c.tag_bind(tag,'<Button-1>',lambda e,j=i,d=side,video=v:move(j-index) if d else self.video(video)); c.tag_bind(tag,'<Enter>',lambda e:c.configure(cursor='hand2')); c.tag_bind(tag,'<Leave>',lambda e:c.configure(cursor=''))
   draw(index-1,-1); draw(index+1,1); draw(index,0)
   if self.view=='Discover':self.home_exposure(vs[j] for j in (index-1,index,index+1) if 0<=j<len(vs))
   if warm_job[0] is not None:c.after_cancel(warm_job[0])
   # Warm one likely next central card at a time, yielding to input between jobs.
   candidates=[j for j in (index+1,index-1) if 0<=j<len(vs)]
   def warm():
    warm_job[0]=None
    if candidates and c.winfo_exists():
     card_image(vs[candidates.pop(0)],w,h,0)
     if candidates:warm_job[0]=c.after(100,warm)
   if candidates:warm_job[0]=c.after(100,warm)
   c.create_text(W/2,H-20,text=f'‹     {index+1} / {len(vs)}     ›',fill=MUTED,font=('Segoe UI',13))
   for direction in (-1,1):
    t='arrow'+str(direction); c.create_text(W/2+direction*100,H-20,text='❮' if direction<0 else '❯',fill=FG,font=('Segoe UI',16),tags=t); c.tag_bind(t,'<Button-1>',lambda e,d=direction:move(d))
  def move(direction):
   nonlocal index
   if not vs:return
   index=(index+direction)%len(vs); self.gallery_positions[key]=vs[index]['id']; render()
  def flush_wheel():
   wheel_pending[0]=None; steps=wheel_steps[0]; wheel_steps[0]=0
   if steps:move(steps)
  def queue_wheel(steps):
   wheel_steps[0]+=steps
   if wheel_pending[0] is None:wheel_pending[0]=c.after(12,flush_wheel)
  c.gallery_move=move; c.gallery_wheel=queue_wheel
  def schedule(event):
   if pending[0] is not None:c.after_cancel(pending[0])
   pending[0]=c.after(60,render)
  def cleanup(event):
   for job in (pending,wheel_pending,warm_job):
    if job[0] is not None:c.after_cancel(job[0]); job[0]=None
  c.bind('<Configure>',schedule); c.bind('<Destroy>',cleanup)
 def list_view(self,vs):
  c=MetalCanvas(self.main,bg=BG,highlightthickness=0,yscrollincrement=18); self.active_canvas=c
  sb=DarkScrollbar(self.main,orient='vertical',command=c.yview); sb.pack(side='right',fill='y'); c.pack(fill='both',expand=True)
  token=self.token; photos={}; pending=[None]; creator_dates=self.view.startswith('Creator: '); rh=116 if creator_dates else 82; last_region=[None]; last_scroll=[None]; last_render=[None]
  def render():
   pending[0]=None
   if token!=self.token or not c.winfo_exists():return
   w=c.winfo_width(); h=c.winfo_height()
   region=(0,0,w,max(h,len(vs)*rh))
   if region!=last_region[0]:
    last_region[0]=region; c.configure(scrollregion=region)
   state=(w,h,int(c.canvasy(0)//rh))
   if state==last_render[0]:return
   last_render[0]=state; c.delete('all'); photos.clear()
   if self.view=='Discover':self.home_exposure(vs[max(0,int(c.canvasy(0)//rh)):min(len(vs),math.ceil((c.canvasy(0)+h)/rh))])
   for i in range(max(0,int(c.canvasy(0)//rh)-1),min(len(vs),int((c.canvasy(0)+h)//rh)+2)):
    v=vs[i]; y=i*rh+3; tag='list'+str(i)
    if c.metal_enabled:c.glass_panel(2,y,w-6,rh-6,tag)
    c.create_rectangle(2,y,w-4,y+rh-6,fill='' if c.metal_enabled else PANEL,outline=EDGE,tags=tag)
    try:
     path=CACHE/(v['youtube_id']+'.jpg'); key=(str(path),path.stat().st_mtime_ns,112,'list'); photo=self.cached_photo(self.thumb_cache,key,lambda:thumbnail_gloss(ImageOps.pad(Image.open(path).convert('RGB'),(112,63),color='#19191f'),4,self.d['settings'].get('thumbnail_gloss',True)),384); photos[i]=photo; c.create_image(10,y+6,image=photo,anchor='nw',tags=tag)
    except Exception:pass
    duration_badge(c,v,122,y+69,tag)
    rental_badge(c,v,10,y+69,tag)
    c.create_text(138,y+10,text=v['title'],width=max(80,w-320),anchor='nw',fill=FG,font=('Segoe UI',11,'bold'),tags=tag)
    creator=self.creator_for(v)
    if creator:c.create_text(138,y+60,text=creator['name'],anchor='sw',fill=MUTED,font=('Segoe UI',10),tags=tag)
    if creator_dates:
     c.create_text(138,y+66,text='  ·  '.join(creator_video_dates(v)),anchor='nw',fill=MUTED,font=('Segoe UI',10),tags=tag)
    r=0 if v.get('meh') else rating(v); label='Meh' if v.get('meh') else 'S+' if r==5.5 else f'{r:.2f}'.rstrip('0').rstrip('.') if r else 'Unrated'
    c.create_text(w-18,y+38,text=label,anchor='e',fill=RED if r>5 else GOLD if r else MUTED,font=('Segoe UI',11),tags=tag)
    if r:
     star=self.cached_photo(self.star_cache,(r,16,PANEL,1),lambda:star_image(r,16,PANEL),512); photos[(i,'rating')]=star
     c.create_image(w-62,y+38,image=star,anchor='e',tags=tag)
    c.tag_bind(tag,'<Button-1>',lambda e,v=v:self.video(v)); c.tag_bind(tag,'<Enter>',lambda e:c.configure(cursor='hand2')); c.tag_bind(tag,'<Leave>',lambda e:c.configure(cursor=''))
   if not vs:c.create_text(w/2,40,text='No videos in this collection',fill=MUTED)
  def schedule(*args):
   if pending[0] is None and token==self.token:pending[0]=c.after(16,render)
  def scrolled(a,b):
   state=(float(a),float(b))
   if state!=last_scroll[0]:
    last_scroll[0]=state; sb.set(a,b); schedule()
  def cleanup(event):
   if pending[0] is not None:
    c.after_cancel(pending[0]); pending[0]=None
  c.configure(yscrollcommand=scrolled); c.bind('<Configure>',schedule); c.bind('<Destroy>',cleanup); schedule()
 def virtual_grid(self,vs,st,toolbar=None):
  allow_list=self.view.startswith('Creator: ') or self.view in ('Discover','Library','Blacklist','Mehlist','Favourites')
  view_key={'Discover':'home_view','Library':'all_videos_view','Blacklist':'blacklist_view','Mehlist':'mehlist_view','Favourites':'favourites_view'}.get(self.view,'library_view')
  if self.view.startswith('Creator: '):view_key='creator_library_view'
  mode=st.get(view_key,'Wall')
  if mode not in ('Wall','Gallery','List') or (mode=='List' and not allow_list):mode='Wall'
  if toolbar is None:
   toolbar=TextureFrame(self.main,bg=BG); toolbar.pack(fill='x',pady=(0,4))
  def switch(value):
   st[view_key]=value; self.save(); self.show(self.view)
  for value in (('List','Gallery','Wall') if allow_list else ('Gallery','Wall')):
   button=self.btn(toolbar,value,lambda v=value:switch(v)); button.configure(bg=SELECT if mode==value else PANEL); button.pack(side='right',padx=3)
  if mode=='Gallery': return self.gallery(vs)
  if mode=='List' and allow_list: return self.list_view(vs)
  from concurrent.futures import ThreadPoolExecutor
  c=MetalCanvas(self.main,bg=BG,highlightthickness=0,yscrollincrement=12); self.active_canvas=c
  sb=DarkScrollbar(self.main,orient='vertical',command=c.yview); sb.pack(side='right',fill='y'); c.pack(fill='both',expand=True)
  home=self.view=='Discover' and bool(self.home_footer_widgets); cols=max(2,min(8,int(st.get('home_columns',4)))) if home else (4 if self.view.startswith('Creator: ') else st['cols']); total=(len(vs)+cols-1)//cols; live={}; pending=None; token=self.token; index=0; opacity=1; geometry=None; jobs={}; waiting={}; surface=None
  if not hasattr(self,'image_workers'): self.image_workers=ThreadPoolExecutor(max_workers=3)
  title_font=tkfont.Font(root=self.root,family='Segoe UI',size=11,weight='bold')
  note_font=tkfont.Font(root=self.root,family='Segoe UI',size=10)
  def wrap(text,font,width,lines):
   text=' '.join(text.split()); result=[]
   while text and len(result)<lines:
    if font.measure(text)<=width: result.append(text); break
    end=1
    while end<len(text) and font.measure(text[:end+1])<=width: end+=1
    if len(result)==lines-1:
     while end>0 and font.measure(text[:end]+'…')>width:end-=1
     result.append(text[:end].rstrip()+'…'); break
    split=text.rfind(' ',0,end+1); end=split if split>0 else end
    result.append(text[:end]); text=text[end:].lstrip()
   return '\n'.join(result)
  def rounded(x,y,w,h,r,**kw):
   return c.create_polygon(x+r,y,x+r,y,x+w-r,y,x+w-r,y,x+w,y,x+w,y+r,x+w,y+h-r,x+w,y+h-r,x+w,y+h,x+w-r,y+h,x+r,y+h,x+r,y+h,x,y+h,x,y+h-r,x,y+r,x,y+r,x,y,x+r,y,smooth=True,splinesteps=12,**kw)
  gloss_enabled=bool(st.get('thumbnail_gloss',True))
  def decode(path,width):
   try:
    with Image.open(path) as source:
     im=source.convert('RGB'); height=int(width*9/16)
     # Remove only conventional 4:3 YouTube letterboxing when both bands are black.
     w,h=im.size; band=max(0,(h-round(w*9/16))//2)
     if band>0 and 1.30<=w/h<=1.36 and all(max(im.crop(b).resize((1,1)).getpixel((0,0)))<18 for b in [(0,0,w,band),(0,h-band,w,h)]): im=im.crop((0,band,w,h-band))
     im=ImageOps.contain(im,(width,height),Image.Resampling.LANCZOS)
     tile=Image.new('RGB',(width,height),'#19191f'); tile.paste(im,((width-im.width)//2,(height-im.height)//2))
     return thumbnail_gloss(tile,7,gloss_enabled)
   except Exception:return None
  def load_images():
   if token!=self.token:return
   for key,future in list(jobs.items()):
    if not future.done():continue
    jobs.pop(key); im=future.result()
    if im is None:continue
    photo=ImageTk.PhotoImage(im); self.thumb_cache[key]=photo; self.thumb_cache.move_to_end(key)
    while len(self.thumb_cache)>384:self.thumb_cache.popitem(last=False)
    for row in live.values():
     for card in row:
      if card['key']==key: c.itemconfigure(card['image'],image=photo); card['photo']=photo; c.itemconfigure(card['placeholder'],state='hidden')
   for key in list(waiting):
    if len(jobs)>=6:break
    waiting.pop(key)
    if key not in jobs and key not in self.thumb_cache:jobs[key]=self.image_workers.submit(decode,Path(key[0]),key[2])
   self.root.after(25,load_images)
  def stars(card,r,size,opacity=1):
   bg=card.get('starbg',PANEL); key=(r,size,bg,round(opacity,2)); photo=self.cached_photo(self.star_cache,key,lambda:star_image(r,size,bg,round(opacity,2)),512); card['notephoto' if size==10 else 'starphoto']=photo; return photo
  def paint_note(card):
   es=card['entries']
   if not es or 'note' not in card:return
   e=es[index%len(es)]; blend=lambda target:'#%02x%02x%02x'%tuple(round(a+(b-a)*opacity) for a,b in zip(ImageColor.getrgb(PANEL),ImageColor.getrgb(target)))
   c.itemconfigure(card['note'],text=wrap(e['quick'],note_font,card['width'],card.get('note_lines',3)),fill=blend(FG))
  def azure_paint(advance=False):
   if token!=self.token or self.skin!='Azure Dream':return
   w,h=c.winfo_width(),c.winfo_height()
   if w<2 or h<2:return
   if not hasattr(c,'azure_started'):c.azure_started=time.monotonic()
   animated=st.get('azure_animation',True)
   frame=int((time.monotonic()-c.azure_started)*12)%96 if animated else 0
   key=(w,h,frame)
   if getattr(c,'azure_key',None)!=key or not c.find_withtag('azure_bg'):
    with Image.open(BASE/'azure_frames'/f'{frame:03}.jpg') as im:
     c.azure_photo=ImageTk.PhotoImage(im.resize((w,h),Image.Resampling.BILINEAR))
    c.azure_key=key
    if not c.find_withtag('azure_bg'):c.create_image(0,c.canvasy(0),anchor='nw',image=c.azure_photo,tags='azure_bg')
    else:c.itemconfigure('azure_bg',image=c.azure_photo)
   c.coords('azure_bg',0,c.canvasy(0)); c.tag_lower('azure_bg')
  def azure_tick():
   self.azure_job=None
   if token!=self.token or not c.winfo_exists():return
   if self.root.state()=='normal' or self.root.state()=='zoomed':azure_paint(True)
   self.azure_job=self.root.after(83,azure_tick)
  def render():
   nonlocal pending,geometry,surface,cols,total
   pending=None
   if token!=self.token:return
   cw=max(1,c.winfo_width()); ch=max(1,c.winfo_height())
   cols=max(2,min(8,int(st.get('home_columns',4)))) if home else (4 if self.view.startswith('Creator: ') else max(1,int(st['cols'])))
   cols=min(cols,max(1,cw//(200 if self.compact_display else 160)))
   total=(len(vs)+cols-1)//cols; cell=max(1,cw//cols); width=max(40,cell-22); overhead=title_font.metrics("linespace")*2+note_font.metrics("linespace")*3+94+(2*note_font.metrics("linespace")+4 if self.view.startswith("Creator: ") else 0); ih=int(width*9/16); rh=ih+overhead
   thumb_width=width
   if home and cols==4 and not self.compact_display and ch>=440:
    # Fit two complete rows; preserve full card width and 16:9 thumbnails.
    compact_overhead=title_font.metrics('linespace')*2+note_font.metrics('linespace')+78
    rh=max((ch//2),compact_overhead+48)
    thumb_width=max(40,min(width,int((rh-compact_overhead)*16/9)))
    ih=int(thumb_width*9/16)
   elif home and not self.compact_display and ch>=overhead+30:
    visible=max(1,ch//rh); rh=ch//visible
    width=max(40,min(width,int((rh-overhead)*16/9))); thumb_width=width; ih=int(width*9/16)
   g=(cell,width,rh,cols,thumb_width)
   if geometry!=g:
    c.configure(cursor=''); c.delete('all'); live.clear(); geometry=g
    im=skin_surface(width+14,rh-8,TOP,PANEL,10).copy()
    if self.skin=='Obsidian':im.putalpha(im.getchannel('A').point(lambda a:a//2))
    if self.skin=='Azure Dream':
     alpha=max(0,min(100,int(st.get('azure_opacity',50))))
     im.putalpha(im.getchannel('A').point(lambda a:round(a*alpha/100)))
    surface=ImageTk.PhotoImage(im)
   region=(0,0,cw,max(ch,total*rh))
   if c.cget('scrollregion')!=' '.join(map(str,region)):c.configure(scrollregion=region)
   if self.skin=='Azure Dream':azure_paint()
   if not total:
    c.delete('empty'); c.create_text(cw/2,40,text='Your library is empty here. Import a video to get started.',fill=FG,tags='empty'); return
   if home:self.home_exposure(vs[max(0,int(c.canvasy(0)//rh))*cols:min(len(vs),math.ceil((c.canvasy(0)+ch)/rh)*cols)])
   first=max(0,int(c.canvasy(0)//rh)-2); last=min(total,int((c.canvasy(0)+ch)//rh)+3); wanted=set(range(first,last))
   for row in list(live):
    if row not in wanted:
     if any('row'+str(row) in c.gettags(item) for item in c.find_withtag('current')): c.configure(cursor='')
     c.delete('row'+str(row)); live.pop(row)
   for row in sorted(wanted-set(live)):
    cards=[]; live[row]=cards
    for col in range(cols):
     i=row*cols+col
     if i>=len(vs):break
     v=vs[i]; x=col*cell+(cell-width)//2; y=row*rh+11; tag='card'+str(i); tags=('row'+str(row),tag)
     c.create_image(x-7,y-7,image=surface,anchor='nw',tags=tags)
     back=rounded(x-7,y-7,width+14,rh-8,10,fill='',outline=EDGE,width=1,tags=tags)
     ph=c.create_text(x+width/2,y+ih/2,text='▶',fill='#777780',font=('Segoe UI',24),tags=tags); img=c.create_image(x+width/2,y+ih/2,tags=tags)
     path=CACHE/(v['youtube_id']+'.jpg'); key=(str(path),path.stat().st_mtime_ns if path.exists() else 0,thumb_width)
     card={'width':width,'key':key,'image':img,'placeholder':ph,'entries':sorted(v.get('entries',[]),key=lambda e:e['created'],reverse=True)}; cards.append(card)
     if key in self.thumb_cache:
      photo=self.thumb_cache[key]; self.thumb_cache.move_to_end(key); card['photo']=photo; c.itemconfigure(img,image=photo); c.itemconfigure(ph,state='hidden')
     elif key not in jobs:waiting[key]=None
     duration_badge(c,v,x+(width+thumb_width)//2,y+ih,tags)
     rental_badge(c,v,x+(width-thumb_width)//2,y+ih,tags)
     title=wrap(v['title'],title_font,width,2)
     c.create_text(x,y+ih+8,text=title,anchor='nw',fill=FG,font=title_font,tags=tags)
     creator=self.creator_for(v); cy=y+ih+title_font.metrics('linespace')*2+12
     if creator:
      ct='creator'+str(i); photo=self.creator_photo(creator,24,PANEL); card['creatorphoto']=photo
      c.create_image(x,cy,image=photo,anchor='nw',tags=('row'+str(row),ct)); creator_name=c.create_text(x+30,cy+12,text=wrap(creator['name'],note_font,max(10,width-30),1),anchor='w',fill=MUTED,font=note_font,tags=('row'+str(row),ct))
      c.tag_bind(ct,'<Enter>',lambda e,n=creator_name:(c.itemconfigure(n,fill=LINK),c.configure(cursor='hand2')))
      c.tag_bind(ct,'<Leave>',lambda e,n=creator_name:(c.itemconfigure(n,fill=MUTED),c.configure(cursor='')))
      c.tag_bind(ct,'<Button-1>',lambda e,creator=creator:self.show('Creator: '+creator['id']))
     sy=cy+32
     if self.view.startswith('Creator: '):
      for line in creator_video_dates(v):
       c.create_text(x,sy,text=line,anchor='nw',fill=MUTED,font=note_font,tags=tags); sy+=note_font.metrics('linespace')+2
     r=rating(v); card['starbg']='#%02x%02x%02x'%skin_surface(width+14,rh-8,TOP,PANEL,10).getpixel((15,min(rh-9,sy-y+15)))[:3]; size=min(16,max(8,(width-32)//5))
     if r:
      photo=stars(card,r,size); c.create_image(x,sy,image=photo,anchor='nw',tags=tags); c.create_text(x+photo.width()+4,sy,text='S+' if r==5.5 else f'{r:.2f}'.rstrip('0').rstrip('.'),anchor='nw',fill=RED if r>5 else GOLD,font=('Segoe UI',11),tags=tags)
     else:c.create_text(x,sy,text='Meh' if v.get('meh') else 'Unrated',anchor='nw',fill=MUTED,font=('Segoe UI',11),tags=tags)
     card['note_lines']=max(0,min(3,(y+rh-16-(sy+24))//note_font.metrics('linespace'))) if home and cols==4 and not self.compact_display and ch>=440 else 3
     if card['entries'] and card['note_lines']:
      card['note']=c.create_text(x,sy+24,width=width,anchor='nw',font=note_font,tags=tags); paint_note(card)
     c.tag_bind(tag,'<Enter>',lambda e,b=back:c.itemconfigure(b,outline=LINK))
     c.tag_bind(tag,'<Leave>',lambda e,b=back:c.itemconfigure(b,outline=EDGE))
     c.tag_bind(tag,'<Button-1>',lambda e,v=v:self.video(v))
   keys={card['key'] for cards in live.values() for card in cards}; waiting_keys=list(waiting)
   for key in waiting_keys:
    if key not in keys:waiting.pop(key,None)
  def schedule(*args):
   nonlocal pending
   if pending is None and token==self.token:pending=self.root.after(8,render)
  def scroll_changed(a,b):sb.set(a,b); schedule()
  c.configure(yscrollcommand=scroll_changed); c.bind('<Configure>',schedule); c.resize_cards=lambda:(c.yview_moveto(0),schedule()); schedule(); load_images()
  if self.skin=='Azure Dream' and st.get('azure_animation',True):self.azure_job=self.root.after(83,azure_tick)
  def fade(k=0):
   nonlocal index,opacity
   if token!=self.token:return
   steps=16; opacity=abs(k-steps)/steps
   if k==steps:index+=1
   for cards in live.values():
    for card in cards:paint_note(card)
   self.root.after(max(20,int(st['fade']*1000/steps)),lambda:fade(k+1)) if k<steps*2 else self.root.after(st['seconds']*1000,fade)
  self.root.after(st['seconds']*1000,fade)
 def thumb(self,p,v,width,action=None):
  try:
   path=CACHE/(v['youtube_id']+'.jpg'); key=(str(path),path.stat().st_mtime_ns,width)
   def make():
    with Image.open(path) as source:
     im=source.convert('RGB'); im.thumbnail((width,int(width*9/16))); return thumbnail_gloss(im,7,self.d['settings'].get('thumbnail_gloss',True))
   photo=self.cached_photo(self.thumb_cache,key,make,256); l=tk.Label(p,image=photo,bg=PANEL,cursor='hand2' if action else 'arrow'); l.image=photo; l.pack(fill='x')
  except Exception: l=self.label(p,'▶',28,bg=PANEL); l.pack(fill='x',ipady=20)
  if action:l.bind('<Button-1>',lambda e:action())
 def import_toast(self,text):
  old=getattr(self,'import_notice',None)
  if old is not None and old.winfo_exists(): old.destroy()
  notice=tk.Label(self.root,text=text,bg=SEARCH_BUTTON,fg=FG,font=('Segoe UI',10),padx=14,pady=9,highlightthickness=1,highlightbackground='#3b3b42')
  self.import_notice=notice
  notice.place(relx=0,rely=1,x=16,y=-16,anchor='sw'); notice.lift()
  self.root.after(5000,lambda: notice.destroy() if notice.winfo_exists() else None)
 def import_dialog(self):
  w=tk.Toplevel(self.root); w.title('Import videos'); w.configure(bg=BG); self.label(w,'Paste YouTube links, one per line').pack(padx=12,pady=8); t=tk.Text(w,width=65,height=10); t.pack(padx=12); status=self.label(w,''); status.pack()
  def start():
   rental=self.rental_choice()
   if rental is None:return
   urls=t.get('1.0','end').splitlines(); button.config(state='disabled'); status.config(text='Retrieving metadata…')
   def work():
    out=[]; errors=[]; seen={v['youtube_id'] for v in self.d['videos']}
    for url in urls:
     if not url.strip():continue
     x=videoid(url.strip())
     if not x or x in seen: errors.append(url); continue
     seen.add(x); link='https://www.youtube.com/watch?v='+x; v={'id':uid(),'youtube_id':x,'url':link,'title':x,'description':'','duration':'','created':now(),'entries':[]}
     try:
      with urllib.request.urlopen('https://www.youtube.com/oembed?'+urllib.parse.urlencode({'url':link,'format':'json'}),timeout=12) as r: m=json.load(r); v['title']=m['title']; v['channel']=m.get('author_name',''); v['channel_url']=m.get('author_url','')
     except Exception: pass
     try:
      upgrade_thumbnail(x)
     except Exception:pass
     key=read_api_key()
     if key:
      try:
       items=youtube_api(key,'videos',part='snippet,statistics',id=x).get('items',[])
       if items:v.update(view_count=items[0].get('statistics',{}).get('viewCount'),upload_date=items[0].get('snippet',{}).get('publishedAt',''))
       if items and 'description' in items[0].get('snippet',{}):v['description']=items[0]['snippet']['description']; v['description_complete']=True
      except Exception:pass
     v['duration']=fetch_duration(x)
     if rental:v['rental_until']=time.time()+30*86400
     out.append(v)
    def done():
     self.d['videos'].extend(out); self.save()
     if w.winfo_exists(): w.destroy()
     if out: self.show('Home')
     if errors or not out:
      messagebox.showerror('Import',f'Added {len(out)} video(s). Skipped {len(errors)} invalid or duplicate link(s).' if errors else 'No video links were entered.',parent=self.root)
     elif any(v['title']==v['youtube_id'] for v in out):
      messagebox.showwarning('Import','Video link saved, but title metadata could not be retrieved for one or more videos. You can edit it manually.',parent=self.root)
     else: self.import_toast('Video added successfully' if len(out)==1 else f'{len(out)} videos added successfully')
    self.root.after(0,done)
   threading.Thread(target=work,daemon=True).start()
  button=self.btn(w,'Import',start); button.pack(pady=10)
 def hero_thumbnail(self,p,v,width,canvas_only=False):
  height=round(width*9/16)
  try:
   with Image.open(io.BytesIO(v['preview_image']) if v.get('preview_image') else CACHE/(v['youtube_id']+'.jpg')) as source:
    im=source.convert('RGB'); w,h=im.size; band=max(0,(h-round(w*9/16))//2)
    if band and 1.30<=w/h<=1.36 and all(max(im.crop(box).resize((1,1)).getpixel((0,0)))<18 for box in [(0,0,w,band),(0,h-band,w,h)]): im=im.crop((0,band,w,h-band))
    im=ImageOps.contain(im,(width,height),Image.Resampling.LANCZOS)
    # Upscale small cached thumbnails without distorting their proportions.
    scale=min(width/im.width,height/im.height); im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
    tile=Image.new('RGB',(width,height),'#19191f'); tile.paste(im,((width-im.width)//2,(height-im.height)//2))
    tile=thumbnail_gloss(tile,14,self.d['settings'].get('thumbnail_gloss',True))
    photo=ImageTk.PhotoImage(tile)
    if canvas_only:return photo
    label=tk.Label(p,image=photo,bg=BG,bd=0); label.image=photo; label.pack(pady=(8,16))
  except Exception:
   if canvas_only:return None
   self.label(p,'Thumbnail unavailable',16,fg=MUTED).pack(pady=40)
 def toggle_meh(self,v):
  if v.get('meh'):v.pop('meh',None)
  else:
   v['meh']=True; v.pop('rental_until',None)
  self.save(); self.dismiss_spotlight(); self.creator_hover_close(); self.view='Mehlist' if v.get('meh') else 'Library'; self.video(v)
 def watch_button(self,p,v,preview=False,add_action=None):
  row=tk.Frame(p,bg=BG); row.pack(pady=2)
  if not preview:
   fav=self.icon_btn(row,'Remove from Favourites' if v.get('fav') else 'Add to Favourites',lambda:self.toggle(v,'fav'))
   heart=Image.new('RGBA',(144,144)); hd=ImageDraw.Draw(heart)
   points=[]
   for i in range(181):
    t=2*math.pi*i/180; points.append((72+3.65*16*math.sin(t)**3,65-3.65*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))))
   rose='#d94e70'
   if v.get('fav'):hd.polygon(points,fill=rose)
   else:hd.line(points,fill=rose,width=9,joint='curve')
   fav.action_image=ImageTk.PhotoImage(heart.resize((36,36),Image.Resampling.LANCZOS)); fav.configure(image=fav.action_image,width=44,height=44,padx=4,pady=4,highlightthickness=1,highlightbackground=EDGE); fav.pack(side='left',padx=4)
  if preview:
   add=self.icon_btn(row,'Add New Video',add_action,tooltip='Add to SafeTube'); add.configure(width=44,height=44,padx=4,pady=4,highlightthickness=1,highlightbackground=EDGE); add.pack(side='left',padx=4)
  w,h=260,54; im=Image.new('RGBA',(w,h)); draw=ImageDraw.Draw(im)
  for y in range(h):
   t=y/(h-1); c=tuple(round(a+(b-a)*t) for a,b in zip(*(((104,151,100),(48,99,61)) if self.skin=='Bliss' else ((171,65,70),(102,28,36)) if self.skin=='Christmas Classic' else ((53,177,255),(0,72,190))))); draw.line((0,y,w,y),fill=(tuple(round(a+(b-a)*t) for a,b in zip((83,83,83),(45,45,45))) if preview else c))
  mask=Image.new('L',(w,h)); ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=16,fill=255); im.putalpha(mask)
  photo=ImageTk.PhotoImage(im); btn=tk.Button(row,image=photo,text='▶   Watch Now',compound='center',font=('Segoe UI',16,'bold'),fg='white',activeforeground='white',bg=BG,activebackground=BG,bd=0,highlightthickness=0,cursor='hand2',command=lambda:self.watch(v,preview)); btn.image=photo; btn.pack(side='left')
  if not preview:
   journal=self.icon_btn(row,'Review',lambda:self.entry(v)); journal.configure(width=44,height=44,padx=4,pady=4,highlightthickness=1,highlightbackground=EDGE); journal.pack(side='left',padx=4)
   meh=self.icon_btn(row,'Mehlist',lambda:self.toggle_meh(v),tooltip='Remove from Mehlist' if v.get('meh') else 'Add to Mehlist'); meh.configure(width=44,height=44,padx=4,pady=4,highlightthickness=1,highlightbackground=GOLD if v.get('meh') else EDGE); meh.pack(side='left',padx=4)
  if preview:
   normal=Image.new('RGBA',(w+24,h+24)); normal.alpha_composite(im,(12,12)); btn.image=ImageTk.PhotoImage(normal)
   grey=btn.image
   blue=Image.new('RGBA',(w,h)); bd=ImageDraw.Draw(blue)
   for yy in range(h):
    t=yy/(h-1); bd.line((0,yy,w,yy),fill=tuple(round(a+(b-a)*t) for a,b in zip((53,177,255),(0,72,190))))
   blue.putalpha(mask); tile=Image.new('RGBA',(w+24,h+24)); tile.alpha_composite(blue,(12,12)); enabled=ImageTk.PhotoImage(tile)
   def tick():
    if not btn.winfo_exists():return
    ident,deadline=getattr(self,'once_permission',(None,0))
    left=max(0,math.ceil(deadline-time.monotonic())) if ident==v['youtube_id'] else 0
    btn.configure(image=enabled if left else grey,state='normal' if left else 'disabled',disabledforeground='#aaaaaa',cursor='hand2' if left else 'arrow',text=f'▶ Watch Now · {left//60}:{left%60:02d}' if left else '▶   Watch Now',command=lambda:self.watch(v,True))
    btn.after(250,tick)
   btn.once_images=(grey,enabled); tick()
   return
  glow_color=GOLD if self.skin=='Christmas Classic' else LINK
  frames=[]; active=[False]; job=[None]
  for phase in range(8):
   tile=Image.new('RGBA',(w+24,h+24)); halo=Image.new('RGBA',tile.size); hd=ImageDraw.Draw(halo); hd.rounded_rectangle((10,10,w+13,h+13),radius=18,fill=(*ImageColor.getrgb(glow_color),180)); tile.alpha_composite(halo.filter(ImageFilter.GaussianBlur(7))); tile.alpha_composite(im,(12,12)); d=ImageDraw.Draw(tile)
   for j in range(4):
    xx=22+(j*67+phase*9)%(w-20); yy=16+(j%2)*(h-8); r=2+(phase+j)%3; d.line((xx-r,yy,xx+r,yy),fill='#fff8d9',width=1); d.line((xx,yy-r,xx,yy+r),fill='#fff8d9',width=1)
   frames.append(ImageTk.PhotoImage(tile))
  normal=Image.new('RGBA',(w+24,h+24)); normal.alpha_composite(im,(12,12)); btn.image=ImageTk.PhotoImage(normal); btn.configure(image=btn.image); btn.glow_frames=frames
  def tick(i=0):
   if not active[0] or not btn.winfo_exists():return
   btn.configure(image=frames[i%len(frames)]); job[0]=btn.after(110,lambda:tick(i+1))
  def leave(event=None):
   active[0]=False
   if job[0] is not None:btn.after_cancel(job[0]); job[0]=None
   if btn.winfo_exists():btn.configure(image=btn.image)
  def enter(event):
   if not active[0]:active[0]=True; tick()
  btn.bind('<Enter>',enter); btn.bind('<Leave>',leave); btn.bind('<Destroy>',leave)
 def description_panel(self,c,description,left,y,width,expanded,toggle,refs,tags=()):
  font=tkfont.Font(root=c,family='Segoe UI',size=11); wrap=max(40,width-36)
  lines=[]
  for paragraph in description.split('\n'):
   while font.measure(paragraph)>wrap:
    lo,hi=1,len(paragraph)
    while lo<hi:
     mid=(lo+hi+1)//2
     if font.measure(paragraph[:mid])<=wrap:lo=mid
     else:hi=mid-1
    cut=paragraph.rfind(' ',0,lo+1); cut=cut if cut>0 else lo
    lines.append(paragraph[:cut]); paragraph=paragraph[cut:].lstrip()
   lines.append(paragraph)
  long=len(lines)>3
  if long and not expanded:
   preview=lines[:3]; tail=preview[-1].rstrip()
   while tail and font.measure(tail+'…')>wrap:tail=tail[:-1]
   preview[-1]=tail+'…'; text='\n'.join(preview)
  else:text=description
  # Draw wrapped lines as separate text runs so URLs have their own hit targets.
  visible=lines if expanded or not long else preview
  pattern=re.compile(r'https?://[^\s<>"\']+|(?<![\w@])www\.[^\s<>"\']+',re.I)
  spans=[]
  for m in pattern.finditer(description):
   url=m.group().rstrip('.,;:!?)]}')
   if url:spans.append((m.start(),m.start()+len(url),url))
  lineheight=font.metrics('linespace'); pos=0; body=None
  for i,line in enumerate(visible):
   original=lines[i]; start=description.find(original,pos) if original else pos
   if start<0:start=pos
   pos=start+len(original); limit=start+len(line.rstrip('…')) if long and not expanded and i==2 else start+len(line)
   runs=[]; cursor=0
   for lo,hi,url in spans:
    if hi<=start:continue
    if lo>=limit:break
    l=max(0,lo-start); r=min(len(line),hi-start,limit-start)
    if l>cursor:runs.append((line[cursor:l],None))
    if r>l:runs.append((line[l:r],url)); cursor=r
   if cursor<len(line):runs.append((line[cursor:],None))
   xx=left+18
   for chunk,url in runs:
    item=c.create_text(xx,y+14+i*lineheight,text=chunk,font=('Segoe UI',11),fill=LINK if url else MUTED,anchor='nw',tags=tags)
    if body is None:body=item
    if url:
     c.tag_bind(item,'<Button-1>',lambda e,u=url:self.open_description_link(u))
     c.tag_bind(item,'<Enter>',lambda e,t=item:(c.configure(cursor='hand2'),c.itemconfigure(t,font=('Segoe UI',11,'underline'))))
     c.tag_bind(item,'<Leave>',lambda e,t=item:(c.configure(cursor=''),c.itemconfigure(t,font=('Segoe UI',11))))
    xx+=font.measure(chunk)
  if body is None:body=c.create_text(left+18,y+14,text='',tags=tags)
  bottom=y+14+len(visible)*lineheight+12
  if long:
   button=c.create_text(left+18,bottom,text='Show less  ▴' if expanded else 'Show more  ▾',font=('Segoe UI',11,'bold'),fill=FG,anchor='nw',tags=tags)
   c.tag_bind(button,'<Button-1>',lambda e:toggle()); c.tag_bind(button,'<Enter>',lambda e:(c.configure(cursor='hand2'),c.itemconfigure(button,fill=LINK))); c.tag_bind(button,'<Leave>',lambda e:(c.configure(cursor=''),c.itemconfigure(button,fill=FG)))
   bottom=c.bbox(button)[3]+14
  height=max(30,bottom-y); tile=Image.new('RGBA',(width,height)); ImageDraw.Draw(tile).rounded_rectangle((0,0,width-1,height-1),radius=14,fill=(*ImageColor.getrgb(PANEL),128))
  photo=ImageTk.PhotoImage(tile); refs.append(photo); panel=c.create_image(left,y,image=photo,anchor='nw',tags=tags); c.tag_lower(panel,body)
  return bottom+12
 def azure_video(self,v):
  self.clear(); self.btn(self.main,'‹  Back',lambda:self.show(self.view)).pack(anchor='w')
  c=MetalCanvas(self.main,bg=BG,highlightthickness=0,yscrollincrement=1); c.smooth_wheel=True; c.wheel_target=None; c.wheel_job=None
  sb=DarkScrollbar(self.main,orient='vertical',command=lambda *args:self.direct_scroll(c,*args)); sb.pack(side='right',fill='y'); c.pack(fill='both',expand=True); self.active_canvas=c
  token=self.token; st=self.d['settings']; started=time.monotonic(); refs=[]; widgets=[]; expanded=[False]
  def paint():
   if token!=self.token or not c.winfo_exists():return
   w,h=c.winfo_width(),c.winfo_height()
   if w<2 or h<2:return
   frame=int((time.monotonic()-started)*12)%96 if st.get('azure_animation',True) else 0; key=(w,h,frame)
   if getattr(c,'azure_key',None)!=key or not c.find_withtag('azure_bg'):
    with Image.open(BASE/'azure_frames'/f'{frame:03}.jpg') as im: c.azure_photo=ImageTk.PhotoImage(im.resize((w,h),Image.Resampling.BILINEAR))
    c.azure_key=key
    if not c.find_withtag('azure_bg'):c.create_image(0,c.canvasy(0),anchor='nw',image=c.azure_photo,tags='azure_bg')
    else:c.itemconfigure('azure_bg',image=c.azure_photo)
   c.coords('azure_bg',0,c.canvasy(0)); c.tag_lower('azure_bg')
   if c.find_withtag('azure_panel'):c.coords('azure_panel',w//2,c.canvasy(0))
  def tick():
   self.azure_job=None
   if token!=self.token:return
   paint(); self.azure_job=self.root.after(83,tick)
  def layout(event=None):
   if token!=self.token:return
   w=max(1,c.winfo_width()); h=max(1,c.winfo_height()); width=min(1050,max(220,w-65)); x=w//2; y=20
   c.delete('content'); refs.clear()
   for widget in widgets:widget.destroy()
   widgets.clear()
   def textline(text,size=12,color=FG,anchor='n',xx=None):
    nonlocal y
    item=c.create_text(x if xx is None else xx,y,text=text,font=('Segoe UI',size),fill=color,width=width-24,anchor=anchor,justify='center' if anchor=='n' else 'left',tags='content'); y=c.bbox(item)[3]+12; return item
   def buttonrow(items):
    nonlocal y
    f=tk.Frame(c,bg=PANEL); widgets.append(f)
    for title,action in items:self.btn(f,title,action).pack(side='left',padx=3)
    f.update_idletasks(); c.create_window(x,y,window=f,anchor='n',tags='content'); y+=f.winfo_reqheight()+18
   try:
    with Image.open(io.BytesIO(v['preview_image']) if v.get('preview_image') else CACHE/(v['youtube_id']+'.jpg')) as source: im=ImageOps.contain(source.convert('RGB'),(width,round(width*9/16)),Image.Resampling.LANCZOS)
    scale=min(width/im.width,round(width*9/16)/im.height); im=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),Image.Resampling.LANCZOS); im=thumbnail_gloss(im,14,self.d['settings'].get('thumbnail_gloss',True))
    photo=ImageTk.PhotoImage(im); refs.append(photo); c.create_image(x,y,image=photo,anchor='n',tags='content'); y+=im.height+20
   except Exception:textline('Thumbnail unavailable',16,MUTED)
   textline(v['title'],23)
   creator=self.creator_for(v)
   if creator:
    photo=self.creator_photo(creator,36,BG); refs.append(photo); item=c.create_image(x,y,image=photo,anchor='n',tags='content'); y+=40; name=textline(creator['name'],12,MUTED)
    for target in (item,name):
     c.tag_bind(target,'<Button-1>',lambda e:self.show('Creator: '+creator['id'])); c.tag_bind(target,'<Enter>',lambda e:c.configure(cursor='hand2')); c.tag_bind(target,'<Leave>',lambda e:c.configure(cursor=''))
   if v.get('duration'):textline(duration_label(v['duration'],True),12,MUTED)
   stats=discovery_stats(v)
   if stats:textline(stats,11,MUTED)
   r=rating(v); f=tk.Frame(c,bg=BG); widgets.append(f); self.rating_widget(f,r,28,BG).pack(); f.update_idletasks(); c.create_window(x,y,window=f,anchor='n',tags='content'); y+=f.winfo_reqheight()+12
   if 'rental_until' in v:
    textline(f'Rented · {self.rental_days(v)} days left',11,GOLD)
    buttonrow([('Keep permanently',lambda:self.keep_rental(v)),('Stop renting',lambda:self.stop_rental(v))])
   f=tk.Frame(c,bg=BG); widgets.append(f); self.watch_button(f,v); f.update_idletasks(); c.create_window(x,y,window=f,anchor='n',tags='content'); y+=f.winfo_reqheight()+8
   buttonrow([(('✓ ' if v.get('later') else '')+'Watch later',lambda:self.toggle(v,'later')),('Edit metadata',lambda:self.edit(v)),('Add to playlist',lambda:self.add_playlist(v))])
   if v.get('description','').strip():
    def toggle_description():
     expanded[0]=not expanded[0]; c.configure(cursor=''); layout()
    y=self.description_panel(c,v['description'],x-width//2,y,width,expanded[0],toggle_description,refs,('content',))
   textline('Reviews',18)
   if not v['entries']:textline('No journal entries yet.',11,MUTED)
   for e in sorted(v['entries'],key=lambda e:e['created'],reverse=True):
    textline('Rating: S+' if e['rating']>5 else f"Rating: {e['rating']:g}",16,RED if e['rating']>5 else GOLD)
    if e['quick']:textline(e['quick'],12)
    textline(date(e['created']),9,MUTED)
    if e.get('detail'):textline(e['detail'],11)
    buttonrow([('Edit entry',lambda e=e:self.entry(v,e)),('Delete entry',lambda e=e:self.del_entry(v,e))])
   buttonrow([('Delete video',lambda:self.delete(v))]); height=max(h,y+20)
   # Alpha is on the content surface only, not the window or text.
   alpha=max(0,min(100,int(st.get('azure_opacity',50))))
   if alpha:
    tile=Image.new('RGBA',(max(1,width+24),h),(*ImageColor.getrgb(BG),round(alpha*255/100))); photo=ImageTk.PhotoImage(tile); refs.append(photo); panel=c.create_image(x,c.canvasy(0),image=photo,anchor='n',tags=('content','azure_panel')); c.tag_lower(panel)
   c.configure(scrollregion=(0,0,w,height)); paint()
  def scrolled(a,b):
   sb.set(a,b)
   if c.find_withtag('azure_bg'):c.coords('azure_bg',0,c.canvasy(0))
   if c.find_withtag('azure_panel'):c.coords('azure_panel',c.winfo_width()//2,c.canvasy(0))
  c.configure(yscrollcommand=scrolled); c.bind('<Configure>',layout); self.azure_job=self.root.after(83,tick)
 def ensure_description(self,v):
  key=read_api_key()
  if not key or v.get('description_complete') or v.get('description_manual'):return
  old=v.get('description','')
  # Existing nonempty descriptions may have been edited manually. Only replace clear previews.
  if old.strip() and not old.rstrip().endswith(('...','…')):return
  pending=getattr(self,'description_pending',set()); self.description_pending=pending
  ident=v['id']
  if ident in pending:return
  pending.add(ident); token=self.token
  import queue
  result=queue.Queue()
  def work():
   try:
    items=youtube_api(key,'videos',part='snippet',id=v['youtube_id']).get('items',[])
    result.put(items[0]['snippet']['description'] if items and 'description' in items[0].get('snippet',{}) else None)
   except Exception:result.put(None)
  def poll():
   try:desc=result.get_nowait()
   except queue.Empty:self.root.after(150,poll); return
   pending.discard(ident)
   if desc is None or v not in self.d['videos'] or v.get('description_manual') or v.get('description','')!=old:return
   v['description']=desc; v['description_complete']=True; self.save()
   if token==self.token:self.video(v)
  threading.Thread(target=work,daemon=True).start(); self.root.after(150,poll)
 def backfill_upload_dates(self,vs,creator_id):
  key=read_api_key()
  if not key:return
  if not hasattr(self,'upload_attempts'):self.upload_attempts={}
  now_mono=time.monotonic()
  ids=list(dict.fromkeys(v['youtube_id'] for v in vs if creator_date_key(v,'upload_date') is None and now_mono-self.upload_attempts.get(v['youtube_id'],-10000)>300))
  if not ids:return
  for ident in ids:self.upload_attempts[ident]=now_mono
  results=queue.Queue(); token=self.token
  def work():
   found={}
   try:
    for i in range(0,len(ids),50):
     items=youtube_api(key,'videos',part='snippet',id=','.join(ids[i:i+50])).get('items',[])
     for item in items:
      published=item.get('snippet',{}).get('publishedAt')
      if published:found[item['id']]=published
   except Exception:
    if DIAG:DIAG.record('Upload date refresh failed')
   finally:results.put(found)
  def poll():
   try:found=results.get_nowait()
   except queue.Empty:self.root.after(250,poll); return
   changed=False
   for v in self.d['videos']:
    published=found.get(v.get('youtube_id'))
    if published and creator_date_key(v,'upload_date') is None:
     v['upload_date']=published; changed=True
   if changed:
    self.save()
    if self.token==token and self.view=='Creator: '+creator_id and not self.creator_online.get(creator_id,False):self.show(self.view)
  threading.Thread(target=work,daemon=True).start(); self.root.after(250,poll)
 def ensure_video_stats(self,v):
  key=read_api_key()
  if not key or (v.get('view_count') is not None and creator_date_key(v,'upload_date') is not None):return
  pending=getattr(self,'stats_pending',set()); self.stats_pending=pending
  ident=v['id']
  if ident in pending:return
  pending.add(ident); token=self.token
  import queue
  result=queue.Queue()
  def work():
   try:
    items=youtube_api(key,'videos',part='snippet,statistics',id=v['youtube_id']).get('items',[])
    result.put(items[0] if items else {})
   except Exception:result.put({})
  def poll():
   try:detail=result.get_nowait()
   except queue.Empty:self.root.after(150,poll); return
   pending.discard(ident)
   if v not in self.d['videos']:return
   changed=False
   for field,value in (('view_count',detail.get('statistics',{}).get('viewCount')),('upload_date',detail.get('snippet',{}).get('publishedAt'))):
    if value not in (None,'') and v.get(field)!=value:v[field]=value; changed=True
   if changed:
    self.save()
    if token==self.token:self.video(v)
  threading.Thread(target=work,daemon=True).start(); self.root.after(150,poll)
 def video(self,v,preview=None):
  if DIAG:DIAG.record('Video page opened')
  if self.skin=='Azure Dream' and preview is None:
   self.azure_video(v); self.ensure_description(v); self.ensure_video_stats(v); return
  self.clear(); self.btn(self.main,'‹  Back',lambda:self.show(self.view)).pack(anchor='w')
  c=MetalCanvas(self.main,bg=BG,highlightthickness=0,yscrollincrement=1); c.smooth_wheel=True; c.wheel_target=None; c.wheel_job=None
  sb=DarkScrollbar(self.main,orient='vertical',command=lambda *args:self.direct_scroll(c,*args)); sb.pack(side='right',fill='y'); c.pack(fill='both',expand=True); c.configure(yscrollcommand=sb.set); self.active_canvas=c
  refs=[]; widgets=[]; pending=[None]; last=[None]; expanded=[False]
  def layout():
   pending[0]=None
   if self.active_canvas is not c or not c.winfo_exists():return
   w=c.winfo_width(); h=c.winfo_height(); width=min(1050,max(220,w-65)); x=w//2; left=x-width//2; y=8
   if last[0]==w:return
   last[0]=w; old=c.canvasy(0); c.delete('all'); refs.clear()
   for widget in widgets:widget.destroy()
   widgets.clear()
   def textline(text,size=12,color=FG,xx=None,anchor='n',wrap=None,gap=8):
    nonlocal y
    item=c.create_text(x if xx is None else xx,y,text=text,font=('Segoe UI',size),fill=color,width=wrap or width,anchor=anchor,justify='center' if anchor=='n' else 'left'); y=c.bbox(item)[3]+gap; return item
   def row(items,xx=None,anchor='n',bg=BG):
    nonlocal y
    f=tk.Frame(c,bg=bg); widgets.append(f)
    for title,action in items:self.btn(f,title,action).pack(side='left',padx=3)
    f.update_idletasks(); c.create_window(x if xx is None else xx,y,window=f,anchor=anchor); y+=f.winfo_reqheight()+12
   def stars(r,size,bg,xx=None):
    nonlocal y
    label='S+' if r==5.5 else f'{r:.2f}'.rstrip('0').rstrip('.') if r else 'Unrated'; color=RED if r>5 else GOLD if r else MUTED
    font=tkfont.Font(root=c,family='Segoe UI',size=max(7,size-3)); tw=font.measure(label); photo=None
    if r:photo=ImageTk.PhotoImage(star_image(r,size,bg,1)); refs.append(photo)
    total=tw+(photo.width()+4 if photo else 0); start=x-total//2 if xx is None else xx
    hh=max(font.metrics('linespace'),photo.height() if photo else 0)
    if photo:c.create_image(start,y+hh//2,image=photo,anchor='w'); start+=photo.width()+4
    c.create_text(start,y+hh//2,text=label,font=('Segoe UI',max(7,size-3)),fill=color,anchor='w'); y+=hh+10
   photo=self.hero_thumbnail(c,v,width,canvas_only=True)
   if photo:refs.append(photo); c.create_image(x,y,image=photo,anchor='n'); y+=photo.height()+16
   else:textline('Thumbnail unavailable',16,MUTED)
   textline(v['title'],23)
   creator=self.creator_for(v)
   if creator:
    photo=self.creator_photo(creator,36,BG); refs.append(photo); label=creator['name']; duration=('  ·  '+duration_label(v['duration'],True) if v.get('duration') else '')
    font=tkfont.Font(root=c,family='Segoe UI',size=12); start=x-(44+font.measure(label)+font.measure(duration))//2
    avatar=c.create_image(start,y+18,image=photo,anchor='w'); name=c.create_text(start+44,y+18,text=label,font=('Segoe UI',12),fill=MUTED,anchor='w')
    if duration:c.create_text(start+44+font.measure(label),y+18,text=duration,font=('Segoe UI',12),fill=MUTED,anchor='w')
    y+=42
    for item in (avatar,name):
     c.tag_bind(item,'<Button-1>',lambda e:self.show('Creator: '+creator['id'])); c.tag_bind(item,'<Enter>',lambda e:(c.configure(cursor='hand2'),c.itemconfigure(name,fill=LINK))); c.tag_bind(item,'<Leave>',lambda e:(c.configure(cursor=''),c.itemconfigure(name,fill=MUTED)))
   elif v.get('duration'):textline(duration_label(v['duration'],True),12,MUTED)
   stats=discovery_stats(v)
   if stats:textline(stats,11,MUTED)
   if preview is None:
    if v.get('meh'):
     mf=tkfont.Font(root=c,family='Segoe UI',size=25); mx=x-(mf.measure('Meh')+38)//2; my=y+19
     c.create_oval(mx,my-12,mx+24,my+12,outline=MUTED,width=2)
     for ex in (mx+8,mx+16):c.create_oval(ex-1.5,my-5,ex+1.5,my-2,fill=MUTED,outline='')
     c.create_line(mx+7,my+5,mx+17,my+5,fill=MUTED,width=2)
     c.create_text(mx+38,my,text='Meh',font=mf,fill=MUTED,anchor='w'); y+=mf.metrics('linespace')+10
     textline('Mehlisted · Excluded from recommendations',11,MUTED)
    elif 0<rating(v)<=2.5:
     r=rating(v); label=f'{r:.2f}'.rstrip('0').rstrip('.')
     font=tkfont.Font(root=c,family='Segoe UI',size=25); step=30; start=x-(5*step+font.measure(label)+4)//2
     for i in range(5):
      cx=start+i*step+14; cy=y+15
      pts=[coord for j in range(10) for coord in (cx+math.cos(-math.pi/2+j*math.pi/5)*(13 if j%2==0 else 6),cy+math.sin(-math.pi/2+j*math.pi/5)*(13 if j%2==0 else 6))]
      c.create_polygon(pts,fill='',outline='#414141',width=1.5)
      fraction=max(0,min(1,r-i)); cutoff=cx-13+26*fraction
      if fraction:
       for j in range(10):
        ax,ay=pts[2*j:2*j+2]; k=(j+1)%10; bx1,by1=pts[2*k:2*k+2]
        if ax>cutoff and bx1>cutoff:continue
        if ax>cutoff:ay+=(by1-ay)*(cutoff-ax)/(bx1-ax); ax=cutoff
        elif bx1>cutoff:by1=ay+(by1-ay)*(cutoff-ax)/(bx1-ax); bx1=cutoff
        c.create_line(ax,ay,bx1,by1,fill='#777777',width=1.5)
     c.create_text(start+5*step+4,y+15,text=label,font=font,fill='#777777',anchor='w'); y+=40
     bf=tkfont.Font(root=c,family='Segoe UI',size=16); bx=x-(bf.measure('Blacklisted')+26)//2; by=y+12
     c.create_oval(bx,by-9,bx+18,by+9,outline='#b63e43',width=2)
     c.create_line(bx+3,by-6,bx+15,by+6,fill='#b63e43',width=2)
     c.create_text(bx+26,by,text='Blacklisted',font=bf,fill='#b63e43',anchor='w'); y+=36
    else:stars(rating(v),28,BG)
    if 'rental_until' in v:
     textline(f'Rented · {self.rental_days(v)} days left',11,GOLD)
     row([('Keep permanently',lambda:self.keep_rental(v)),('Stop renting',lambda:self.stop_rental(v))])
   def add_preview():
    class Proxy:
     def configure(self,**kw):pass
    self.discovery_add(preview,'video',Proxy())
    if self.discovery_added(preview,'video'):self.discovery_preview(preview)
   f=tk.Frame(c,bg=BG); widgets.append(f); self.watch_button(f,v,preview is not None,add_preview); f.update_idletasks(); c.create_window(x,y,window=f,anchor='n'); y+=f.winfo_reqheight()+8
   if preview is not None:
    textline('Choose Watch once or add this video to SafeTube.',9,MUTED,gap=14)
   else:row([(('✓  ' if v.get('later') else '')+'Watch later',lambda:self.toggle(v,'later')),('Edit metadata',lambda:self.edit(v)),('Add to playlist',lambda:self.add_playlist(v))])
   if v.get('description','').strip():
    def toggle_description():
     expanded[0]=not expanded[0]; last[0]=None; c.configure(cursor=''); layout()
    y=self.description_panel(c,v['description'],left,y,width,expanded[0],toggle_description,refs)
   if preview is not None:
    height=max(h,y+12); c.configure(scrollregion=(0,0,w,height)); c.yview_moveto(max(0,min(old,height-h))/height); return
   y+=12; textline('Reviews',18,FG,left,'nw',width,16)
   if not v['entries']:textline('No journal entries yet.',11,MUTED,left,'nw')
   for e in sorted(v['entries'],key=lambda e:e['created'],reverse=True):
    top=y; panel=c.create_rectangle(left,top,left+width,top+1,fill=PANEL,outline=''); y+=16
    stars(e['rating'],19,PANEL,left+18)
    if e['quick']:textline(e['quick'],12,FG,left+18,'nw',width-40,4)
    textline(date(e['created']),8,MUTED,left+18,'nw',width-40)
    if e.get('detail'):textline(e['detail'],11,FG,left+18,'nw',width-40)
    row([('Edit entry',lambda e=e:self.entry(v,e)),('Delete entry',lambda e=e:self.del_entry(v,e))],left+15,'nw',PANEL); y+=8; c.coords(panel,left,top,left+width,y)
    if c.metal_enabled:
     c.itemconfigure(panel,fill=''); glass=c.glass_panel(left,top,width,y-top); c.tag_lower(glass,panel)
    y+=12
   row([('Delete video',lambda:self.delete(v))],left+width,'ne'); height=max(h,y+12); c.configure(scrollregion=(0,0,w,height)); c.yview_moveto(max(0,min(old,height-h))/height)
  def resize(event):
   if pending[0] is not None:c.after_cancel(pending[0])
   pending[0]=c.after(60,layout)
  c.bind('<Configure>',resize)
  if preview is None:self.ensure_description(v); self.ensure_video_stats(v)
 def open_description_link(self,url):
  if url.lower().startswith('www.'):url='https://'+url
  try:
   parsed=urllib.parse.urlsplit(url)
   if parsed.scheme.lower() not in ('http','https') or not parsed.hostname:return
   browser=self.d['settings'].get('browser')
   if browser:subprocess.Popen([browser,url])
   else:webbrowser.open(url)
  except Exception as e:messagebox.showerror('Browser',str(e))
 def choose_watch_browser(self):
  choices={'System default':''}
  for name,rel in [('Brave','BraveSoftware/Brave-Browser/Application/brave.exe'),('Google Chrome','Google/Chrome/Application/chrome.exe'),('Microsoft Edge','Microsoft/Edge/Application/msedge.exe'),('Firefox','Mozilla Firefox/firefox.exe'),('Opera','Programs/Opera/launcher.exe')]:
   for env in ('LOCALAPPDATA','PROGRAMFILES','PROGRAMFILES(X86)'):
    base=os.getenv(env)
    if base and (Path(base)/rel).is_file():choices[name]=str(Path(base)/rel); break
  current=self.d['settings'].get('browser','')
  if current and current not in choices.values() and Path(current).is_file():choices['Previously selected browser']=current
  w=tk.Toplevel(self.root); w.title('Choose your browser'); w.configure(bg=BG); w.transient(self.root); w.resizable(False,False)
  panel=tk.Frame(w,bg=BG,padx=24,pady=20); panel.pack(fill='both',expand=True)
  self.label(panel,'Open video with',20).pack(anchor='w')
  self.label(panel,'Choose your preferred browser.',11).pack(anchor='w',pady=(4,12))
  selected=tk.StringVar(value=next((k for k,v in choices.items() if v==current),'System default'))
  for name in choices:tk.Radiobutton(panel,text=name,variable=selected,value=name,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w',pady=3)
  def browse():
   path=filedialog.askopenfilename(parent=w,filetypes=[('Executable','*.exe')])
   if path:
    choices['Custom browser']=path; selected.set('Custom browser'); custom.configure(text=Path(path).name)
  custom=tk.Radiobutton(panel,text='Custom browser',variable=selected,value='Custom browser',bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG); custom.pack(anchor='w')
  self.btn(panel,'Browse…',browse).pack(anchor='w',pady=5)
  result=[None]
  def finish(remember):
   if selected.get() not in choices:return
   result[0]=(choices[selected.get()],remember); w.destroy()
  buttons=tk.Frame(panel,bg=BG); buttons.pack(fill='x',pady=(14,0))
  self.btn(buttons,'Just once',lambda:finish(False)).pack(side='left',padx=4)
  self.btn(buttons,'Always',lambda:finish(True)).pack(side='left',padx=4)
  self.btn(buttons,'Cancel',w.destroy).pack(side='left',padx=4)
  w.bind('<Escape>',lambda e:w.destroy()); w.update_idletasks(); w.geometry('+%d+%d'%(self.root.winfo_rootx()+max(0,(self.root.winfo_width()-w.winfo_reqwidth())//2),self.root.winfo_rooty()+max(0,(self.root.winfo_height()-w.winfo_reqheight())//2))); w.grab_set(); self.root.wait_window(w)
  return result[0]
 def watch(self,v,preview=False):
  if preview:
   ident,deadline=getattr(self,'once_permission',(None,0))
   if ident!=v['youtube_id'] or time.monotonic()>=deadline:return
  try:
   st=self.d['settings']
   browser=st.get('browser','')
   if not st.get('browser_remember',False):
    choice=self.choose_watch_browser()
    if choice is None:return
    browser,remember=choice
    if remember:st['browser']=browser; st['browser_remember']=True; self.save()
   if preview:
    ident,deadline=getattr(self,'once_permission',(None,0))
    if ident!=v['youtube_id'] or time.monotonic()>=deadline:return
   if browser:subprocess.Popen([browser,v['url']])
   elif not webbrowser.open(v['url']):raise RuntimeError('Could not open the default browser.')
   if not preview:
    v['opened']=now()
    if 'rental_until' in v:v['rental_until']=time.time()+30*86400
    self.save()
   self.music.watch()
   if preview:self.once_permission=(None,0)
   if preview or v in self.d['videos']:self.await_watch_return(v,preview)
  except Exception as e:messagebox.showerror('Browser',str(e))
 def await_watch_return(self,v,once=False):
  generation=getattr(self,'watch_return_generation',0)+1; self.watch_return_generation=generation
  departed=[False]; started=time.monotonic()
  def poll():
   if generation!=self.watch_return_generation or (not once and v not in self.d['videos']):return
   try:
    if sys.platform=='win32':
     import ctypes
     user32=ctypes.windll.user32
     from ctypes import wintypes
     user32.GetForegroundWindow.restype=wintypes.HWND
     pid=wintypes.DWORD()
     user32.GetWindowThreadProcessId(user32.GetForegroundWindow(),ctypes.byref(pid))
     active=pid.value==os.getpid()
    else:active=self.root.focus_displayof() is not None
   except Exception:active=self.root.focus_displayof() is not None
   if not active:departed[0]=True
   elif departed[0]:
    self.watch_feedback(v,once); return
   elif time.monotonic()-started>30:return
   self.root.after(250,poll)
  self.root.after(100,poll)
 def watch_feedback(self,v,once=False):
  old=getattr(self,'watch_feedback_panel',None)
  if old is not None and old.winfo_exists():old.destroy()
  panel=tk.Frame(self.root,bg=PANEL,highlightthickness=1,highlightbackground=EDGE,padx=24,pady=16); self.watch_feedback_panel=panel
  def close():
   if panel.winfo_exists():panel.destroy()
  def choose(action):
   nonlocal v
   if once:
    existing=next((x for x in self.d['videos'] if x['youtube_id']==v['youtube_id']),None)
    if existing is not None:v=existing
   if action=='review':
    close(); self.entry(v,on_cancel=lambda:self.watch_feedback(v,once)); return
   if once:self.persist_once(v,action=='rent')
   if v not in self.d['videos']:close(); return
   if action in ('permanent','rent'):
    close(); self.video(v); self.watch_feedback(v,True); return
   close()
   if action=='fav':
    v['fav']=True; v.pop('rental_until',None); self.save(); self.video(v)
   elif action=='meh':
    if not v.get('meh'):self.toggle_meh(v)
  self.label(panel,'Welcome back!',17,bg=PANEL).pack()
  self.label(panel,'What did you think of the video?',12,bg=PANEL).pack(pady=(6,4))
  self.label(panel,v['title'],11,bg=PANEL,fg=MUTED,wraplength=440,justify='center').pack(pady=(0,12))
  buttons=tk.Frame(panel,bg=PANEL); buttons.pack()
  for title,action in (('♡  Favourite','fav'),('Review it','review'),('Mehlist it','meh')):
   self.btn(buttons,title,lambda a=action:choose(a)).pack(side='left',padx=5)
  if once:
   status='Not saved' if v not in self.d['videos'] else ('Rented · 30 days' if 'rental_until' in v else 'Saved permanently')
   self.label(panel,status,10,bg=PANEL,fg=MUTED).pack(pady=8)
   extra=tk.Frame(panel,bg=PANEL); extra.pack()
   permanent=self.btn(extra,'Add permanently',lambda:choose('permanent')); permanent.pack(side='left',padx=5)
   rent=self.btn(extra,'Rent for 30 days',lambda:choose('rent')); rent.pack(side='left',padx=5)
   if v in self.d['videos']:
    rent.configure(state='disabled')
    if 'rental_until' not in v:permanent.configure(state='disabled')
  self.btn(panel,'Not now',close).pack(pady=(10,0))
  panel.place(relx=.5,rely=.5,anchor='center'); panel.lift()
 def persist_once(self,v,rental=False):
  if v not in self.d['videos']:
   raw=v.pop('preview_image',None)
   if raw:
    try:store_thumbnail_if_better(v['youtube_id'],raw)
    except Exception:pass
   v.setdefault('id',uid()); v.setdefault('created',now()); v['opened']=now()
   if rental:v['rental_until']=time.time()+30*86400
   self.d['videos'].append(v)
   threading.Thread(target=upgrade_thumbnail,args=(v['youtube_id'],),daemon=True).start()
  if not rental:v.pop('rental_until',None)
  self.save()
 def toggle(self,v,k):
  v[k]=not v.get(k)
  if k=='fav' and v[k]:v.pop('rental_until',None)
  self.save(); self.video(v)
 def delete(self,v):
  if messagebox.askyesno('Delete','Delete video and all its journal entries?'): self.d['videos'].remove(v); self.save(); self.show('Home')
 def del_entry(self,v,e):
  if messagebox.askyesno('Delete','Delete this journal entry?'):v['entries'].remove(e); self.save(); self.video(v)
 def edit(self,v):
  self.clear(); self.btn(self.main,'‹  Back to video',lambda:self.video(v)).pack(anchor='w'); f=self.scroll(); body=tk.Frame(f,bg=BG); body.pack(fill='x',padx=40,pady=20)
  self.label(body,'Edit video metadata',24).pack(anchor='w'); self.hero_thumbnail(body,v,400)
  fields={}
  for key,title in [('title','Video title'),('channel','Channel name'),('duration','Duration'),('description','Description')]:
   cell=tk.Frame(body,bg=PANEL,padx=16,pady=12); cell.pack(fill='x',pady=5); self.label(cell,title,12,bg=PANEL).pack(anchor='w',pady=(0,6))
   if key=='description':
    widget=tk.Text(cell,height=7,wrap='word',bg=RECESS,fg=FG,insertbackground=FG,relief='flat',font=('Segoe UI',11),padx=8,pady=8); widget.insert('1.0',v.get(key,''))
   else:
    widget=tk.Entry(cell,bg=RECESS,fg=FG,insertbackground=FG,relief='flat',font=('Segoe UI',12)); widget.insert(0,v.get(key,''))
   widget.pack(fill='x',ipady=6); fields[key]=widget
   if key=='duration':self.label(cell,'Enter M:SS or H:MM:SS if automatic retrieval is unavailable.',10,bg=PANEL,fg=MUTED).pack(anchor='w',pady=(5,0))
  def save_metadata():
   values={k:(w.get('1.0','end-1c') if k=='description' else w.get()).strip() for k,w in fields.items()}
   if not values['title']: messagebox.showerror('Metadata','Please enter a video title.'); return
   if values['duration'] and not duration_seconds(values['duration']):messagebox.showerror('Metadata','Enter a duration such as 3:25 or 1:03:31.',parent=self.root); return
   if values['duration']:values['duration']=duration_label(values['duration'])
   if values['description']!=v.get('description',''):v['description_manual']=True
   v.update(values); self.save(); self.video(v)
  actions=tk.Frame(body,bg=BG); actions.pack(fill='x',pady=16); save=self.btn(actions,'Save changes',save_metadata); save.configure(bg=BLUE); save.pack(side='right',padx=5); self.btn(actions,'Cancel',lambda:self.video(v)).pack(side='right')
 def rounded_dialog(self,w,parent):
  # Native rounded region on Windows 10/11; no system title bar.
  w.overrideredirect(True)
  w.update_idletasks()
  width,height=w.winfo_width(),w.winfo_height()
  if sys.platform=='win32':
   try:
    import ctypes
    from ctypes import wintypes
    user=ctypes.windll.user32; gdi=ctypes.windll.gdi32
    user.GetParent.argtypes=[wintypes.HWND]; user.GetParent.restype=wintypes.HWND
    gdi.CreateRoundRectRgn.argtypes=[ctypes.c_int]*6; gdi.CreateRoundRectRgn.restype=wintypes.HANDLE
    user.SetWindowRgn.argtypes=[wintypes.HWND,wintypes.HANDLE,wintypes.BOOL]
    gdi.DeleteObject.argtypes=[wintypes.HANDLE]
    hwnd=user.GetParent(w.winfo_id()) or w.winfo_id()
    region=gdi.CreateRoundRectRgn(0,0,width+1,height+1,24,24)
    if region and not user.SetWindowRgn(hwnd,region,True):gdi.DeleteObject(region)
   except Exception:pass
  w.bind('<Escape>',lambda event:w.destroy())
  w.lift(); w.focus_force()
 def dialog_drag(self,widget,w):
  def start(event):w._drag_origin=(event.x_root-w.winfo_x(),event.y_root-w.winfo_y())
  def move(event):
   if hasattr(w,'_drag_origin'):
    x,y=w._drag_origin; w.geometry(f'+{max(0,event.x_root-x)}+{max(0,event.y_root-y)}')
  widget.bind('<Button-1>',start); widget.bind('<B1-Motion>',move)
 def entry(self,v,e=None,on_cancel=None):
  w=tk.Toplevel(self.root); w.title('Edit Review' if e else 'Review'); w.configure(bg=BG); w.transient(self.root); w.overrideredirect(True)
  panel=tk.Frame(w,bg=BG,padx=22,pady=16); panel.pack(fill='both',expand=True)
  heading=tk.Frame(panel,bg=BG); heading.pack(pady=(0,10)); heading.icon=nav_icon('Review',FG); tk.Label(heading,image=heading.icon,bg=BG).pack(side='left',padx=8); self.label(heading,'Edit Review' if e else 'Review',18).pack(side='left')
  def paint_favourite():
   heart=Image.new('RGBA',(144,144)); hd=ImageDraw.Draw(heart); points=[]
   for i in range(181):
    t=2*math.pi*i/180; points.append((72+3.65*16*math.sin(t)**3,65-3.65*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))))
   if v.get('fav'):hd.polygon(points,fill='#d94e70')
   else:hd.line(points,fill='#d94e70',width=9,joint='curve')
   favourite.image=ImageTk.PhotoImage(heart.resize((32,32),Image.Resampling.LANCZOS)); favourite.configure(image=favourite.image)
  def toggle_favourite():
   v['fav']=not v.get('fav')
   if v['fav']:self.persist_once(v)
   self.save(); paint_favourite()
  favourite=tk.Button(panel,bg=BG,activebackground=BG,bd=0,highlightthickness=0,cursor='hand2',command=toggle_favourite)
  favourite.place(x=0,y=0,anchor='nw'); paint_favourite()
  def cancel_review():
   w.destroy()
   if v in self.d['videos']:self.video(v)
   if on_cancel and not v.get('fav'):on_cancel()
  w.protocol('WM_DELETE_WINDOW',cancel_review); w.bind('<Escape>',lambda event:cancel_review())
  self.label(panel,'Current overall rating',10,fg=MUTED).pack(); self.rating_widget(panel,rating(v),16).pack(pady=(0,12)); self.label(panel,'Your rating',12).pack()
  r=tk.StringVar(value=('S+' if e['rating']>5 else f"{e['rating']:g}") if e else '')
  stars=tk.Canvas(panel,width=320,height=80,bg=BG,highlightthickness=0,cursor='hand2',takefocus=True); stars.pack(pady=4)
  score=self.label(panel,'',14,fg=GOLD); score.pack()
  animation={'job':None,'frame':0}
  def paint():
   value=5.5 if r.get()=='S+' else float(r.get() or 0); stars.delete('all')
   for i in range(5):
    cx=24+i*48; cy=40; scale=1+0.18*math.sin(math.pi*animation['frame']/12) if value>5 and animation['frame'] else 1; pts=[(cx+math.sin(j*math.pi/5)*(20 if j%2==0 else 9)*scale,cy-math.cos(j*math.pi/5)*(20 if j%2==0 else 9)*scale) for j in range(10)]
    color='#d67c85' if value>5 else GOLD; fill=max(0,min(1,value-i)); flat=[a for pt in pts for a in pt]
    if fill==1: stars.create_polygon(*flat,fill=color,outline='#982f43' if value>5 else color,width=2)
    else:
     if fill:
      # Clip the star polygon against its vertical centre for half ratings.
      clipped=[]
      for p1,p2 in zip(pts,pts[1:]+pts[:1]):
       if p1[0]<=cx: clipped.append(p1)
       if (p1[0]<=cx)!=(p2[0]<=cx): clipped.append((cx,p1[1]+(p2[1]-p1[1])*(cx-p1[0])/(p2[0]-p1[0])))
      stars.create_polygon(*[a for pt in clipped for a in pt],fill=color,outline='')
     stars.create_polygon(*flat,fill='',outline=color if fill else MUTED,width=2)
   score.configure(text='S+' if value>5 else f'{value:g} / 5' if value else 'Unrated',fg=RED if value>5 else GOLD if value else MUTED)
   stars.create_text(280,40,text='S+',font=('Segoe UI',17,'bold'),fill=RED if value>5 else MUTED)
   if value>5 and animation['frame']:
    t=animation['frame']/12
    for j in range(24):
     angle=j*2*math.pi/24; cx=120+math.cos(angle)*(35+105*t); cy=40+math.sin(angle)*(12+24*t); size=max(1,5*(1-t)); color=('#ffd77e','#fff2c7','#dc143c')[j%3]
     stars.create_polygon(cx-size,cy,cx,cy-size*1.7,cx+size,cy,cx,cy+size*1.7,fill=color,outline='')
  def tick():
   animation['job']=None
   if not stars.winfo_exists():return
   animation['frame']+=1
   if animation['frame']>=12:animation['frame']=0; paint(); return
   paint(); animation['job']=stars.after(35,tick)
  def select_rating(value):
   new='S+' if value>5 else f'{value:g}'
   if new==r.get():return
   if animation['job'] is not None:stars.after_cancel(animation['job']); animation['job']=None
   animation['frame']=1 if new=='S+' else 0
   r.set(new); paint()
   if animation['frame']:animation['job']=stars.after(35,tick)
  def choose(event):
   stars.focus_set(); select_rating(5.5 if event.x>=240 else max(.5,min(5,math.ceil(event.x/24)/2)))
  def keyrating(event):
   value=5.5 if r.get()=='S+' else float(r.get() or 0); select_rating(max(.5,min(5.5,value+(.5 if event.keysym=='Right' else -.5)))); return 'break'
  def cleanup(event):
   if animation['job'] is not None:stars.after_cancel(animation['job']); animation['job']=None
  stars.bind('<Button-1>',choose); stars.bind('<B1-Motion>',choose); stars.bind('<ButtonRelease-1>',choose); stars.bind('<Left>',keyrating); stars.bind('<Right>',keyrating); stars.bind('<Destroy>',cleanup)
  self.label(panel,'Drag beyond the fifth star for S+',10,fg=MUTED).pack(pady=(3,12)); paint()
  def field(title,height,value):
   self.label(panel,title,11).pack(anchor='w',pady=(6,4)); widget=tk.Text(panel,width=58,height=height,wrap='word',bg=RECESS,fg=FG,insertbackground=FG,selectbackground=ACTIVE,selectforeground=FG,relief='flat',highlightthickness=1,highlightbackground=EDGE,highlightcolor=BLUE,font=('Segoe UI',11),padx=10,pady=8,undo=True); widget.pack(fill='both',expand=True); widget.insert('1.0',value); return widget
  q=field('Quick note (optional, max 120 characters)',3,e['quick'] if e else ''); status=self.label(panel,'',10,fg=MUTED); status.pack(anchor='e',pady=(3,4)); d=field('Detailed note (optional)',8,e.get('detail','') if e else '')
  def check(event=None):
   text=q.get('1.0','end-1c'); status.config(text=f'{len(text)}/120 characters')
  q.bind('<KeyRelease>',check); check()
  def save():
   text=q.get('1.0','end-1c').strip(); val=r.get()
   if not val:messagebox.showerror('Review','Select a rating.'); return
   if len(text)>120:messagebox.showerror('Review','Quick note must be 120 characters or fewer.'); return
   item={'id':e['id'] if e else uid(),'created':e['created'] if e else now(),'rating':5.5 if val=='S+' else float(val),'quick':text,'detail':d.get('1.0','end-1c'),'modified':now()}
   if item['rating']<=2.5 and not self.d['settings'].get('blacklist_warning_seen',False):
    warning=tk.Toplevel(w); warning.title('Blacklist warning'); warning.configure(bg=BG); warning.transient(w); warning.resizable(False,False); warning.overrideredirect(True)
    body=tk.Frame(warning,bg=BG,padx=22,pady=18); body.pack(fill='both',expand=True)
    # Approved illustration, recoloured to the active skin.
    mask=Image.open(BASE/'blacklist_art.png').convert('L').resize((440,198),Image.Resampling.LANCZOS)
    art=Image.composite(Image.new('RGB',mask.size,FG),Image.new('RGB',mask.size,BG),mask)
    body.art=ImageTk.PhotoImage(art); tk.Label(body,image=body.art,bg=BG,bd=0).pack(pady=(0,12))
    self.label(body,'Blacklist warning',18).pack(anchor='w',pady=(0,12))
    self.label(body,'A rating of 2.5 stars or below will blacklist this video if its overall rating is 2.5 or below.\n\nBlacklisted videos are removed from Library and normal Home suggestions, and are only listed in the Blacklist tab. They may appear in an optional Redemption reminder. Your video and journal entries are preserved.\n\nContinue saving this rating?',11,wraplength=440,justify='left').pack(anchor='w')
    hide=tk.BooleanVar(master=warning,value=False); accepted=tk.BooleanVar(master=w,value=False)
    tk.Checkbutton(body,text="Don't show this message again (resettable in Settings)",variable=hide,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w',pady=12)
    buttons=tk.Frame(body,bg=BG); buttons.pack(fill='x')
    def confirm():
     accepted.set(True); warning.destroy()
    self.btn(buttons,'Cancel',warning.destroy).pack(side='left')
    blacklist_button=tk.Button(buttons,text="I don't care, Blacklist!",command=confirm,bg='#922b3e',fg='#ffffff',activebackground='#711b2d',activeforeground='#ffffff',font=('Segoe UI',11,'bold'),relief='flat',padx=16,pady=9,cursor='hand2',highlightthickness=0)
    blacklist_button.bind('<Enter>',lambda event:blacklist_button.configure(bg='#b23950'))
    blacklist_button.bind('<Leave>',lambda event:blacklist_button.configure(bg='#922b3e'))
    blacklist_button.pack(side='right')
    warning.protocol('WM_DELETE_WINDOW',warning.destroy); warning.bind('<Escape>',lambda event:warning.destroy()); warning.update_idletasks(); warning.geometry('+%d+%d'%(max(0,w.winfo_rootx()+(w.winfo_width()-warning.winfo_reqwidth())//2),max(0,w.winfo_rooty()+(w.winfo_height()-warning.winfo_reqheight())//2)))
    self.rounded_dialog(warning,w)
    self.dialog_drag(body,warning)
    previous_grab=w.grab_current(); warning.grab_set(); warning.focus_set(); w.wait_window(warning)
    if previous_grab is not None and previous_grab.winfo_exists():previous_grab.grab_set()
    if not accepted.get():return
    self.d['settings']['blacklist_warning_seen']=hide.get()
   if v not in self.d['videos']:self.persist_once(v)
   if e:v['entries'][v['entries'].index(e)]=item
   else:v['entries'].append(item)
   v.pop('rental_until',None)
   # A saved rating starts a fresh Home cooldown, independent of exposure count.
   self.d.setdefault('home_exposures',{})[v['id']]={'count':0,'until':time.time()+86400*int(self.d['settings'].get('home_cooldown_days',30))}
   self.save(); w.destroy(); self.video(v)
  actions=tk.Frame(panel,bg=BG); actions.pack(fill='x',pady=(14,0)); self.btn(actions,'Cancel',cancel_review).pack(side='left'); self.btn(actions,'✓  Save Rating',save).pack(side='right'); w.update_idletasks(); w.minsize(w.winfo_reqwidth(),w.winfo_reqheight()); w.geometry('+%d+%d'%(max(0,self.root.winfo_rootx()+(self.root.winfo_width()-w.winfo_reqwidth())//2),max(0,self.root.winfo_rooty()+(self.root.winfo_height()-w.winfo_reqheight())//2)))
  self.rounded_dialog(w,self.root); self.dialog_drag(heading,w); w.grab_set()
 def quotes(self):
  self.btn(self.main,'Add quote',lambda:self.edit_quote()).pack(anchor='w'); f=self.scroll()
  for i,q in enumerate(self.d['quotes']):
   row=tk.Frame(f,bg=BG); row.pack(fill='x',pady=3)
   self.btn(row,'Delete',lambda i=i:self.remove_quote(i)).pack(side='right')
   self.btn(row,'Edit',lambda i=i:self.edit_quote(i)).pack(side='right',padx=5)
   self.label(row,quote_display(q),11,wraplength=800).pack(side='left')
 def edit_quote(self,i=None):
  old=self.d['quotes'][i] if i is not None else None
  text,author=quote_parts(old) if old is not None else ('','')
  title='Edit quote' if old is not None else 'Add quote'
  text=simpledialog.askstring(title,'What is the quote? Include punctuation.',initialvalue=text,parent=self.root)
  if text is None or not text.strip():return
  author=simpledialog.askstring(title,'Who said the quote?',initialvalue=author,parent=self.root)
  if author is None:return
  text=text.strip()
  if len(text)>=2 and (text[0],text[-1]) in [('"','"'),('“','”')]:text=text[1:-1].strip()
  if not text:return
  item={'id':old.get('id',uid()) if isinstance(old,dict) else uid(),'text':text,'author':author.strip()}
  if i is None:
   self.d['quotes'].append(item); self.quote_order.insert(random.randrange(len(self.quote_order)+1),item)
  else:
   self.d['quotes'][i]=item
   self.quote_order=[item if q==old else q for q in self.quote_order]
   if self.quote_current==old:self.quote_current=item
  self.save(); self.show('Quotes')
 def remove_quote(self,i):
  old=self.d['quotes'].pop(i); self.quote_order=[q for q in self.quote_order if q!=old]
  if self.quote_current==old:self.quote_current=None
  self.save(); self.show('Quotes')
 def playlists(self):
  self.icon_btn(self.main,'Add New Video',self.playlist_editor,'Create playlist').pack(anchor='w',pady=8)
  for p in self.d['playlists']:
   row=tk.Frame(self.main,bg=BG); row.pack(fill='x',pady=4)
   button=self.btn(row,p['name'],lambda p=p:self.show('Playlist: '+p['name'])); button.image=nav_icon(p.get('icon','Playlists'),FG); button.configure(image=button.image,compound='left'); button.pack(side='left')
   self.label(row,f"{len(p['videos'])} videos",10,fg=MUTED).pack(side='left',padx=10)
   self.btn(row,'Edit',lambda p=p:self.playlist_editor(p)).pack(side='right')
 def playlist_editor(self,playlist=None,initial=None):
  w=tk.Toplevel(self.root); w.withdraw(); w.transient(self.root); w.configure(bg=BG); w.overrideredirect(True)
  width=min(940,self.root.winfo_screenwidth()-60); height=min(740,self.root.winfo_screenheight()-80)
  w.geometry(f'{width}x{height}+{max(0,self.root.winfo_rootx()+(self.root.winfo_width()-width)//2)}+{max(0,self.root.winfo_rooty()+(self.root.winfo_height()-height)//2)}')
  panel=tk.Frame(w,bg=BG,padx=24,pady=18); panel.pack(fill='both',expand=True)
  heading=self.label(panel,'Edit playlist' if playlist else 'Create playlist',20); heading.pack(pady=(0,12)); self.dialog_drag(heading,w)
  self.label(panel,'Playlist name',11).pack(anchor='w'); name=tk.StringVar(value=playlist['name'] if playlist else '')
  entry=tk.Entry(panel,textvariable=name,bg=PANEL,fg=FG,insertbackground=FG,relief='flat',font=('Segoe UI',13)); entry.pack(fill='x',ipady=9,pady=(4,10))
  self.label(panel,'Choose an icon',11).pack(anchor='w'); selected=tk.StringVar(value=playlist.get('icon','Playlists') if playlist else 'Playlists')
  icons=('Playlists','Home','Discover','Library','Favourites','Creators','Top rated','Watch later','Recently added','Quotes','Personal notes','Skins','Music/Sound','SafeTube Search','Book','Film','Game','Globe','Sun','Moon','Cloud','Mountain','Leaf','Flower','Coffee','Camera','Headphones','Pencil','Lightbulb','Gift','Flag','Diamond','Bolt','Anchor','Compass','Rocket','Planet','Eye','Key','Lock','Food')
  grid=tk.Frame(panel,bg=BG); grid.pack(anchor='w',pady=5); buttons={}
  def choose(icon):
   selected.set(icon)
   for k,button in buttons.items():button.configure(highlightbackground=LINK if k==icon else BG)
  for i,icon in enumerate(icons):
   button=self.icon_btn(grid,icon,lambda icon=icon:choose(icon),icon); button.configure(highlightthickness=2); button.grid(row=i//16,column=i%16,padx=1,pady=1); buttons[icon]=button
  choose(selected.get())
  lookup={v['id']:v for v in self.d['videos']}; order=[i for i in (playlist['videos'] if playlist else ([initial['id']] if initial else [])) if i in lookup]
  if initial and initial['id'] not in order:order.append(initial['id'])
  body=tk.Frame(panel,bg=BG); body.pack(fill='both',expand=True,pady=8)
  left=tk.Frame(body,bg=BG); right=tk.Frame(body,bg=BG); left.pack(side='left',fill='both',expand=True,padx=(0,8)); right.pack(side='left',fill='both',expand=True,padx=(8,0))
  self.label(left,'Library',13).pack(anchor='w'); self.label(right,'Playlist order · Drag to reorder',13).pack(anchor='w')
  query=tk.StringVar(); search=tk.Entry(left,textvariable=query,bg=PANEL,fg=FG,insertbackground=FG,relief='flat'); search.pack(fill='x',ipady=5,pady=4)
  def listing(parent):
   frame=tk.Frame(parent,bg=BG); frame.pack(fill='both',expand=True); box=tk.Listbox(frame,bg=PANEL,fg=FG,selectbackground=SELECT,selectforeground=FG,relief='flat',highlightthickness=0,font=('Segoe UI',11),exportselection=False,width=30); bar=DarkScrollbar(frame,command=box.yview); bar.pack(side='right',fill='y'); box.configure(yscrollcommand=bar.set); box.pack(fill='both',expand=True); return box
  available=listing(left); chosen=listing(right); ids=[]
  def refresh(*args):
   ids[:]=[v['id'] for v in sorted(lookup.values(),key=lambda v:v['title'].casefold()) if v['id'] not in order and not v.get('meh') and not 0<rating(v)<=2.5 and query.get().casefold() in v['title'].casefold()]; available.delete(0,'end'); chosen.delete(0,'end')
   for i in ids:available.insert('end',lookup[i]['title'])
   for n,i in enumerate(order,1):chosen.insert('end',f'{n:02d}   {lookup[i]["title"]}')
  def add(event=None):
   if available.curselection():order.append(ids[available.curselection()[0]]); refresh()
  def remove():
   if chosen.curselection():order.pop(chosen.curselection()[0]); refresh()
  drag=[None]
  def start(e):drag[0]=chosen.nearest(e.y) if order else None
  def move(e):
   if drag[0] is None:return
   if e.y<0:chosen.yview_scroll(-1,'units')
   elif e.y>chosen.winfo_height():chosen.yview_scroll(1,'units')
   j=chosen.nearest(e.y); i=drag[0]
   if j!=i:
    top=chosen.yview()[0]; order.insert(j,order.pop(i)); refresh(); chosen.yview_moveto(top); chosen.selection_set(j); drag[0]=j
   return 'break'
  chosen.bind('<Button-1>',start); chosen.bind('<B1-Motion>',move); chosen.bind('<ButtonRelease-1>',lambda e:drag.__setitem__(0,None)); available.bind('<Double-Button-1>',add)
  self.btn(left,'+ Add selected video',add).pack(anchor='w',pady=5); self.btn(right,'Remove selected video',remove).pack(anchor='w',pady=5); query.trace_add('write',refresh); refresh()
  footer=tk.Frame(panel,bg=BG); footer.pack(fill='x'); self.btn(footer,'Cancel',w.destroy).pack(side='left')
  def save():
   n=name.get().strip()
   if not n or any(p is not playlist and p['name'].casefold()==n.casefold() for p in self.d['playlists']):messagebox.showwarning('Playlist','Enter a unique playlist name.',parent=w); return
   p=playlist if playlist is not None else {'id':uid()}; p.update(name=n,icon=selected.get(),videos=list(order))
   if playlist is None:self.d['playlists'].append(p)
   for v in self.d['videos']:
    if v['id'] in order:v.pop('rental_until',None)
   self.save(); w.destroy(); self.show('Playlist: '+n)
  self.btn(footer,'✓ Save playlist',save).pack(side='right'); w.deiconify(); self.rounded_dialog(w,self.root); w.grab_set(); entry.focus_set()
 def add_playlist(self,v):
  w=tk.Toplevel(self.root); w.transient(self.root); w.configure(bg=BG); w.title('Add to playlist')
  self.label(w,'Add to playlist',16).pack(padx=24,pady=12)
  def pick(p):
   w.destroy(); self.playlist_editor(p,initial=v)
  for p in self.d['playlists']:self.btn(w,p['name'],lambda p=p:pick(p)).pack(fill='x',padx=20,pady=3)
  self.btn(w,'+ New playlist',lambda:(w.destroy(),self.playlist_editor(initial=v))).pack(padx=20,pady=12)
  w.grab_set()
 def upgrade_library_thumbnails(self):
  if getattr(self,'thumbnail_upgrade_running',False): return
  ids=list(dict.fromkeys(v['youtube_id'] for v in self.d['videos']))
  if not ids: self.import_toast('No videos to upgrade'); return
  self.thumbnail_upgrade_running=True
  progress=[0,0,False]
  def work():
   try:
    for x in ids:
     try: progress[1]+=int(upgrade_thumbnail(x))
     except Exception: pass
     progress[0]+=1
   finally: progress[2]=True
  w=tk.Toplevel(self.root); w.title('Upgrade thumbnails'); w.configure(bg=BG); w.transient(self.root)
  label=self.label(w,'Checking thumbnails…'); label.pack(padx=24,pady=16)
  bar=ttk.Progressbar(w,maximum=len(ids),length=300); bar.pack(padx=24,pady=(0,16))
  def poll():
   if w.winfo_exists():
    label.configure(text=f'Checked {progress[0]} of {len(ids)} videos'); bar.configure(value=progress[0])
   if progress[2]:
    self.thumbnail_upgrade_running=False; self.thumb_cache.clear()
    if w.winfo_exists(): w.destroy()
    self.import_toast(f'Thumbnails upgraded: {progress[1]} of {len(ids)}')
   else: self.root.after(150,poll)
  threading.Thread(target=work,daemon=True).start(); poll()
 def update_preferences(self,panel):
  st=self.d['settings']; enabled=tk.BooleanVar(value=st.get('auto_updates',False))
  def change():
   st['auto_updates']=enabled.get(); self.save()
  tk.Checkbutton(panel,text='Automatically download and install updates',variable=enabled,command=change,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w')
  prereleases=tk.BooleanVar(value=st.get('include_prereleases',False))
  def channel_change():
   st['include_prereleases']=prereleases.get()
   if prereleases.get():st['auto_updates']=False; enabled.set(False)
   st.pop('dismissed_update_version',None); self.save(); self.dismiss_update_notice(); self.update_offer=None
   def check():
    if self.update_busy:self.root.after(500,check)
    else:self.check_updates(True)
   check()
  tk.Checkbutton(panel,text='Include experimental prereleases (ask before installing)',variable=prereleases,command=channel_change,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w')
  self.btn(panel,'Show automatic updates welcome message',lambda:self.update_prompt(enabled)).pack(anchor='w',pady=5)
 def update_startup(self):
  if not self.d['settings'].get('hide_update_prompt',False): self.update_prompt()
  else: self.check_updates(True)
  self.root.after(300000,self.background_update_check)
 def background_update_check(self):
  if not self.update_busy:self.check_updates(True)
  self.root.after(300000,self.background_update_check)
 def sync_update_notice_visibility(self):
  b=getattr(self,'update_notice',None)
  if b is None or not b.winfo_exists():return
  if self.view=='Updates':b.place_forget()
  else:b.place(relx=.5,rely=1,y=-36,anchor='s'); b.lift()
 def dismiss_update_notice(self):
  b=getattr(self,'update_notice',None)
  if b is not None: b.destroy(); self.update_notice=None
 def show_update_notice(self,m):
  if self.d['settings'].get('dismissed_update_version')==m['version']:return
  if getattr(self,'update_notice',None) is not None:
   if getattr(self,'notice_version',None)==m['version']:return
   self.dismiss_update_notice()
  self.notice_version=m['version']
  b=tk.Frame(self.root,bg=PANEL,highlightthickness=1,highlightbackground=EDGE,padx=24,pady=12); self.update_notice=b
  self.label(b,'New update available!',16,bg=PANEL).pack()
  self.label(b,'SafeTube '+m['version']+(' (experimental prerelease)' if m.get('prerelease') else '')+' is now available. Would you like to update now?',11,bg=PANEL,wraplength=420,justify='center').pack(pady=8)
  buttons=tk.Frame(b,bg=PANEL); buttons.pack()
  def no():
   self.d['settings']['dismissed_update_version']=m['version']; self.save(); self.dismiss_update_notice()
  def yes():
   if not self.update_busy: self.install_update()
  self.btn(buttons,'Yes',yes).pack(side='left',padx=8); self.btn(buttons,'No',no).pack(side='left',padx=8)
  self.label(b,'SafeTube will automatically restart.',9,bg=PANEL,fg=MUTED).pack(pady=(8,0))
  def slide(i=0):
   if getattr(self,'update_notice',None) is not b:return
   if self.view=='Updates':b.place_forget(); return
   b.place(relx=.5,rely=1,y=-36+max(0,100-i*12),anchor='s'); b.lift()
   if i<9:self.root.after(20,lambda:slide(i+1))
  slide()
 def update_prompt(self,variable=None):
  st=self.d['settings']; w=tk.Toplevel(self.root); w.title('Welcome to SafeTube updates'); w.configure(bg=PANEL); w.transient(self.root); w.resizable(False,False)
  self.label(w,'Keep your SafeTube up to date',22,bg=PANEL).pack(padx=30,pady=(24,12))
  self.label(w,'Would you like SafeTube to automatically download and install new updates?\n\nYour library and preferences stay safe. Updates require an automatic restart.\n\nYou can change your choice at any time in Settings and show this message again there.',12,bg=PANEL,wraplength=460,justify='center').pack(padx=28,pady=10)
  hide=tk.BooleanVar(value=st.get('hide_update_prompt',False)); tk.Checkbutton(w,text='Never show this message again',variable=hide,bg=PANEL,fg=FG,selectcolor=BG,activebackground=PANEL,activeforeground=FG).pack(pady=10)
  def choose(value):
   st['auto_updates']=value; st['hide_update_prompt']=hide.get(); self.save()
   if variable is not None: variable.set(value)
   w.destroy()
   self.check_updates(True)
  buttons=tk.Frame(w,bg=PANEL); buttons.pack(pady=(5,24)); self.btn(buttons,'Yes, please',lambda:choose(True)).pack(side='left',padx=8); self.btn(buttons,'No, thanks',lambda:choose(False)).pack(side='left',padx=8)
  w.protocol('WM_DELETE_WINDOW',lambda:w.destroy()); w.update_idletasks(); w.geometry('+%d+%d'%(max(0,self.root.winfo_rootx()+(self.root.winfo_width()-w.winfo_width())//2),max(0,self.root.winfo_rooty()+(self.root.winfo_height()-w.winfo_height())//2))); w.grab_set(); w.focus_set()
 def updates_page(self):
  panel=tk.Frame(self.main,bg=PANEL,highlightthickness=1,highlightbackground=EDGE,padx=24,pady=12); panel.pack(anchor='nw',pady=18)
  self.label(panel,'SafeTube updates',16,bg=PANEL).pack()
  self.label(panel,'Installed version: '+VERSION,10,bg=PANEL,fg=MUTED).pack(pady=(6,0))
  self.update_label=self.label(panel,self.update_status,11,bg=PANEL,wraplength=360,justify='center'); self.update_label.pack(pady=8)
  self.update_bar=tk.Canvas(panel,width=360,height=8,bg=RECESS,highlightthickness=0); self.update_bar.pack(pady=4)
  self.update_bar.bind('<Configure>',lambda e:self.paint_update_progress())
  self.update_actions=tk.Frame(panel,bg=PANEL); self.update_actions.pack(pady=(8,0))
  self.update_action_mode=None; self.refresh_update_actions()
  self.update_preferences(self.main)
 def refresh_update_actions(self):
  if self.view!='Updates' or not hasattr(self,'update_actions') or not self.update_actions.winfo_exists():return
  m=self.update_offer
  mode='busy' if self.update_busy else ('offer' if m and self.update_status.startswith('Version ') and self.d['settings'].get('dismissed_update_version')!=m['version'] else 'check')
  if mode==self.update_action_mode:return
  self.update_action_mode=mode; actions=self.update_actions
  for child in actions.winfo_children():child.destroy()
  if mode=='offer':
   buttons=tk.Frame(actions,bg=PANEL); buttons.pack()
   def no():
    self.d['settings']['dismissed_update_version']=m['version']; self.save(); self.dismiss_update_notice(); self.update_message('Update postponed.'); self.refresh_update_actions()
   self.btn(buttons,'Yes',self.install_update).pack(side='left',padx=8)
   self.btn(buttons,'No',no).pack(side='left',padx=8)
   self.label(actions,'SafeTube will automatically restart.',9,bg=PANEL,fg=MUTED).pack(pady=(8,0))
  elif mode=='check':
   def check():
    self.d['settings'].pop('dismissed_update_version',None); self.save(); self.check_updates(False)
   self.btn(actions,'Check for updates',check).pack()
 def paint_update_progress(self):
  if self.view!='Updates' or not hasattr(self,'update_bar') or not self.update_bar.winfo_exists():return
  c=self.update_bar; c.delete('all'); w=c.winfo_width(); h=8
  progress=getattr(self,'update_progress',None)
  if self.update_busy and progress is None:
   x=(time.monotonic()*120)%(w+60)-60; c.create_rectangle(max(0,x),0,min(w,x+60),h,fill='#168de2',outline='')
  elif progress is not None:c.create_rectangle(0,0,w*progress,h,fill='#168de2',outline='')
 def update_message(self,msg):
  self.update_status=msg
  if self.view=='Updates' and hasattr(self,'update_label') and self.update_label.winfo_exists(): self.update_label.configure(text=msg)
 def check_updates(self,automatic=False):
  if self.update_busy:return
  self.update_busy=True; self.update_progress=None; self.update_message('Checking for updates…')
  def work():
   try:
    try:
     req=urllib.request.Request('https://api.github.com/repos/indramontesmx/SafeTube-Updates/contents/latest.json?ref=main',headers={'User-Agent':'SafeTube/'+VERSION,'Accept':'application/vnd.github.raw+json','Cache-Control':'no-cache, max-age=0'})
     with urllib.request.urlopen(req,timeout=10) as r: m=json.loads(r.read(65536))
    except Exception:
     req=urllib.request.Request(UPDATE_ROOT+'latest.json?ts='+str(time.time_ns()),headers={'User-Agent':'SafeTube/'+VERSION,'Cache-Control':'no-cache'})
     with urllib.request.urlopen(req,timeout=15) as r: m=json.loads(r.read(65536))
    version=m['version']; assert re.fullmatch(r'\d+\.\d+\.\d+',version); assert re.fullmatch(r'[a-f0-9]{64}',m['sha256'])
    self.update_queue.put(('checked',(m,automatic)))
   except urllib.error.HTTPError as e:self.update_queue.put(('error','No update has been published yet.' if e.code==404 else 'Could not check for updates. Please try again.'))
   except Exception as e:self.update_queue.put(('error','Could not check for updates: '+str(e)))
  threading.Thread(target=work,daemon=True).start()
 def update_poll(self):
  try:
   while True:
    kind,value=self.update_queue.get_nowait()
    if kind=='progress':self.update_progress=value; continue
    if kind=='phase':self.update_message(value); continue
    self.update_busy=False
    if kind=='error':
     self.update_message(value)
     b=getattr(self,'update_notice',None)
     if b is not None and b.winfo_exists() and hasattr(self,'update_popup_label') and self.update_popup_label.winfo_exists():
      self.update_popup_label.configure(text=value)
      self.btn(b,'Close',self.dismiss_update_notice).pack(pady=6)
    elif kind=='checked':
     m,automatic=value
     if tuple(map(int,m['version'].split('.')))<=tuple(map(int,VERSION.split('.'))):self.update_offer=None; self.update_message('You’re up to date! SafeTube '+VERSION+' is the latest version.')
     else:
      self.update_offer=m; self.update_message('Version '+m['version']+' is available.\n'+str(m.get('notes','')))
      if m.get('prerelease') and not self.d['settings'].get('include_prereleases',False):
       self.update_offer=None; self.dismiss_update_notice(); self.update_message('No eligible stable update is available.'); continue
      if automatic and self.d['settings'].get('auto_updates',False) and not self.d['settings'].get('include_prereleases',False):self.install_update()
      else:self.show_update_notice(m)
    elif kind=='downloaded':
     self.update_progress=1; self.update_message('Installing update and restarting…')
     self.paint_update_popup(); self.root.update_idletasks()
     self.apply_update(value)
  except queue.Empty:pass
  if self.view=='Updates' and hasattr(self,'update_label') and self.update_label.winfo_exists():
   if self.update_busy and self.update_status.startswith('Checking'):self.update_label.configure(text='Checking for updates'+'.'*(1+int(time.monotonic()*3)%3))
   elif self.update_busy and self.update_progress is not None:self.update_label.configure(text=self.update_status+'  '+str(int(self.update_progress*100))+'%')
   self.paint_update_progress()
   self.refresh_update_actions()
  self.paint_update_popup()
  self.root.after(100,self.update_poll)
 def paint_update_popup(self):
  c=getattr(self,'update_popup_bar',None); label=getattr(self,'update_popup_label',None)
  if c is None or not c.winfo_exists() or label is None or not label.winfo_exists():return
  c.delete('all'); w=max(1,c.winfo_width()); p=self.update_progress
  if p is None:
   if self.update_busy:
    x=(time.monotonic()*120)%(w+60)-60; c.create_rectangle(max(0,x),0,min(w,x+60),8,fill='#168de2',outline='')
  else:c.create_rectangle(0,0,w*max(0,min(1,p)),8,fill='#168de2',outline='')
  label.configure(text=self.update_status+('  '+str(int(p*100))+'%' if p is not None and self.update_status.startswith('Downloading') else ''))
 def read_update_download(self,r,limit):
  total=int(r.headers.get('Content-Length') or 0); data=bytearray()
  if total>limit:raise ValueError('Update exceeds size limit')
  while True:
   chunk=r.read(262144)
   if not chunk:break
   data.extend(chunk)
   if len(data)>limit:raise ValueError('Update exceeds size limit')
   if total:self.update_queue.put(('progress',min(1,len(data)/total)))
  if total and len(data)!=total:raise ValueError('Incomplete update download')
  self.update_queue.put(('progress',1))
  self.update_queue.put(('phase','Verifying update…'))
  return bytes(data)
 def install_update(self):
  if self.update_busy:return
  if not self.update_offer:self.update_message('Check for an available update first.'); return
  if getattr(sys,'frozen',False):self.update_message('Automatic updates require the Python launcher installation.'); return
  m=self.update_offer; self.update_busy=True; self.update_progress=None
  b=getattr(self,'update_notice',None)
  if b is None or not b.winfo_exists():
   b=tk.Frame(self.root,bg=PANEL,highlightthickness=1,highlightbackground=EDGE,padx=24,pady=12); self.update_notice=b
  for child in b.winfo_children():child.destroy()
  self.label(b,'Updating SafeTube to '+m['version'],16,bg=PANEL).pack()
  self.update_popup_label=self.label(b,'Downloading update…',11,bg=PANEL,wraplength=420,justify='center'); self.update_popup_label.pack(pady=8)
  self.update_popup_bar=tk.Canvas(b,width=360,height=8,bg=RECESS,highlightthickness=0); self.update_popup_bar.pack(pady=4)
  self.label(b,'SafeTube will restart automatically.',9,bg=PANEL,fg=MUTED).pack(pady=(8,0))
  self.sync_update_notice_visibility()
  self.update_message('Downloading update… SafeTube will restart automatically.')
  def work():
   try:
    with urllib.request.urlopen(UPDATE_ROOT+'versions/'+m['version']+'/SafeTube.py',timeout=30) as r: data=self.read_update_download(r,4000000)
    if hashlib.sha256(data).hexdigest()!=m['sha256']:raise ValueError('Update checksum mismatch')
    compile(data,'SafeTube.py','exec')
    self.update_queue.put(('downloaded',(m,data)))
   except Exception as e:self.update_queue.put(('error','Update failed: '+str(e)))
  threading.Thread(target=work,daemon=True).start()
 def apply_update(self,value):
  m,data=value; target=BASE/'SafeTube.py'; backup=BASE/'SafeTube.py.previous'; staged=BASE/'SafeTube.py.pending'
  try:
   self.save(); shutil.copy2(target,backup); staged.write_bytes(data); os.replace(staged,target)
   try: subprocess.Popen([sys.executable,str(target)],cwd=str(BASE))
   except Exception: os.replace(backup,target); raise
  except Exception as e:self.update_message('Installation failed: '+str(e)); return
  self.close()
 def settings(self):
  self.clear(); self.label(self.main,'Settings',22).pack(anchor='w'); panel=self.scroll(); self.btn(panel,'Menu music settings',self.music.open).pack(anchor='w',pady=5); st=self.d['settings']; fields={}
  self.label(panel,'Automatic updates',12).pack(anchor='w',pady=(10,0))
  self.update_preferences(panel)
  self.label(panel,'Clock format',12).pack(anchor='w',pady=(10,0))
  clock_format=tk.StringVar(value=st.get('clock_format','24-hour'))
  ttk.Combobox(panel,textvariable=clock_format,values=['24-hour','12-hour (AM/PM)'],state='readonly',width=24).pack(anchor='w')
  self.label(panel,'Sidebar font',12).pack(anchor='w',pady=(10,0))
  families=sorted(set(tkfont.families(self.root))|{'Segoe UI'},key=str.casefold)
  sidebar_family=tk.StringVar(value=self.sidebar_font()[0])
  ttk.Combobox(panel,textvariable=sidebar_family,values=families,state='readonly',width=40).pack(anchor='w')
  preview=self.label(panel,'Home   Discover   Library   Favourites',12)
  preview.pack(anchor='w',pady=5)
  def preview_font(*args):preview.configure(font=(sidebar_family.get(),12,'bold'))
  sidebar_family.trace_add('write',preview_font); preview_font()
  self.btn(panel,'Reset sidebar font',lambda:sidebar_family.set('Segoe UI')).pack(anchor='w')
  self.label(panel,'Install TTF or OTF fonts in Windows, then restart SafeTube to refresh the list.',10,fg=MUTED,wraplength=600,justify='left').pack(anchor='w')
  self.label(panel,'YouTube Data API key (required for external search)',12).pack(anchor='w',pady=(10,0))
  api_key=tk.StringVar(value=read_api_key()); ttk.Entry(panel,textvariable=api_key,width=55,show='*').pack(anchor='w')
  self.btn(panel,'Open Google Cloud Console',lambda:webbrowser.open('https://console.cloud.google.com/apis/library/youtube.googleapis.com')).pack(anchor='w',pady=4)
  self.label(panel,'Enable YouTube Data API v3 and create an API key. Saved locally, outside library exports.',10,fg=MUTED,wraplength=600,justify='left').pack(anchor='w')
  self.label(panel,'Home rotation: appearances before cooldown (1–9999)').pack(anchor='w',pady=(10,0))
  opportunities=tk.StringVar(value=str(st.get('home_opportunities',3))); ttk.Entry(panel,textvariable=opportunities,width=12).pack(anchor='w')
  self.label(panel,'Home rotation: cooldown days (1–9999)').pack(anchor='w')
  cooldown=tk.StringVar(value=str(st.get('home_cooldown_days',30))); ttk.Entry(panel,textvariable=cooldown,width=12).pack(anchor='w')
  self.label(panel,'Count once per shuffle or launch; saving a rating also starts cooldown.',10,fg=MUTED).pack(anchor='w')
  self.label(panel,'Display mode (F11: fullscreen, Esc: windowed)').pack(anchor='w'); display=tk.StringVar(value=st.get('display_mode','Windowed')); ttk.Combobox(panel,textvariable=display,values=['Windowed','Maximised','Borderless window','Fullscreen'],state='readonly').pack(anchor='w')
  startup_fullscreen=tk.BooleanVar(value=st.get('startup_fullscreen',False)); tk.Checkbutton(panel,text='Always launch SafeTube in fullscreen',variable=startup_fullscreen,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w',pady=(3,6))
  gloss=tk.BooleanVar(value=st.get('thumbnail_gloss',True))
  tk.Checkbutton(panel,text='Glass finish on video thumbnails',variable=gloss,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w',pady=(3,6))
  azure_animation=tk.BooleanVar(value=st.get('azure_animation',True))
  tk.Checkbutton(panel,text='Animate Azure Dream background',variable=azure_animation,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w')
  azure_opacity=tk.IntVar(value=st.get('azure_opacity',50))
  self.label(panel,'Azure Dream panel opacity (0% transparent, 100% solid)').pack(anchor='w',pady=(8,0))
  tk.Scale(panel,from_=0,to=100,resolution=5,orient='horizontal',variable=azure_opacity,length=300,bg=BG,fg=FG,troughcolor=PANEL,highlightthickness=0).pack(anchor='w')
  spotlight=tk.BooleanVar(value=st.get('creator_spotlight',True))
  tk.Checkbutton(panel,text='Enable Creator Spotlight reminders',variable=spotlight,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w',pady=(8,0))
  self.label(panel,'Creator Spotlight interval (minutes)').pack(anchor='w')
  spotlight_minutes=tk.StringVar(value=str(st.get('spotlight_minutes',15))); ttk.Combobox(panel,textvariable=spotlight_minutes,values=[1,2,3,5,10,15,30,60],state='readonly').pack(anchor='w')
  blacklist_warning=tk.BooleanVar(value=not st.get('blacklist_warning_seen',False))
  tk.Checkbutton(panel,text='Show blacklist warning',variable=blacklist_warning,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w',pady=(8,0))
  redemption=tk.BooleanVar(value=st.get('redemption_enabled',True))
  tk.Checkbutton(panel,text='Enable Redemption reminders',variable=redemption,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w',pady=(8,0))
  self.label(panel,'Redemption interval (days, 1–9999)').pack(anchor='w')
  redemption_days=tk.StringVar(value=str(st.get('redemption_days',1))); ttk.Entry(panel,textvariable=redemption_days,width=12).pack(anchor='w')
  intro=tk.BooleanVar(value=st.get('startup_intro',True))
  for text,var in [('Show cinematic startup introduction',intro)]:
   tk.Checkbutton(panel,text=text,variable=var,bg=BG,fg=FG,selectcolor=PANEL,activebackground=BG,activeforeground=FG).pack(anchor='w')
  for k,title,values in [('cols','Columns',[2,3,4,5,6]),('rows','Rows',[1,2,3,4,5,6]),('seconds','Note display seconds',[15,30,60,120,180,300,600]),('fade','Note fade seconds',[1,2,3,4,5]),('quote_seconds','Quote display seconds',[30,60,120,180,300,600,900,1800,3600]),('quote_fade','Quote fade seconds',[1,2,3,4,5]),('end','End of pool',['stop','fill'])]:
   self.label(panel,title).pack(anchor='w'); var=tk.StringVar(value=str(st[k])); ttk.Combobox(panel,textvariable=var,values=values,state='readonly').pack(anchor='w'); fields[k]=var
  self.label(panel,'Browser executable (blank = system default)').pack(anchor='w'); b=tk.StringVar(value=st['browser']); ttk.Entry(panel,textvariable=b,width=65).pack(anchor='w'); self.btn(panel,'Browse',lambda:b.set(filedialog.askopenfilename(filetypes=[('Executable','*.exe')]))).pack(anchor='w'); welcome=tk.BooleanVar(value=st['welcome']); tk.Checkbutton(panel,text='Show welcome on launch',variable=welcome,bg=BG,fg=FG,selectcolor=PANEL).pack(anchor='w')
  ask_browser=tk.BooleanVar(value=not st.get('browser_remember',False))
  tk.Checkbutton(panel,text='Ask which browser to use when watching videos',variable=ask_browser,bg=BG,fg=FG,selectcolor=PANEL).pack(anchor='w')
  def save():
   try:
    a,b_days=int(opportunities.get()),int(cooldown.get()); rd=int(redemption_days.get())
    if not (1<=a<=9999 and 1<=b_days<=9999 and 1<=rd<=9999):raise ValueError()
   except ValueError:
    messagebox.showerror('Settings','Home appearances, cooldown and redemption days must be whole numbers from 1 to 9999.'); return
   st['clock_format']=clock_format.get(); self.refresh_header_clock()
   st['sidebar_font']=sidebar_family.get(); self.apply_sidebar_font()
   st['home_opportunities']=a; st['home_cooldown_days']=b_days; st['redemption_enabled']=redemption.get(); st['redemption_days']=rd; st['blacklist_warning_seen']=not blacklist_warning.get()
   (DATA/'youtube-api-key.txt').write_text(api_key.get().strip(),encoding='utf8')
   st['thumbnail_gloss']=gloss.get(); self.thumb_cache.clear()
   st['creator_spotlight']=spotlight.get(); st['spotlight_minutes']=int(spotlight_minutes.get())
   if not st['creator_spotlight']:self.dismiss_spotlight()
   self.schedule_spotlight()
   for k,var in fields.items():st[k]=var.get() if k=='end' else int(var.get())
   st['azure_opacity']=azure_opacity.get(); st['azure_animation']=azure_animation.get(); st['startup_intro']=intro.get(); st.pop('intro_sound',None); st['browser']=b.get(); st['browser_remember']=not ask_browser.get(); st['welcome']=welcome.get(); st['startup_fullscreen']=startup_fullscreen.get(); self.apply_display(display.get()); self.save(); self.show('Home')
  self.btn(panel,'Save settings',save).pack(anchor='w',pady=8); self.btn(panel,'Refresh missing video durations',lambda:self.start_duration_backfill(True)).pack(anchor='w',pady=5); self.btn(panel,'Upgrade existing thumbnails',self.upgrade_library_thumbnails).pack(anchor='w',pady=5); self.btn(panel,'Show welcome screen',self.welcome).pack(anchor='w'); self.btn(panel,'Export library JSON',self.export).pack(anchor='w'); self.btn(panel,'Restore library JSON',self.restore).pack(anchor='w')
 def export(self):
  p=filedialog.asksaveasfilename(defaultextension='.json');
  if p:self.save(); shutil.copyfile(FILE,p)
 def restore(self):
  p=filedialog.askopenfilename(filetypes=[('JSON','*.json')]);
  if p and messagebox.askyesno('Restore','Replace current library?'):
   try:
    d=json.loads(Path(p).read_text(encoding='utf8')); assert d['schema_version']==1 and isinstance(d['videos'],list) and isinstance(d['settings'],dict); self.d=d; self.d['settings'].setdefault('quote_seconds',300); self.d['settings'].setdefault('quote_fade',2); self.quote_current=None; self.quote_order=[]; self.apply_sidebar_font(); self.restore_nav_order(); self.refresh_header_clock(); self.save(); self.show('Home')
   except Exception as e:messagebox.showerror('Restore',str(e))
if __name__=='__main__':
 DIAG=ExitDiagnostics()
 sys.excepthook=lambda t,v,tb:DIAG.error('Unhandled exception',t,v,tb)
 threading.excepthook=lambda a:DIAG.error('Background thread exception',a.exc_type,a.exc_value,a.exc_traceback)
 root=tk.Tk(); root.withdraw()
 root.report_callback_exception=lambda t,v,tb:DIAG.error('Tkinter callback exception',t,v,tb)
 try:
  App(root); root.mainloop()
 except Exception:
  DIAG.error('Fatal application exception',*sys.exc_info())
  detail=traceback.format_exc()
  try: (DATA/'startup-error.log').write_text(detail,encoding='utf8')
  except OSError: pass
  messagebox.showerror('SafeTube startup error',detail)
  raise
