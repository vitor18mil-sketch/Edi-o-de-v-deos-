import json,math,subprocess,sys
eo=lambda x:1-(1-min(1,max(0,x)))**4
def seq(n,t0,t1,s0,s1,d,rate):
  F=[]
  for i in range(n):
    x=eo(i/30/d);F.append([i,round(t0+(t1-t0)*x,3),round(s0+(s1-s0)*x+rate*i/30,3)])
  return F
J=[dict(kind='photo',name=k,w=1000,h=1000,spp=12,out=f'r3/s_{k}',frames=[[0,30,15],[1,0,0]]) for k in('pepp','oliv','burr','toma')]
J+=[dict(kind='photo',name='marg',w=1000,h=1000,spp=10,out='r3/marg',frames=seq(118,68,30,-150,0,1.0,9))]
J+=[dict(kind='photo',name='pepp',w=1000,h=1000,spp=10,out='r3/pepp',frames=seq(100,68,28,150,0,1.0,-9))]
J+=[dict(kind='layer',name=k,w=1000,h=760,spp=8,out='r3/'+k,frames=[[i,60,round(20+10*i/30,3)] for i in range(168)]) for k in('dough','sauce','cheese','pepp','basil')]
J[-2]['out']='r3/pepl'
for j in J:
  n=len(j['frames'])
  if n>10: j['frames']=[f for f in j['frames'] if f[0]%3==0 or f[0]==n-1 or (j['kind']=='photo' and f[0]<24)]
# teste rapido primeiro
if sys.argv[1]=='t': J=J[-5:];[j.update(frames=j['frames'][:1]) for j in J]
from concurrent.futures import ThreadPoolExecutor as T
def go(j):
  j['thr']=1;r=subprocess.run(['python3','bl.py',json.dumps(j)],capture_output=True,text=True);print(j['out'],r.returncode,len(j['frames']),r.stderr[-300:] if r.returncode else '',flush=True)
with T(5 if sys.argv[1]=='t' else 4) as e:list(e.map(go,J))
