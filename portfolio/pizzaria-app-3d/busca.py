import requests,json,time
from concurrent.futures import ThreadPoolExecutor as T
Q=dict(impressora=('receipt printer','0.5 TO 12'),carimbo=('rubber stamp','0.1 TO 4'),corta=('knife cutting bread','0.2 TO 8'),papel=('paper tear','0.1 TO 4'),prato=('plate put on table','0.1 TO 4'))
def pega(p):
    for n in range(4):
        r=requests.get('https://freesound.org/apiv2/search/text/',params=p,timeout=20)
        if r.ok and r.text[:1]=='{':return r.json().get('results',[])
        time.sleep(1.5*(n+1))
    print('falhou',p['query'],r.status_code);return []
def b(k):
    q,d=Q[k];o=[]
    for i,x in enumerate(pega(dict(format='json',query=q,filter=f'license:"Creative Commons 0" duration:[{d}]',sort='score',fields='id,name,duration,license,username,previews,url,num_downloads',page_size=6))):
        try:open(f'b/{k}_{i}.mp3','wb').write(requests.get(x['previews']['preview-hq-mp3'],timeout=40).content);o.append((f'{k}_{i}',x))
        except Exception as e:print(k,i,e)
    return o
with T(3) as t:R=dict(x for l in t.map(b,Q) for x in l)
json.dump({k:{a:v[a] for a in('id','name','duration','license','username','url')} for k,v in R.items()},open('fonte.json','w'),indent=0,ensure_ascii=False)
