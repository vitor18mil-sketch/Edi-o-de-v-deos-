import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY'];os.makedirs('m',exist_ok=True)
NG=['vocals','singing','lyrics','clipping','harsh noise','distortion','tempo change','long intro','fade out','cinematic trailer cliche']
S=lambda n,p,q,d:dict(section_name=n,positive_local_styles=p,negative_local_styles=q,duration_ms=d,lines=[])
V=dict(a=['exactly 120 BPM','A minor','instrumental','modern playful design film score','clean elegant mix','one simple four note motif repeated in every section with a different instrument','4/4'],
b=['exactly 120 BPM','A minor','instrumental','stylish left field hip hop and electronic product film','clean punchy mix','one simple motif shared by all sections','4/4'])
SE=[S('Floating',['dreamy music box and soft celesta motif','weightless airy','gentle, slightly odd','no drums'],['drums','bass drop'],4000),
S('Red sprint',['sudden driving tight dry drums from the very first beat','fast sixteenth hi-hats','punchy picked bass','urgent, athletic, racing'],['slow','ambient','pads'],4000),
S('Blue deep',['drums disappear into deep underwater warm pads','slow long felt piano notes of the same motif','soft sub bass','calm, wide, submerged low-pass feeling'],['drums','fast'],10000)]
def um(a):
    k,i=a;c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=V[k],negative_global_styles=NG,sections=SE))
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:x=urllib.request.urlopen(r,timeout=110).read();open(f'm/{k}{i}.mp3','wb').write(x);print(k,i,len(x)//1000,'KB',flush=True)
    except urllib.error.HTTPError as e:print(k,e.code,e.read()[:300].decode(errors='replace'))
    except Exception as e:print(k,type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,[(k,i) for i in(0,1) for k in V]))
