import sys, json
from PIL import Image, ImageOps, ImageDraw, ImageFilter
E=json.loads(sys.argv[1])
c=Image.new('RGB',(402*len(E),536))
for i,(f,v) in enumerate(E.items()):
  cx,cy,rx,ry=v[:4]
  im=ImageOps.exif_transpose(Image.open('/home/user/Private/reels/jobs/022-negitama-buta/photos/'+f+'.jpg')).convert('RGB')
  m=Image.new('L',im.size,0); d=ImageDraw.Draw(m); d.ellipse([cx-rx,cy-ry,cx+rx,cy+ry],fill=255)
  if len(v)>4:
    tx,ty,tr=v[4:]; d.ellipse([tx-tr,ty-tr,tx+tr,ty+tr],fill=255)
  m=m.filter(ImageFilter.GaussianBlur(3))
  o=im.copy(); o.putalpha(m); o.save('m/c'+f+'.png')
  pv=Image.new('RGB',im.size,(0,200,0)); pv.paste(im,(0,0),m)
  c.paste(pv.resize((402,536)),(402*i,0))
c.save('m/ell.jpg')
