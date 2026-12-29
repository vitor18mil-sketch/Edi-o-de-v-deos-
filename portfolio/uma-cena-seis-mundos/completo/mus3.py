import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY']
G=['exactly 100 BPM','A minor','instrumental','one simple memorable five note melody (A C E D C)','clean premium mix, 4/4','starts exactly on the first beat','strong accents on beat one and beat three']
NG=['vocals','singing','harsh noise','distortion','tempo change','fade out','fade in','ambient intro','cheesy stock music']
E={'r':('Romance film',['intimate romantic film theme: warm felt piano plays the five note melody, lush soft strings, gentle upright bass','tender, golden hour, emotional from the first beat'],['drums','dark','electronic'],9600),
'd':('Nature documentary',['nature documentary theme: pizzicato strings, marimba, light woodwinds and curious clarinet play the five note melody, soft hand percussion','curious, playful, observing an animal, from the first beat'],['epic drums','sad','electronic'],9600),
'c':('Bright commercial',['upbeat coffee commercial: funky clean guitar, finger snaps and handclaps, round bass, bright brass hits play the five note melody','joyful, catchy, full groove from the very first beat'],['sad','ambient','ukulele','whistling'],9600)}
def um(a):
    n,i=a
    if n=='f':
        sec=[dict(section_name='All genres together',positive_local_styles=['huge finale: orchestra, stadium drums, funky guitar, chiptune square lead and piano all play the five note melody together','maximum energy from the very first beat, a big hit on beat three'],negative_local_styles=['intro','slow'],duration_ms=4800,lines=[]),
         dict(section_name='Elegant resolve',positive_local_styles=['the groove continues lighter and warmer: soft kick, deep bass, felt piano and strings play the same five note melody, confident and elegant'],negative_local_styles=['sad'],duration_ms=4800,lines=[]),
         dict(section_name='Final chord',positive_local_styles=['the melody plays one last time and lands on a warm final chord that rings out with long reverb'],negative_local_styles=['new theme'],duration_ms=6000,lines=[])]
    else:
        t,p,q,d=E[n];sec=[dict(section_name=t,positive_local_styles=p,negative_local_styles=q,duration_ms=d,lines=[])]
    c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=G,negative_global_styles=NG,sections=sec))
    for z in(1,2):
        r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
        try:x=urllib.request.urlopen(r,timeout=150).read();open(f'so/{n}{i}.mp3','wb').write(x);print(n,i,len(x)//1000,'KB',flush=True);return
        except urllib.error.HTTPError as e:print(n,i,e.code,e.read()[:200].decode(errors='replace'))
        except Exception as e:print(n,i,type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,[(n,i) for i in range(3) for n in 'rdcf']))
