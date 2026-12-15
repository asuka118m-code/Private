import sys, json
from PIL import Image, ImageOps, ImageDraw
E2={'06':(605,855,445,385),'11':(602,785,530,455),'13':(585,920,567,520),'14':(585,915,567,518),'16':(565,900,548,520)}
if len(sys.argv)>1: E2.update(json.loads(sys.argv[1]))
c=Image.new('RGB',(5*402,536))
for i,f in enumerate(['06','11','13','14','16']):
  im=ImageOps.exif_transpose(Image.open('/home/user/Private/reels/jobs/021-buridaikon/photos/'+f+'.jpg')).convert('RGB')
  cx,cy,rx,ry=E2[f]; m=Image.new('L',im.size,0); ImageDraw.Draw(m).ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=255)
  o=im.copy(); o.putalpha(m); o.save('m/c'+f+'.png')
  v=im.copy(); ImageDraw.Draw(v).ellipse([cx-rx,cy-ry,cx+rx,cy+ry],outline=(0,255,0),width=5)
  c.paste(v.resize((402,536)),(402*i,0))
c.save('m/ell.jpg')
