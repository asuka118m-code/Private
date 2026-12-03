import sys, glob, math
from PIL import Image
D=sys.argv[1]; FPS=30; OW,OH=1080,1440
def load(n): return Image.open(f'{D}/final/{n}.jpg').convert('RGB')
ori=sorted(glob.glob(f'{D}/ori/*.jpg'))
def kb(img,t,z0,z1,cx0=0.5,cy0=0.5,cx1=0.5,cy1=0.5):
    e=0.5-0.5*math.cos(math.pi*t); z=z0+(z1-z0)*e; cx=cx0+(cx1-cx0)*e; cy=cy0+(cy1-cy0)*e
    W,H=img.size; w,h=W/z,H/z; l=min(max(cx*W-w/2,0),W-w); u=min(max(cy*H-h/2,0),H-h)
    return img.crop((l,u,l+w,u+h)).resize((OW,OH),Image.BILINEAR)
P=load('splate'); B=load('sbowl'); S1=load('s01'); S8=load('s08')
seq=[load(n) for n in ['s02','s03','s04','s05','s06']]; seqt=[0,1.21,2.31,2.71,3.31]  # relative to 4.99
def stop(t,dur):
    T=t*dur; i=max(k for k in range(5) if seqt[k]<=T); f=T-seqt[i]
    img=seq[i] if (i==0 or f>=0.2) else Image.blend(seq[i-1],seq[i],f/0.2)
    return kb(img,t,1.0,1.12,0.5,0.5,0.5,0.75)
def orif(t): return Image.open(ori[min(int(t*(len(ori)-1)),len(ori)-1)]).resize((OW,OH))
cuts=[0,1.8,3.3,4.99,9.61,10.6,14.56,17.04,21.87,26.22,29.8]
fns=[lambda t:kb(P,t,1.0,1.35,0.5,0.5,0.32,0.55),
     lambda t:kb(B,t,1.05,1.2),
     lambda t:kb(S1,t,1.0,1.08),
     None,
     lambda t:kb(S8,t,1.05,1.2,0.5,0.75,0.5,0.8),
     orif,
     lambda t:kb(P,t,1.5,1.7,0.3,0.55,0.32,0.5),
     lambda t:kb(P,t,1.7,1.45,0.32,0.5,0.38,0.58),
     lambda t:kb(P,t,1.25,1.1,0.55,0.55,0.5,0.5),
     lambda t:kb(P,t,1.3,1.0,0.35,0.55,0.5,0.5)]
frames=[]; XF=0.25; prev=None
for si in range(len(fns)):
    d=cuts[si+1]-cuts[si]; n=int(round(d*FPS))
    for k in range(n):
        t=k/max(n-1,1)
        img=stop(t,d) if fns[si] is None else fns[si](t)
        if prev is not None and k<XF*FPS: img=Image.blend(prev,img,k/(XF*FPS))
        frames.append(img)
    prev=frames[-1]
for i,f in enumerate(frames): f.save(f'{D}/fr3/{i:05d}.jpg',quality=88)
print(len(frames)/FPS)
