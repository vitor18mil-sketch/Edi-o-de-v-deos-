import json,sys,os,urllib.request as u
from concurrent.futures import ThreadPoolExecutor as X
def g(l):return u.urlopen(u.Request(l,headers={'User-Agent':'render-script/1.0'}),timeout=100).read()
def mod(n,r,fora=()):
    d=json.loads(g('https://api.polyhaven.com/files/'+n))['gltf'][r]['gltf'];b=f'a/{n}_{r}/';J=[(b+n+'.gltf',d['url'])]+[(b+k,v['url']) for k,v in d['include'].items() if '..' not in k and not k.startswith('/')]
    def um(a):
        os.makedirs(os.path.dirname(a[0]),exist_ok=True)
        if not os.path.exists(a[0]):open(a[0],'wb').write(g(a[1]))
    with X(4) as x:list(x.map(um,J))
    print(n,r,sum(os.path.getsize(a) for a,_ in J)//1000,'KB',flush=True)
if __name__=='__main__':
    for a in sys.argv[2:]:
        try:mod(a,sys.argv[1])
        except Exception as e:print(a,e)
