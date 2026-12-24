"""bro.py dir:clip:vs ... -> bro.png, 18 frames around the word bro from raw clips"""
import cv2,json,numpy as np,sys
o=[]
for a in sys.argv[1:]:
    d,n,vs=a.split(':'); X,Y={'pitt':(.508,.2),'hoodie':(.4875,.142),'fbla':(.502,.158)}[d]; z=2 if n in('4e','4f') else 1; X,Y=(.5125,.28) if z==2 else (X,Y); c=json.load(open(f'{d}/cuts.json'))
    w=[x for x in json.load(open(f'{d}/vo.json'))['words'] if x['text'].lower().startswith('bro')][0]
    cap=cv2.VideoCapture(f'{d}/clips/{n}.mp4'); f0=int(round((w['start']-c[3]+float(vs))*24)); cap.set(1,max(0,f0-10)); r=[]
    for k in range(-10,8):
        ok,f=cap.read(); H,W=f.shape[:2]; g=f[int(Y*H-60*z):int(Y*H+90*z),int(X*W-85*z):int(X*W+85*z)]; g=cv2.resize(g,(255,225),interpolation=cv2.INTER_CUBIC); cv2.putText(g,f'{n} {k:+d}',(3,18),0,.55,(0,0,255),2); r.append(g)
    o+=[np.hstack(r[:9]),np.hstack(r[9:])]
cv2.imwrite('bro.png',np.vstack(o))
