import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY'];H={'xi-api-key':K,'Content-Type':'application/json'}
def mus(n,pos,neg):
    c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=['exactly 120 BPM','A minor','instrumental','4/4','clean elegant mix']+pos,negative_global_styles=['vocals','clipping','harsh noise','distortion','long intro','tempo change']+neg,sections=[dict(section_name='Main',positive_local_styles=['starts immediately at full presence on the first beat'],negative_local_styles=['build up'],duration_ms=10000,lines=[])]))
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),H);open(f'm/{n}.mp3','wb').write(urllib.request.urlopen(r,timeout=110).read());print(n,flush=True)
AZ=(['deep underwater ambient','warm wide analog pads','slow felt piano, long sustained notes','soft sub bass','low-passed, submerged, peaceful'],['drums','percussion','hi-hat','fast notes','bright'])
VE=(['racing sprint energy','tight dry live drum kit with fast sixteenth hi-hats','picked electric bass ostinato','short staccato strings','handclaps on two and four'],['ambient','pads','slow','lead melody','cymbal wash'])
def um(a):
    try:mus(*a)
    except urllib.error.HTTPError as e:print(a[0],e.code,e.read()[:200])
    except Exception as e:print(a[0],type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,[('az0',*AZ),('az1',*AZ),('ve0',*VE),('ve1',*VE)]))
