import sys, json
from PIL import Image, ImageOps, ImageDraw
E2=json.loads(sys.argv[1])
c=Image.new('RGB',(402*len(E2),536))
for i,(f,(cx,cy,rx,ry)) in enumerate(E2.items()):
  im=ImageOps.exif_transpose(Image.open('/home/user/Private/reels/jobs/021-buridaikon/photos/'+f+'.jpg')).convert('RGB')
  m=Image.new('L',im.size,0); ImageDraw.Draw(m).ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=255)
  o=im.copy(); o.putalpha(m); o.save('m/c'+f+'.png')
  v=im.copy(); ImageDraw.Draw(v).ellipse([cx-rx,cy-ry,cx+rx,cy+ry],outline=(0,255,0),width=4)
  c.paste(v.resize((402,536)),(402*i,0))
c.save('m/ell2.jpg')
