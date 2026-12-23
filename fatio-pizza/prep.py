# corta pausas longas da locução e gera tempos por palavra
import json,subprocess,numpy as np,re,soundfile as sf
a=json.load(open('vo/lB.json'));ch=a['characters'];s=a['character_start_times_seconds'];e=a['character_end_times_seconds']
W=[];cur=None;br=False
for c,x,y in zip(ch,s,e):
  if c=='[':br=True
  if not br and not c.isspace():
    if cur is None:cur=[c,x,y]
    else:cur[0]+=c;cur[2]=y
  elif cur: W.append(cur);cur=None
  if c==']':br=False
if cur:W.append(cur)
json.dump(W,open('vo/words_raw.json','w'))
print(' '.join(f'{w}@{x:.2f}-{y:.2f}' for w,x,y in W))
