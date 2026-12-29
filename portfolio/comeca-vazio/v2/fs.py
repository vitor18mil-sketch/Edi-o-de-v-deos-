import json,urllib.request,urllib.parse,sys,os
from concurrent.futures import ThreadPoolExecutor as T
Q=dict(quica='ball bounce',quica2='wood knock soft',lamina='sword swish',tecido='flag flap',mergulho='whoosh low',suga='reversed cymbal',papel='card flip')
def g(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'curl/8'}),timeout=30).read()
def f(a):
    k,q=a;u='https://freesound.org/apiv2/search/text/?'+urllib.parse.urlencode(dict(query=q,filter='license:"Creative Commons 0" duration:[0.1 TO 5]',fields='id,name,duration,previews,license,num_downloads',sort='downloads_desc',page_size=8))
    try:r=json.loads(g(u))['results']
    except Exception as e:return k,str(e)
    for i in r:open(f"fs/{k}_{i['id']}.mp3",'wb').write(g(i['previews']['preview-hq-mp3']))
    return k,[(i['id'],i['name'][:40],round(i['duration'],2)) for i in r]
with T(6) as p:
    for r in p.map(f,Q.items()):print(r)
