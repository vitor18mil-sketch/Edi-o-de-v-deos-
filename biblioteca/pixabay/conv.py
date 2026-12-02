import json,os,subprocess,concurrent.futures as cf,sys
OUT=sys.argv[1]
jobs=json.load(open('jobs.json'))
cnt={}
plan=[]
for c,i,u,page,tags,dur in jobs:
    cnt[c]=cnt.get(c,0)+1
    name=f"{c.split('_',1)[1]}_{cnt[c]:02d}_pxb{i}.mp4"
    plan.append((c,i,page,tags,os.path.join(OUT,c,name)))
def go(p):
    c,i,page,tags,out=p; os.makedirs(os.path.dirname(out),exist_ok=True)
    r=subprocess.run(["ffmpeg","-y","-v","error","-i",f"raw/{i}.mp4","-t","20","-an",
      "-vf","scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,setsar=1,format=yuv420p",
      "-c:v","libx264","-preset","medium","-crf","20","-profile:v","high","-movflags","+faststart",out],capture_output=True,text=True)
    return r.returncode,r.stderr[-200:]
with cf.ThreadPoolExecutor(4) as ex: res=list(ex.map(go,plan))
print([ (p[1],r) for p,r in zip(plan,res) if r[0]!=0])
json.dump(plan,open('plan.json','w'))
