import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY']
c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=['exactly 100 BPM','A minor','instrumental','8-bit chiptune video game victory theme, NES square wave lead, bouncy triangle bass, crisp noise drums','one simple memorable five note melody (A C E D C)','clean mix, 4/4','starts exactly on the first beat'],negative_global_styles=['vocals','singing','harsh noise','distortion','tempo change','fade out','fade in','ambient intro'],
 sections=[dict(section_name='Level start',positive_local_styles=['full energy from the very first beat','strong accents on beat one and beat three','joyful'],negative_local_styles=['slow','intro'],duration_ms=9600,lines=[])]))
def um(i):
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:x=urllib.request.urlopen(r,timeout=110).read();open(f'so/j{i}.mp3','wb').write(x);print(i,len(x)//1000,'KB',flush=True)
    except urllib.error.HTTPError as e:print(i,e.code,e.read()[:300].decode(errors='replace'))
    except Exception as e:print(i,type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,range(4)))
