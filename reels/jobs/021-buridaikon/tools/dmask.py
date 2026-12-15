import sys, numpy as np
from PIL import Image, ImageOps
from scipy.ndimage import label, binary_opening, binary_fill_holes, binary_closing, binary_dilation
f=sys.argv[1]; vthr=int(sys.argv[2])
im=ImageOps.exif_transpose(Image.open(f'/home/user/Private/reels/jobs/021-buridaikon/photos/{f}.jpg')).convert('RGB')
hsv=np.array(im.convert('HSV')).astype(float); v=hsv[...,2]; s=hsv[...,1]
A=np.array(im).astype(float); g=A[...,1]
m=(v>vthr)
m=binary_opening(m,iterations=2); m=binary_closing(m,iterations=2)
hol=binary_fill_holes(m)&~m; hl,hn=label(hol); hs=np.bincount(hl.ravel()); hs[0]=0; m|=np.isin(hl,np.nonzero((hs>0)&(hs<800))[0])
lb,n=label(m); sz=np.bincount(lb.ravel()); sz[0]=0
H,W=m.shape; keep=np.zeros_like(m)
for i in np.nonzero(sz>4000)[0]:
    ys,xs=np.nonzero(lb==i)
    if ys.min()<5 or xs.min()<5 or xs.max()>W-6: continue  # drop things touching edges (clutter)
    c=lb==i; rb=(A[...,0][c]-A[...,2][c]).mean(); print(' comp',sz[i],round(rb,1))
    cy,cx=ys.mean()/H,xs.mean()/W; print('  cen',round(cx,2),round(cy,2))
    if (cx-0.5)**2+(cy-0.53)**2>0.12**2: continue
    keep|=c
from scipy.ndimage import binary_erosion
keep=binary_erosion(keep,iterations=2)
o=im.copy(); o.putalpha(Image.fromarray((keep*255).astype('uint8'))); o.save(f'm/c{f}.png')
pv=Image.new('RGB',im.size,(255,0,255)); pv.paste(im,(0,0),o); pv.thumbnail((400,400)); pv.save(f'm/v{f}.jpg')
print(f,sorted(sz[sz>4000]))
