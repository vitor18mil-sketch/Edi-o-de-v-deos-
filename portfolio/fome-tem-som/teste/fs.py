import json,urllib.request,urllib.parse,sys,warnings,concurrent.futures as cf,numpy as np,librosa;warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/Edi-o-de-v-deos-/ferramentas-som');import ouvir as o
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read()
L={}
for tipo,qs in dict(chapa=['meat sizzle pan','burger grill','steak frying sizzle','bacon frying'],fogo=['fire whoosh','flame burst','fireball']).items():
    for q in qs:
        d=json.loads(g('https://freesound.org/apiv2/search/?'+urllib.parse.urlencode(dict(query=q,filter='license:"Creative Commons 0" duration:[1 TO 90]',fields='id,name,username,duration,previews,license',page_size=8,sort='downloads_desc'))))
        for r in d.get('results',[]): L[r['id']]=(tipo,r)
def dl(x):
    i,(t,r)=x
    try: open(f'fs/{i}.mp3','wb').write(g(r['previews']['preview-hq-mp3']));return 1
    except Exception as e: return str(e)
with cf.ThreadPoolExecutor(5) as p: print(len(L),[x for x in p.map(dl,L.items()) if x!=1][:3])
json.dump({i:[t,r['name'],r['username'],r['license']] for i,(t,r) in L.items()},open('fs/l.json','w'))
T=o.temb(['meat sizzling and crackling on a hot grill','a big burst of fire, flame whoosh','static noise','rain','synthetic electronic noise']);R=[]
for i,(t,r) in L.items():
    try: y,sr=librosa.load(f'fs/{i}.mp3',sr=48000,duration=20)
    except Exception: continue
    s=T@o.aemb(y[:480000]);k=0 if t=='chapa' else 1
    R.append((t,s[k]-max(s[2:].max(),0)*.5,i,r['name'][:38],r['username'],round(r['duration'],1),np.round(s,2),'pico %.2f fim %.2f n%d'%(lambda m:(m[1],m[2],m[3]))(o.med(y,sr))))
for t in('chapa','fogo'):
    for x in sorted([x for x in R if x[0]==t],key=lambda x:-x[1])[:8]: print(*x)
