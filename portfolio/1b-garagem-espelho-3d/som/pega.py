import json,subprocess,time
ids=dict(jato=852533,jato2=532823,aspira=266099,aspira2=154783,pano=540972,luva=97169,escova=564676,escova2=559696,impacto=504626,boom=157245,sub=59540,woosh=683096,woosh2=683101,lama=445968,gotas=543649,brilho=591131,riser=685256,espuma=367182)
ok=[]
for n,i in ids.items():
    for _ in range(4):
        o=subprocess.run(['curl','-s','-m','20',f'https://freesound.org/apiv2/sounds/{i}/?fields=id,name,license,previews,username,url'],capture_output=True,text=True).stdout
        try:d=json.loads(o);assert 'zero' in d['license'];break
        except Exception:d=None;time.sleep(3)
    if not d:print('FALHA',n);continue
    subprocess.run(['curl','-s','-m','30','-o',f'fs/{n}.mp3',d['previews']['preview-hq-mp3']]);ok.append(f"{n}: {d['name']} por {d['username']} - {d['url']} - CC0");time.sleep(1)
open('FICHA-SONS.txt','w').write('Sons do Freesound, licença CC0, baixados em 23/12/2026\n'+'\n'.join(ok)+'\n');print(len(ok),'de',len(ids))
