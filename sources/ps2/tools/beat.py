"""beat.py dir take 'word|word2=gap,...' : widen the pause after `word` when the next word is `word2` to `gap` s; writes vo.wav"""
import sys,json,wave,numpy as np
d,t,G=sys.argv[1:]; w=wave.open(f'{d}/vo/{t}.wav'); sr=w.getframerate(); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels()).mean(1)
W=[x for x in json.load(open(f'{d}/vo/{t}.json'))['words'] if x['type']=='word']; c=lambda s:''.join(q for q in s.lower() if q.isalnum() or q=="'")
rms=lambda t:np.sqrt(np.mean(a[max(0,int((t-.012)*sr)):int((t+.012)*sr)]**2)); out=[]; p=0; n=int(.01*sr)
for g in G.split(','):
    k,gap=g.split('='); x,y=k.split('|'); i=[i for i in range(len(W)-1) if c(W[i]['text'])==x and c(W[i+1]['text'])==y]; assert len(i)==1,(k,i); i=i[0]
    e,s=W[i]['end'],W[i+1]['start']; q=min(np.arange(e-.04,s+.04,.004),key=rms); add=float(gap)-(s-e); print(k,'gap',round(s-e,2),'cut level',round(rms(q)),'add',round(add,2))
    if add<0:  # shorten: drop silence in the middle of the gap
        h=-add/2; m=(e+s)/2; cut=a[int((m-h)*sr):int((m+h)*sr)]; print('dropped level',round(np.sqrt((cut**2).mean()))); seg=a[p:int((m-h)*sr)].copy(); seg[-n:]*=np.linspace(1,0,n); seg[:n]*=np.linspace(0,1,n); out.append(seg); p=int((m+h)*sr); continue
    seg=a[p:int(q*sr)].copy(); seg[-n:]*=np.linspace(1,0,n); 
    if out: seg[:n]*=np.linspace(0,1,n)
    out+=[seg,np.zeros(int(add*sr))]; p=int(q*sr)
seg=a[p:].copy(); seg[:n]*=np.linspace(0,1,n); out.append(seg); o=np.concatenate(out)
v=wave.open(f'{d}/vo.wav','w'); v.setnchannels(1); v.setsampwidth(2); v.setframerate(sr); v.writeframes(o.astype(np.int16).tobytes()); print(d,len(o)/sr)
