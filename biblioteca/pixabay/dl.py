import json,os,subprocess,concurrent.futures as cf,sys
sys.path.insert(0,'.'); from sel import SEL
d=json.load(open('found.json'))
os.makedirs('raw',exist_ok=True)
jobs=[]
for c,ids in SEL.items():
    for i in ids:
        v=d[str(i)]; rs=sorted(v['vids'].values(),key=lambda r:r['width'])
        r=next((r for r in rs if r['width']>=1080),rs[-1])
        jobs.append((c,i,r['url'],v))
def go(j):
    c,i,u,v=j; p=f"raw/{i}.mp4"
    if not (os.path.exists(p) and os.path.getsize(p)>50000):
        subprocess.run(["curl","-s","-L","-A","curl/8","-m","600","-o",p,u])
    return os.path.exists(p) and os.path.getsize(p)>50000
with cf.ThreadPoolExecutor(8) as ex: ok=list(ex.map(go,jobs))
print(sum(ok),"/",len(jobs)); print([j[1] for j,o in zip(jobs,ok) if not o])
json.dump([[c,i,u,v['page'],v['tags'],v['dur']] for (c,i,u,v),o in zip(jobs,ok) if o],open('jobs.json','w'))
