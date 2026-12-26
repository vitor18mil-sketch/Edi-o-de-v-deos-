import json,sys,os,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as T
def g(url,p):
    os.makedirs(os.path.dirname(p) or '.',exist_ok=True)
    if not os.path.exists(p):open(p,'wb').write(u.urlopen(u.Request(url,headers={'User-Agent':'curl/8'}),timeout=40).read())
def um(n):
    try:
        d=json.loads(u.urlopen(u.Request('https://api.polyhaven.com/files/'+n,headers={'User-Agent':'curl/8'}),timeout=30).read());k=d['gltf']['1k']['gltf'];g(k['url'],f'{n}/{n}.gltf');[g(v['url'],f'{n}/{p}') for p,v in k['include'].items()];return n,'ok'
    except Exception as e:return n,repr(e)
print(list(T(6).map(um,sys.argv[1:])))
