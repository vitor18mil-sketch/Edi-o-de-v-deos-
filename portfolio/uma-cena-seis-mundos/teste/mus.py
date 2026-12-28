import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY']
NG=['vocals','singing','lyrics','clipping','harsh noise','distortion','tempo change','fade out','cheesy stock music']
S=lambda n,p,q,d:dict(section_name=n,positive_local_styles=p,negative_local_styles=q,duration_ms=d,lines=[])
G=['exactly 100 BPM','A minor','instrumental','one simple memorable five note melody (A C E D C) repeated in every section, each section plays the same melody in a different film genre style','premium film score, clean mix, wide reverb','4/4','every section starts exactly on the first beat of a bar']
SE=[S('Suspense',['dark thriller score: very low sustained cello and sub drone, the five note melody on a single distant felt piano, ticking muted pizzicato, tension','a deep soft boom on beat one and a single low piano note on beat three'],['drums','bright','happy'],9600),
S('Sport broadcast',['sudden switch to a triumphant live sports broadcast theme: big stadium drums, handclaps, brass stabs and electric guitar playing the same five note melody','huge energy, strong hit on beat one and beat three'],['ambient','slow','sad'],9600)]
def um(i):
    c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=G,negative_global_styles=NG,sections=SE))
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:x=urllib.request.urlopen(r,timeout=110).read();open(f'so/m{i}.mp3','wb').write(x);print(i,len(x)//1000,'KB',flush=True)
    except urllib.error.HTTPError as e:print(i,e.code,e.read()[:300].decode(errors='replace'))
    except Exception as e:print(i,type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,range(4)))
