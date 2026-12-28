import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY']
NG=['vocals','singing','lyrics','clipping','harsh noise','distortion','tempo change','long intro','fade out','cheesy stock music','EDM']
S=lambda n,p,q,d:dict(section_name=n,positive_local_styles=p,negative_local_styles=q,duration_ms=d,lines=[])
V=dict(k=['exactly 100 BPM','D minor pentatonic','instrumental','cinematic hip hop with Japanese koto, wide reverb','warm, elegant, premium brand film, clean punchy mix','one simple memorable koto motif repeated in every section','4/4'],
s=['exactly 100 BPM','D minor','instrumental','modern soulful hip hop remix, shakuhachi flute sample and koto plucks, big reverb','emotional and confident, clean punchy mix, deep but controlled bass','one simple melodic motif shared by every section','4/4'])
SE=[S('Two colours',['solo koto motif from the very first moment','soft warm pad','sense of waiting, something is missing','rising tension at the very end'],['drums','bass'],4800),
S('Sun rises',['big taiko hit on the first beat','full hip hop drums and warm bass enter immediately','koto motif opens up, bright and wide','triumphant'],['quiet','ambient'],4800),
S('Inside the lake',['drums drop out except soft rim clicks','deep watery reverb','gentle koto motif, bell like','calm but still in time'],['loud drums'],4800),
S('Colour returns',['full hip hop drums, taiko accents and warm bass come back on the first beat','koto motif at its fullest','uplifting'],['quiet','ending'],6000)]
def um(a):
    k,i=a;c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=V[k],negative_global_styles=NG,sections=SE))
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:x=urllib.request.urlopen(r,timeout=110).read();open(f'm/{k}{i}.mp3','wb').write(x);print(k,i,len(x)//1000,'KB',flush=True)
    except urllib.error.HTTPError as e:print(k,e.code,e.read()[:300].decode(errors='replace'))
    except Exception as e:print(k,type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,[(k,i) for i in(0,1) for k in V]))
