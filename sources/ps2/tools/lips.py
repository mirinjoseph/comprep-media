"""lips.py pitt|hoodie clip:vs ... -> <dir>/small/<clip>.png: mouth frames every 1/12 s under the word being spoken; prints mouth-vs-voice correlation by lag."""
import sys,json,cv2,numpy as np,subprocess
from concurrent.futures import ProcessPoolExecutor
d=sys.argv[1]; c=json.load(open(f'{d}/cuts.json')); W=[x for x in json.load(open(f'{d}/vo.json'))['words'] if x['type']=='word']
M={'pitt':{1:(.36,.367,.125),2:(.5,.225,.07),3:(.517,.58,.22),4:(.508,.2,.05),5:(.377,.277,.09),7:(.5,.36,.11),9:(.51,.39,.12),11:(.5,.333,.11),12:(.52,.604,.2),13:(.503,.28,.09)},
'hoodie':{1:(.516,.238,.1),2:(.537,.267,.08),3:(.525,.61,.24),4:(.4875,.142,.05),5:(.497,.33,.11),7:(.47,.285,.1),9:(.358,.325,.09),12:(.533,.573,.22),13:(.5,.27,.085)},
'fbla':{1:(.516,.338,.1),2:(.285,.324,.075),3:(.517,.518,.2),4:(.502,.158,.05),5:(.548,.301,.1),7:(.524,.266,.09),9:(.506,.28,.09),12:(.506,.535,.2),13:(.5,.243,.085)}}[d]
vo=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f'{d}/vo.wav','-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.int16).astype(float)
def run(a):
    n,vs=a.split(':'); vs=float(vs); s=int(''.join(q for q in n if q.isdigit())); D=c[s]-c[s-1]; X,Y,w=M[s]
    cap=cv2.VideoCapture(f'{d}/clips/{n}.mp4'); fps=cap.get(5); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        H,Wd=f.shape[:2]; x0,x1=int((X-w*.75)*Wd),int((X+w*.75)*Wd); y0,y1=int(Y*H-w*.62*Wd),int(Y*H+w*.62*Wd); fr.append(cv2.resize(f[max(0,y0):y1,x0:x1],(150,124)))
    op=np.array([(lambda r:float((r<np.median(r)*.55).mean()))(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)[45:105,35:115].astype(float)) for f in fr])
    K=int(D*fps); hop=16000/fps; t0=c[s-1]; env=np.array([np.sqrt(np.mean(vo[int(t0*16000+i*hop):int(t0*16000+(i+1)*hop)]**2)+1) for i in range(K)]); env=np.convolve(env,np.ones(3)/3,'same')
    cs=[np.corrcoef(op[l:l+K],env)[0,1] if op[l:l+K].std()>0 else 0 for l in range(0,max(1,min(len(op)-K+1,int(1.2*fps))))]
    b=int(np.argmax(cs)); v=int(round(vs*fps)); cells=[]
    for t in np.arange(.02,D,1/12):
        f=fr[min(len(fr)-1,int((t+vs)*fps))].copy(); T=t0+t; q=next((x for x in W if x['start']-.02<=T<=x['end']+.02),None)
        f=np.vstack([np.zeros((22,150,3),np.uint8),f]); cv2.putText(f,(f"{q['text'][:9]} {min(1,(T-q['start'])/max(.01,q['end']-q['start'])):.1f}" if q else '-'),(3,16),0,.5,(0,255,255),1); cells.append(f)
    while len(cells)%12: cells.append(np.zeros_like(cells[0]))
    cv2.imwrite(f'{d}/small/{n}.png',np.vstack([np.hstack(cells[i:i+12]) for i in range(0,len(cells),12)]))
    return f'{n:5} at{vs} {cs[min(v,len(cs)-1)]:.2f} best {b/fps:.2f}s {cs[b]:.2f} near {max(cs[:4]):.2f}'
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(run,sys.argv[2:]): print(r)
