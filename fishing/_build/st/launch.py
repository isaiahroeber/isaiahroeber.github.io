"""Update the page's wording and the offline file list for the states that are live. Usage: python3 launch.py UT ID ... (after CO and WY)"""
import re,sys,os
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); L=['CO','WY']+sys.argv[1:]; N={'CO':'Colorado','WY':'Wyoming','UT':'Utah','ID':'Idaho','MT':'Montana'}
ns=[N[x] for x in L]; names=', '.join(ns[:-1])+' and '+ns[-1]; pat=r'Colorado(?:, (?:Wyoming|Utah|Idaho|Montana))* and (?:Wyoming|Utah|Idaho|Montana)'
p=F+'/index.html'; s=open(p).read()
s=re.sub(pat,names,s)
s=s.replace("Wyoming's comes from BLM: yellow","In the other states it comes from BLM: yellow").replace('orange is the reservation. Bright green outlines are Wyoming Game and Fish access areas.','orange is a reservation. Bright green outlines are state fishing access areas.')
s=re.sub(r"(<li><b>Public land</b>.*?Posted signs win\.).*?</li>",lambda m:m.group(1)+' Stream access law is different in each state. Every river\u2019s Access tab says what applies there.</li>',s)
s=s.replace('many Wyoming waters have no public gauge','many rivers have no public gauge')
rib=[x for x,k in(('Wyoming\u2019s hold more pounds of trout per mile','WY'),('Utah\u2019s are picked by its Blue Ribbon council','UT'),('Montana\u2019s come from the state\u2019s fishery ratings','MT')) if k in L]
s=re.sub(r"<li><b>Ribbon streams</b>.*?</li>",'<li><b>Ribbon streams</b>: darker, thicker blue lines are the better trout streams. '+'. '.join(rib)+'.</li>',s)
reg={'CO':'Colorado\u2019s are CPW\u2019s special regs as of December 2026, and new ones start April 1.','WY':'Wyoming\u2019s and Utah\u2019s are the 2027 rules, which start January 1.' if 'UT' in L else 'Wyoming\u2019s are the 2027 rules, which start January 1.','UT':'','ID':'Idaho\u2019s are the 2025\u20132027 rules.','MT':'Montana\u2019s are the 2026 rules, good through February 28, 2027.'}
s=re.sub(r"<li><b>Regulations:</b>.*?</li>",'<li><b>Regulations:</b> '+' '.join(reg[x] for x in L if reg[x])+' They\u2019re reworded to be short. National parks and reservations have their own permits. Check the official rules before you keep a fish.</li>',s)
open(p,'w').write(s)
p=F+'/manifest.webmanifest'; s=open(p).read(); open(p,'w').write(re.sub(pat,names,s))
p=F+'/sw.js'; s=open(p).read(); v=int(re.search(r"V = 'v(\d+)'",s).group(1)); s=s.replace(f"'v{v}'",f"'v{v+1}'",1); base=re.search(r"\n(  'data/wy/waters\.json'.*?)\n",s).group(1)
for x in L[2:]:
    if f"data/{x.lower()}/" not in s: s=s.replace("\n  'https://cdnjs","\n"+base.replace('data/wy/',f'data/{x.lower()}/')+"\n  'https://cdnjs",1)
open(p,'w').write(s); print(names,'v',v+1)
