import tkinter as tk
import time, math, io, wave, struct, os, hashlib, random
from pathlib import Path
from PIL import Image, ImageTk, ImageDraw, ImageFilter, ImageChops, ImageFont, ImageColor

def evergreen_texture(w,h,bg='#071a10'):
 from PIL import ImageOps
 w,h=max(1,w),max(1,h)
 path=Path(__file__).resolve().parent/'christmas-vintage-texture.png'
 with Image.open(path) as source:
  im=ImageOps.fit(source.convert('RGB'),(w,h),method=Image.Resampling.LANCZOS)
 return Image.blend(im,Image.new('RGB',(w,h),bg),.18 if bg=='#071a10' else .22)

def christmas_logo(im):
 # Extract the warm metallic artwork from the original dark green backdrop.
 im=im.convert('RGBA')
 # Preserve supplied transparent artwork, including silver and green details.
 if im.getchannel('A').getextrema()[0]<255:
  return im
 pixels=[]
 for r,g,b,a in im.getdata():
  strength=max(r-g*.92,r-b*.95)
  opacity=max(0,min(1,(strength-12)/32))
  if g>r*1.12 and g<65:opacity=0
  pixels.append((r,g,b,round(a*opacity)))
 im.putdata(pixels)
 return im

class Intro:
 def __init__(self, root, logo_path, done, skin=None, texture=None):
  self.christmas=skin=='Christmas Classic'; self.bliss=skin=='Bliss'; self.bg='#10291f' if self.christmas else '#f7f4e9' if self.bliss else '#08090e'
  self.root=root; self.done=done; self.closed=False; self.job=None
  self.w=tk.Toplevel(root); self.w.configure(bg=self.bg,cursor='none'); self.w.attributes('-fullscreen',True); self.w.attributes('-topmost',False)
  self.c=tk.Canvas(self.w,bg=self.bg,highlightthickness=0,cursor='none'); self.c.pack(fill='both',expand=True)
  self.w.update_idletasks(); self.width=self.w.winfo_screenwidth(); self.height=self.w.winfo_screenheight()
  self.width=max(1,self.width); self.height=max(1,self.height)
  self.texture=texture(self.width,self.height) if texture else None
  if self.texture is not None or self.christmas:
   if self.texture is None:self.texture=evergreen_texture(self.width,self.height)
   self.background_photo=ImageTk.PhotoImage(self.texture,master=self.w)
   self.c.create_image(0,0,anchor='nw',image=self.background_photo)
   self.motto_font_size=max(15,min(32,self.width//48))
   try: font=ImageFont.truetype('segoeui.ttf',self.motto_font_size)
   except OSError: font=ImageFont.truetype('DejaVuSans.ttf',self.motto_font_size)
   message='Your library. Your attention. Your choice.'
   box=font.getbbox(message); mw,mh=box[2]-box[0]+4,box[3]-box[1]+4
   self.motto_mask=Image.new('L',(mw,mh)); ImageDraw.Draw(self.motto_mask).text((2-box[0],2-box[1]),message,font=font,fill=255)
   self.motto_item=self.c.create_image(self.width/2,self.height/2,state='hidden')
  if self.christmas:
   with Image.open(logo_path.parent/'christmas-vintage-logo.png') as art:
    art=christmas_logo(art)
    bounds=art.getchannel('A').point(lambda a:255 if a>96 else 0).getbbox()
    if bounds:art=art.crop(bounds)
    with Image.open(logo_path.parent/'intro_frames'/'48.png') as classic:
     cr,cg,cb=classic.convert('RGB').split()
     classic_bounds=ImageChops.lighter(ImageChops.lighter(cr,cg),cb).point(lambda v:255 if v>125 else 0).getbbox()
     target_width=classic_bounds[2]-classic_bounds[0] if classic_bounds else self.width*.30
    scale=min(target_width/art.width,self.width*.90/art.width,self.height*.65/art.height)
    self.christmas_art=art.resize((max(1,round(art.width*scale)),max(1,round(art.height*scale))),Image.Resampling.LANCZOS)
    background=evergreen_texture(self.width,self.height)
    self.christmas_bg=ImageTk.PhotoImage(background,master=self.w)
    self.c.create_image(0,0,anchor='nw',image=self.christmas_bg)
   aw,ah=self.christmas_art.size
   x,y=round((self.width-aw)/2),round((self.height-ah)/2)
   self.christmas_dark=background.crop((x,y,x+aw,y+ah))
   self.christmas_art=Image.alpha_composite(self.christmas_dark.convert('RGBA'),self.christmas_art).convert('RGB')
  self.frame_dir=logo_path.parent/'intro_frames'; self.photo=None; self.last_logo=-1; self.last_text=None
  if self.texture is not None:
   # Derive the logo silhouette from the fully illuminated frame, excluding its soft glow.
   with Image.open(self.frame_dir/'48.png') as final:
    r,g,b=final.convert('RGB').split()
    peak=ImageChops.lighter(ImageChops.lighter(r,g),b)
    self.logo_mask=peak.point(lambda v:max(0,min(255,round((v-85)*255/40))))
  with Image.open(self.frame_dir/'48.png') as final:
   peak=ImageChops.lighter(ImageChops.lighter(*final.convert('RGB').split()[:2]),final.convert('RGB').split()[2])
   bounds=peak.point(lambda v:255 if v>125 else 0).getbbox()
   fw,fh=final.size
  bx,by=(bounds[2],bounds[3]) if bounds else (fw*.8,fh*.65)
  import tkinter.font as tkfont
  stage_size=max(10,round((bounds[2]-bounds[0] if bounds else fw*.6)*.045))
  stage_font=tkfont.Font(root=self.w,family='Segoe UI',size=stage_size,weight='bold')
  self.closed_item=self.c.create_text(self.width/2-fw/2+bx-stage_font.measure('ALPHA')-4,self.height/2-fh/2+by-4,text='Closed',anchor='ne',font=('Segoe UI Light',stage_size,'italic'),fill='#168bea',state='hidden')
  self.alpha_item=self.c.create_text(self.width/2-fw/2+bx,self.height/2-fh/2+by-4,text='ALPHA',anchor='ne',font=('Segoe UI',max(10,round((bounds[2]-bounds[0] if bounds else fw*.6)*.045)),'bold'),fill='#168bea',state='hidden')
  self.mark=self.c.create_image(self.width/2,self.height/2,state='hidden')
  self.text=self.c.create_text(self.width/2,self.height/2,text='Your library. Your attention. Your choice.',font=('Segoe UI',max(15,min(32,self.width//48))),fill=self.bg,width=int(self.width*.9),justify='center')
  self.skip=self.c.create_text(self.width/2,self.height*.96,text='Click or press Enter / Space to skip',font=('Segoe UI',10),fill='#586b55' if self.bliss else '#777b88',state='hidden')
  self.skip_motion=None; self.skip_level=0.; self.skip_tick=time.monotonic(); self.skip_pointer=self.w.winfo_pointerxy()
  self.w.bind('<Motion>',self.motion)
  for key in ('<Button-1>','<Return>','<space>','<Escape>'): self.w.bind(key,self.finish)
  self.w.protocol('WM_DELETE_WINDOW',self.finish); self.w.focus_set(); self.start=time.monotonic()
  self.job=self.w.after(0,self.safe_tick)
 def motion(self,event):
  pos=(event.x_root,event.y_root)
  if pos!=self.skip_pointer:self.skip_pointer=pos; self.skip_motion=time.monotonic()
 def animate_skip(self):
  now=time.monotonic(); dt=now-self.skip_tick; self.skip_tick=now
  target=1 if self.skip_motion is not None and now-self.skip_motion<2 else 0
  self.skip_level=max(0,min(1,self.skip_level+(1 if target else -1)*dt/.18))
  a=self.skip_level
  if not a:self.c.itemconfigure(self.skip,state='hidden'); return
  bg=(16,41,31) if self.christmas else (247,244,233) if self.bliss else (8,9,14)
  fg=(88,107,85) if self.bliss else (119,123,136)
  self.c.itemconfigure(self.skip,state='normal',fill='#%02x%02x%02x'%tuple(round(x+(y-x)*a) for x,y in zip(bg,fg)))
  self.c.tag_raise(self.skip)
 def safe_tick(self):
  try: self.tick()
  except Exception:
   import traceback
   traceback.print_exc()
   self.finish()
 def tick(self):
  if self.closed:return
  t=time.monotonic()-self.start
  if t>=8: self.finish(); return
  self.animate_skip()
  if self.christmas:
   clamp=lambda x:max(0,min(1,x))
   smooth=lambda x:clamp(x)**2*(3-2*clamp(x))
   level=round(48*smooth((t-2.6)/1.6)*smooth((8-t)/.65))
   if level!=self.last_logo:
    self.photo=ImageTk.PhotoImage(Image.blend(self.christmas_dark,self.christmas_art,level/48),master=self.w)
    self.c.itemconfigure(self.mark,image=self.photo,state='normal' if level else 'hidden')
    self.last_logo=level
   motto=smooth((t-.2)/.8)*smooth((2.8-t)/.6)
   self.c.itemconfigure(self.text,state='hidden')
   level_text=round(motto*255)
   if level_text!=self.last_text:
    if level_text:
     im=Image.new('RGBA',self.motto_mask.size,(216,196,154,0)); im.putalpha(self.motto_mask.point(lambda a:a*level_text//255))
     self.motto_photo=ImageTk.PhotoImage(im,master=self.w); self.c.itemconfigure(self.motto_item,image=self.motto_photo,state='normal'); self.c.tag_raise(self.motto_item)
    else:self.c.itemconfigure(self.motto_item,state='hidden')
    self.last_text=level_text
   self.c.tag_raise(self.skip)
   self.job=self.w.after(33,self.safe_tick); return
  clamp=lambda x:max(0,min(1,x))
  smooth=lambda x:clamp(x)**2*(3-2*clamp(x))
  motto=smooth((t-.35)/1.1)*smooth((4.5-t)/.85)
  logo=smooth((t-4.5)/1.2)*smooth((8-t)/.55)
  li=round(clamp(logo)*48)
  if self.bliss: li=min(104,int((t-4.5)*30)) if t>=4.5 else -1
  if li!=self.last_logo:
   if (li>=0 if self.bliss else bool(li)):
    path=self.frame_dir/'bliss'/f'{li:03}.png' if self.bliss else self.frame_dir/f'{li:02}.png'
    if self.texture is not None:
     with Image.open(path) as frame:
      frame=frame.convert('RGB'); fw,fh=frame.size
      x,y=round(self.width/2-fw/2),round(self.height/2-fh/2)
      background=self.texture.crop((x,y,x+fw,y+fh))
      base=Image.new('RGB',frame.size,(8,9,14))
      # Remove the baked solid background while retaining the animated light.
      delta=ImageChops.subtract(frame,base)
      lit=ImageChops.add(background,delta)
      # Keep the texture behind the glow, never on the solid logo at full reveal.
      mask=self.logo_mask.point(lambda a:round(a*li/48))
      self.photo=ImageTk.PhotoImage(Image.composite(frame,lit,mask),master=self.w)
    else: self.photo=tk.PhotoImage(master=self.w,file=str(path))
    self.c.itemconfigure(self.mark,image=self.photo,state='normal')
   else: self.c.itemconfigure(self.mark,state='hidden')
   self.last_logo=li
  if not self.bliss:
   self.c.itemconfigure(self.alpha_item,state='normal' if li>0 else 'hidden',fill='#%02x%02x%02x'%tuple(round(a+(b-a)*logo) for a,b in zip((8,9,14),(22,139,234))))
   self.c.itemconfigure(self.closed_item,state='normal' if li>0 else 'hidden',fill='#%02x%02x%02x'%tuple(round(a+(b-a)*logo) for a,b in zip((8,9,14),(22,139,234))))
   self.c.tag_raise(self.alpha_item)
   self.c.tag_raise(self.closed_item)
  text_state=('#%02x%02x%02x'%tuple(round(a+(b-a)*motto) for a,b in zip((247,244,233) if self.bliss else (8,9,14),(52,75,58) if self.bliss else (238,238,244))), 'normal' if t<4.5 else 'hidden')
  if self.texture is not None:
   level=round(motto*255)
   self.c.itemconfigure(self.text,state='hidden')
   if level!=self.last_text:
    if level:
     im=Image.new('RGBA',self.motto_mask.size,(216,196,154,0)); im.putalpha(self.motto_mask.point(lambda a:a*level//255))
     self.motto_photo=ImageTk.PhotoImage(im,master=self.w); self.c.itemconfigure(self.motto_item,image=self.motto_photo,state='normal')
    else: self.c.itemconfigure(self.motto_item,state='hidden')
    self.last_text=level
  elif text_state!=self.last_text:
   self.c.itemconfigure(self.text,fill=text_state[0],state=text_state[1]); self.last_text=text_state
  # Absolute deadlines prevent rendering time accumulating into frame drift.
  elapsed=time.monotonic()-self.start
  next_frame=(math.floor(elapsed*60)+1)/60
  self.job=self.w.after(max(1,round((next_frame-elapsed)*1000)),self.safe_tick)
 def finish(self,event=None):
  if self.closed:return 'break'
  self.closed=True
  if self.job is not None:self.w.after_cancel(self.job)
  self.w.destroy(); self.root.after_idle(self.done); return 'break'
