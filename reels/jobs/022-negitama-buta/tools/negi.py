import sys, numpy as np
from PIL import Image, ImageOps, ImageFilter, ImageDraw
R={'01':(0,330,1206,1130),'02':(0,270,1206,1230),'03':(230,470,980,1230)}
for f,(x0,y0,x1,y1) in R.items():
  im=ImageOps.exif_transpose(Image.open('/home/user/Private/reels/jobs/022-negitama-buta/photos/'+f+'.jpg')).convert('RGB')
  a=np.asarray(im).astype(float); hsv=np.asarray(im.convert('HSV')).astype(float)
  v=hsv[...,2]; s=hsv[...,1]; hh=hsv[...,0]
  hh=hsv[...,0]; m=(((v>145)&(s>45)&(hh>27))|((v>185)&(s>55))|((hh>36)&(s>90)&(v>50))).astype(np.uint8)*255
  box=np.zeros_like(m); box[y0:y1,x0:x1]=1; m=m*box
  import scipy.ndimage as nd
  b=nd.binary_closing(m>0,iterations=6); b=nd.binary_fill_holes(b); b=nd.binary_opening(b,iterations=2)
  lab,n=nd.label(b); sz=nd.sum(b,lab,range(1,n+1)); keep=np.isin(lab,[i+1 for i,z in enumerate(sz) if z>800]); m=(keep*255).astype(np.uint8)
  if f=='02':
    P=Image.fromarray(m); ImageDraw.Draw(P).polygon([(820,736),(1060,677),(1080,673),(1103,700),(1103,727),(1095,745),(970,780),(820,803)],fill=255); m=np.asarray(P)
  M=Image.fromarray(m).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.5))
  M.save('m/n'+f+'.png')
  o=im.copy(); o.putalpha(M); o.save('m/cn'+f+'.png')
