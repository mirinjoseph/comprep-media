"""off2.py pitt|hoodie clip... : the clip's own voice vs our line, word by word -> the start offset (vs) that lines the lips up, and drift."""
import sys,json,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
d=sys.argv[1]; c=json.load(open(f'{d}/cuts.json')); W=[x for x in json.load(open(f'{d}/vo.json'))['words'] if x['type']=='word']; R=8000
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-f','s16le','-ac','1','-ar',str(R),'-'],capture_output=True).stdout,np.int16).astype(float)
vo=rd(f'{d}/vo.wav')
def env(x): h=80; x=np.abs(x[:len(x)//h*h]).reshape(-1,h).mean(1); return np.convolve(x,np.ones(3)/3,'same')
def cc(a,b): return float(np.corrcoef(a,b)[0,1]) if a.std()>1e-6 and b.std()>1e-6 else -1.0
def run(n):
    s=int(''.join(q for q in n if q.isdigit())); x=rd(f'{d}/clips/{n}.mp4'); out=[]
    if len(x)<R: return n+' no sound'
    ex=env(x)
    seg=env(vo[int(c[s-1]*R):int(c[s]*R)]); K=len(seg)
    cs=[cc(seg,ex[l:l+K]) for l in range(0,min(150,len(ex)-K+1))]; b=int(np.argmax(cs)); ws=[]
    for w in W:
        if c[s-1]<=w['start']<c[s] and w['end']-w['start']>.12:
            a0=max(0,w['start']-.05); g=env(vo[int(a0*R):int((w['end']+.05)*R)]); at=int((a0-c[s-1])*100); r=[(np.corrcoef(g,ex[l:l+len(g)])[0,1],l-at) for l in range(max(0,at+b-20),min(len(ex)-len(g),at+b+21))]
            if r: m=max(r); ws.append(f"{w['text']}{m[1]/100:+.2f}({m[0]:.1f})")
    return f'{n:4} whole line offset {b/100:.2f}s match {cs[b]:.2f} | '+' '.join(ws)
with ThreadPoolExecutor(4) as ex_:
    for r in ex_.map(run,sys.argv[2:]): print(r)
