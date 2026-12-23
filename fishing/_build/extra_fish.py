"""Fish the state stocks that its own atlas leaves out. Safe to run again after the atlas data is rebuilt."""
import json,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../data/'); G='Arctic grayling'
A={('Big Creek Lakes','Jackson'):'Grayling: stocked by CPW in the lower lake in 2020 and 2021.',('Echo Lake, Little','Gilpin'):'Grayling: stocked in 2021 and 2022, but a 2023 net survey didn\'t list any.',('Hermit Lake','Custer'):'Grayling: on CPW\'s 2021 stocking plan, and scheduled again for 2023.',
 ('Rainbow Lake','Custer'):'Grayling: a Rainbow Lake is on CPW\'s 2021 stocking plan, and this is the likely one.',('Urad Mine Lake','Clear Creek'):'Grayling: reported stocked by CPW in 2023 and 2024.'}
S=json.load(open(D+'spots.json')); n=0
for x in S:
    t=A.get((x['n'],x.get('co')))
    if t and x['t']=='Water Body': x['sp']=sorted(set(x['sp'])|{G}); x['fx']=t; n+=1
assert n==len(A),n; json.dump(S,open(D+'spots.json','w'),separators=(',',':'),ensure_ascii=False)
L=json.load(open(D+'lakes.json')); l=next(l for l in L if l['id']=='big-creek-lakes'); G in l['sp'] or l['sp'].append(G); json.dump(L,open(D+'lakes.json','w'),separators=(',',':'),ensure_ascii=False)
F=json.load(open(D+'fish.json')); w=F['w']['big-creek-lakes']
if not any(f[0]=='grayling' for f in w['f']): w['f'].append(['grayling',1,'']); w['n'].append(['CPW stocked grayling here in 2020 (7,380 fish) and 2021 (20,831 fish), about an inch long.',''])
json.dump(F,open(D+'fish.json','w'),separators=(',',':'),ensure_ascii=False)
