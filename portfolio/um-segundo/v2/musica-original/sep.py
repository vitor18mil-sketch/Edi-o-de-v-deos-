import os,sys,requests,zipfile,io
from concurrent.futures import ThreadPoolExecutor
K=os.environ['ELEVENLABS_API_KEY']
def um(n):
    if os.path.isdir('st/'+n):return n,'ja'
    r=requests.post('https://api.elevenlabs.io/v1/music/stem-separation?output_format=mp3_44100_192',headers={'xi-api-key':K},files={'file':(n+'.mp3',open(n+'.mp3','rb'),'audio/mpeg')},data={'stem_variation_id':'six_stems_v1'},timeout=110)
    if r.status_code!=200:return n,r.status_code,r.text[:300]
    z=zipfile.ZipFile(io.BytesIO(r.content));nm=[i for i in z.namelist() if '..' not in i and not i.startswith('/')];os.makedirs('st/'+n,exist_ok=True)
    for i in nm:open('st/'+n+'/'+os.path.basename(i),'wb').write(z.read(i))
    return n,nm
with ThreadPoolExecutor(2) as x:
    for r in x.map(um,sys.argv[1:]):print(r,flush=True)
