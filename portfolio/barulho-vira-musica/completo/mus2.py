import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY']
NG=['vocals','singing','lyrics','chant','clipping','harsh noise','intro','slow build','fade in','tempo change','key change']
G=['exactly 120 BPM','D minor','instrumental','modern commercial product film','clean punchy mix','tight groove','4/4','starts at full energy on the very first beat']
V=dict(rock=['energetic rock','crunchy electric guitar riff hook','live acoustic drum kit','picked electric bass','straight eighth notes'],
samba=['joyful brazilian samba','cavaquinho rhythmic strumming','pandeiro and tamborim','surdo on beat two','cuica accents','agogo'],
eletro=['festival electronic dance','bright supersaw synth hook','four on the floor kick','sidechained pads','arpeggiated synth'])
def um(a):
    k,i=a;c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=G+V[k],negative_global_styles=NG,sections=[dict(section_name='Drop',positive_local_styles=['full groove from the first beat','hook immediately'],negative_local_styles=['intro','quiet','build up'],duration_ms=14000,lines=[])]))
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:x=urllib.request.urlopen(r,timeout=100).read();open(f'm2/{k}_{i}.mp3','wb').write(x);print(k,i,len(x)//1000,'KB',flush=True)
    except urllib.error.HTTPError as e:print(k,e.code,e.read()[:200].decode(errors='replace'))
    except Exception as e:print(k,type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,[(k,i) for i in(0,1) for k in V]))
