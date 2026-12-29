import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY']
G=['exactly 120 BPM','D minor','instrumental','one catchy memorable six note hook melody repeated in every section','clean premium mix, 4/4','starts exactly on the first beat','same tempo throughout']
NG=['vocals','singing','harsh distortion','tempo change','fade out','fade in','ambient intro','dubstep']
V=[('massive cinematic hip-hop drop: the same six note hook played by huge brass and orchestral strings, deep 808 bass, hard punchy drums, wide stadium sound, from the very first beat'),
('explosive modern phonk-free trap orchestra: the same six note hook on giant choir-like synth brass and pizzicato strings, booming kick and snare, wide epic, from the very first beat'),
('huge funky big-beat breakbeat: the same six note hook on fat brass section and electric guitar, live stadium drums, driving bass, exciting, from the very first beat')]
def um(i):
    sec=[dict(section_name='Elevator music',positive_local_styles=['light bossa nova elevator music: vibraphone plays the six note hook, soft brushed drums, upright bass, quiet and polite, a little funny'],negative_local_styles=['epic','loud'],duration_ms=4000,lines=[]),
         dict(section_name='Doors open',positive_local_styles=[V[i%3]],negative_local_styles=['bossa nova','quiet','build up'],duration_ms=10000,lines=[])]
    c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=G,negative_global_styles=NG,sections=sec))
    for z in(1,2):
        r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
        try:x=urllib.request.urlopen(r,timeout=170).read();open(f'm/e{i}.mp3','wb').write(x);print(i,len(x)//1000,'KB',flush=True);return
        except urllib.error.HTTPError as e:print(i,e.code,e.read()[:200].decode(errors='replace'))
        except Exception as e:print(i,type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,range(6)))
