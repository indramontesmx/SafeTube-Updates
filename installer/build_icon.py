from PIL import Image, ImageDraw
from pathlib import Path
im=Image.new("RGBA",(256,256))
mask=Image.new("L",im.size)
ImageDraw.Draw(mask).rounded_rectangle((8,35,248,221),radius=48,fill=255)
d=ImageDraw.Draw(im)
for y in range(256):
 t=y/255
 d.line((0,y,255,y),fill=(int(70*(1-t)),int(175-85*t),int(255-65*t),255))
im.putalpha(mask)
d=ImageDraw.Draw(im)
d.polygon([(105,78),(105,178),(183,128)],fill="white")
im.save(Path(__file__).with_name("SafeTube.ico"),sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
