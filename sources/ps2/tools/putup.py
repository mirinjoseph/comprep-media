"""putup.py: PUT seg mp3s to the newest media_upload URLs found in the session transcript; writes media.json {name: id}. Prints no URLs."""
import json,re,subprocess,sys,os,glob
from concurrent.futures import ThreadPoolExecutor
T=max(glob.glob('/root/.claude/projects/-home-user/*.jsonl'),key=os.path.getmtime); U={}
for line in open(T):
    if 'upload.higgsfield.ai' not in line: continue
    def walk(o):
        if isinstance(o,dict):
            for v in o.values(): walk(v)
        elif isinstance(o,list):
            for v in o: walk(v)
        elif isinstance(o,str) and '"uploads"' in o:
            try: d=json.loads(o)
            except Exception: return
            for u in d.get('uploads',[]):
                m=re.search(r'--data-binary @(\S+)',u['instructions']); U[m[1]]=(u['upload_url'],u['media_id'],u['content_type'])
    walk(json.loads(line))
want=sys.argv[1:]; M=json.load(open('media.json')) if os.path.exists('media.json') else {}
def put(n):
    p={'p':'pitt','d':'hoodie','f':'fbla'}[n[0]]+f'/seg/{n[1:]}'; url,i,ct=U[n]
    r=subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}','-X','PUT','-H',f'Content-Type: {ct}','-H','If-None-Match: *','--data-binary','@'+p,url],capture_output=True,text=True); return n,i,r.stdout
with ThreadPoolExecutor(6) as ex:
    for n,i,c in ex.map(put,want): print(n,i,c); M[n]=i
json.dump(M,open('media.json','w'),indent=1)
