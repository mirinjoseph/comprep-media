import sys,json,cv2,numpy as np,subprocess,ast,re
d=sys.argv[1]; src=open('lips.py').read(); M=ast.literal_eval(re.search(r"M=(\{.*?\}\})\[d\]",src,re.S).group(1))[d]
P=json.load(open(f'{d}/build/plan.json')); W=[x for x in json.load(open(f'{d}/vo.json'))['words'] if x['type']=='word']; c=json.load(open(f'{d}/cuts.json'))
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.int16).astype(float)
a,v=rd(f'{d}/{d}.mp4'),rd(f'{d}/vo.wav')
for T in (3,15,27):   # finished sound vs voice file: same lag at start, middle, end = no drift
    s=v[int(T*16000):int((T+2)*16000)]; r=[np.dot(a[(k0:=int((T-.6)*16000)+k):k0+len(s)],s)/np.linalg.norm(a[k0:k0+len(s)]) for k in range(0,16000,8)]; lag=.6-np.argmax(r)*8/16000; print(d,'voice time minus file time at',T,'=',round(lag,3))
cap=cv2.VideoCapture(f'{d}/{d}.mp4'); fr={}; n=0; t=0; want={}
for i,s in enumerate(P['shots'],1):
    D=round(s['dur']*30)/30
    if i in M:
        for q in W:
            if t<=q['start']-lag<t+D and re.match(r"[bmp]",q['text'].strip('"').lower()): 
                f0=int(round((q['start']-lag)*30))
                for k in range(-3,4): want[f0+k]=(i,q['text'],k)
    t+=D
rows={}
while True:
    ok,f=cap.read()
    if not ok: break
    if n in want:
        i,w,k=want[n]; X,Y,wd=M[i]; H,Wd=f.shape[:2]; g=cv2.resize(f[max(0,int(Y*H-wd*.62*Wd)):int(Y*H+wd*.62*Wd),int((X-wd*.75)*Wd):int((X+wd*.75)*Wd)],(150,124)); cv2.putText(g,f'{w[:9]} {k:+d}',(3,14),0,.45,(0,255,255),1); rows.setdefault((i,w,n-k),[]).append(g)
    n+=1
R=[np.hstack(r) for r in rows.values() if len(r)==7]; 
if len(R)%2: R.append(np.zeros_like(R[0]))
cv2.imwrite(f'{d}/fin.png',np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]))
