"""cut2.py dir 'first two words of each shot from 2, comma separated' -> cuts.json + seg/N.mp3 (cut 0.09 s before each first word)"""
import sys,json,subprocess
d,S=sys.argv[1:]; W=[x for x in json.load(open(f'{d}/vo.json'))['words'] if x['type']=='word']; c=lambda s:''.join(q for q in s.lower() if q.isalnum() or q=="'")
cuts=[max(0,W[0]['start']-.12)]; i=0
for k in S.split(','):
    a,b=k.split()
    while not (c(W[i]['text'])==a and c(W[i+1]['text'])==b): i+=1
    cuts.append(round(max(W[i]['start']-.09,(W[i-1]['end']+W[i]['start'])/2),3)); i+=1
end=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{d}/vo.wav'])); cuts.append(round(end,3)); json.dump([round(x,3) for x in cuts],open(f'{d}/cuts.json','w'))
for n in range(1,len(cuts)):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(cuts[n-1]),'-t',str(cuts[n]-cuts[n-1]),'-i',f'{d}/vo.wav','-ar','44100','-b:a','192k',f'{d}/seg/{n}.mp3'],check=True)
    print(n,round(cuts[n-1],2),round(cuts[n]-cuts[n-1],2),' '.join(x['text'] for x in W if cuts[n-1]<=x['start']<cuts[n]))
