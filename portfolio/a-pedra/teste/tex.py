import json,sys,os;from baixa import g
from concurrent.futures import ThreadPoolExecutor as X
def um(a):
    n,k,r=a;d=json.loads(g('https://api.polyhaven.com/files/'+n))
    if k not in d:return print('sem',n,k,list(d))
    o=f'a/{n}_{k}.jpg'
    if not os.path.exists(o):open(o,'wb').write(g(d[k][r]['jpg']['url']))
    print(o,os.path.getsize(o)//1000,'KB',flush=True)
with X(4) as x:list(x.map(um,[('moon_rock_02',k,'8k' if k=='Diffuse' else '4k') for k in('Diffuse','nor_gl','Rough','Displacement')]+[(n,k,'4k') for n in('asphalt_02','asphalt_04') for k in('Diffuse','nor_gl','Rough','Displacement')]))
