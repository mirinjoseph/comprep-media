"""plan2.py pitt|hoodie -> <dir>/plan.json from cuts.json, vo.json (word times), pick.json {"1":["1.mp4",vs],...}"""
import json,sys
d=sys.argv[1]; c=json.load(open(f'{d}/cuts.json')); pick=json.load(open(f'{d}/pick.json'))
W=[x for x in json.load(open(f'{d}/vo.json'))['words'] if x['type']=='word']; n=lambda s:''.join(q for q in s.lower() if q.isalnum() or q=="'")
# caption chunks per shot; '>' after the first chunk = "first word" used to time it
C={'pitt':{1:['hosa kids will watch','>one|one episode|of the pitt'],2:['start calling|dinner a shift','>then|then ask'],3:["how'd you know|I went to ILC"],4:["I don't know bro"],
5:["you took your grandma's|blood pressure","> at|at christmas".replace('> ','>')],6:['she was asleep'],7:['you bought a $200|stethoscope'],8:["you still can't find|your own pulse"],9:["you say you're good|under pressure"],
10:['you cried over a B+','>in|in biology'],11:['and your flashcards are|still in the plastic'],12:['I do mine|every day'],13:['see you at ILC','>how|how I got there'],14:['sign up at|compprep.app']},
'hoodie':{1:['deca kids will sell','>one|one hoodie online'],2:['call themselves a founder|in ninth grade','>then|then ask'],3:["how'd you know|I went to ICDC"],4:["I don't know bro"],
5:['you sent your mom|an invoice','>for|for the dishes'],6:['she sent back|the rent'],7:['you asked for a raise','>at|at your first job'],8:['it was orientation'],9:["you told the judge|you're a people person"],
10:['you read it|off a card'],11:['and your only practice|judge is your mirror'],12:['mine talks back'],13:['see you at ICDC','>how|how I got there'],14:['sign up at|compprep.app']},
'fbla':{1:['fbla kids will get','>one|one linkedin|connection'],2:['start calling it|a network','>then|then ask'],3:["how'd you know|I went to NLC"],4:["I don't know bro"],
5:['you got endorsed|for leadership'],6:['it was your mom'],7:['your resume says|10 years of experience'],8:["you're sixteen"],9:['you ran for|chapter president','>unopposed|unopposed'],
10:['you lost'],11:['and your whole study plan','>is|is guessing C'],12:['mine explains|every answer'],13:['see you at NLC','>how|how I got there'],14:['sign up at|compprep.app']}}[d]
E='/home/user/compprep/memes/tools/end_card.mp4'  # the one end card for every video (Dec 24)
G="format=gbrp,curves=all='0/0 0.25/0.26 0.55/0.61 1/1',vibrance=intensity=0.12,format=yuv444p"
sh=[]
for i in range(1,15):
    f,vs,*vf=pick[str(i)]; a,b=c[i-1],c[i]; caps=[]
    for t in C[i]:
        at=0
        if t[0]=='>': w,t=t[1:].split('|',1); at=round(next(x['start'] for x in W if a<x['start']<b and n(x['text'])==w and x['start']>a+.3)-.04-a,3)
        caps.append([t,at])
    sh.append({'video':f'../clips/{f}','vs':vs,'audio':'../vo.wav','as':a,'dur':round(b-a,3),'caps':caps})
    g=([G] if i<13 else [])+[v for v in vf if v]
    if g: sh[-1]['vf']=','.join(g)
sh.append({'video':E,'vs':0,'audio':E,'as':0,'dur':2.2,'raw':True,'caps':[['',0]]})
json.dump({'font':'/usr/share/fonts/truetype/freefont/FreeSansBold.ttf','black_end':False,'shots':sh},open(f'{d}/build/plan.json','w'),indent=1)
