import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY']
NG=['vocals','singing','lyrics','tabla','sitar','clipping','harsh noise','distortion','tempo change','long intro','fade out','cheesy stock music','EDM']
S=lambda n,p,q,d:dict(section_name=n,positive_local_styles=p,negative_local_styles=q,duration_ms=d,lines=[])
V=dict(v=['exactly 112 BPM','E minor','instrumental','minimal percussive hip hop, plucked nylon string guitar and Brazilian hand percussion (pandeiro, agogo, woodblock), wide reverb','every note is short, separated and very rhythmic, lots of space between hits','premium brand film, clean punchy mix','4/4'],
 p=['exactly 112 BPM','D minor','instrumental','sampled dusty jazz piano stabs and plucked double bass over hip hop percussion, finger snaps, rim clicks, big reverb','stop-start rhythm with crisp isolated hits, playful and confident','premium brand film, clean punchy mix','4/4'])
SE=[S('Pieces',['starts immediately on the first beat with single plucked notes and wood percussion hits on eighth notes','sparse, curious, no bass drum'],['pad','full drums'],4267),
S('Putting together',['same plucked motif, steady groove of hand percussion and snaps, light kick','a clear accent on the first beat of every bar'],['heavy bass'],8533),
S('Faster',['percussion gets busier with sixteenth note rolls','motif climbs, rising tension, stutter edits at the very end'],['ambient'],6400),
S('Now it is whole',['huge drop on the first beat: deep warm 808 bass, full hip hop drums and claps','same plucked motif at its fullest, wide and emotional','ends with a final hit and reverb tail'],['quiet','sparse'],7000)]
def um(a):
    k,i=a;c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=V[k],negative_global_styles=NG,sections=SE))
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:x=urllib.request.urlopen(r,timeout=115).read();open(f'm/{k}{i}.mp3','wb').write(x);print(k,i,len(x)//1000,'KB',flush=True)
    except urllib.error.HTTPError as e:print(k,e.code,e.read()[:300].decode(errors='replace'))
    except Exception as e:print(k,type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,[(k,i) for i in(0,1) for k in ("v",)]))
