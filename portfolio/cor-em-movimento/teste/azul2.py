import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY'];H={'xi-api-key':K,'Content-Type':'application/json'}
def mus(n,pos,neg):
    c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=['exactly 120 BPM','A minor','instrumental','4/4','clean elegant mix']+pos,negative_global_styles=['vocals','clipping','harsh noise','distortion','long intro','tempo change']+neg,sections=[dict(section_name='Main',positive_local_styles=['starts immediately at full presence on the first beat'],negative_local_styles=['build up'],duration_ms=10000,lines=[])]))
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),H);open(f'm/{n}.mp3','wb').write(urllib.request.urlopen(r,timeout=110).read());print(n,flush=True)
P1=(['intimate felt piano in the middle register','slow sparse four note motif, one note per beat','airy glassy pads','peaceful, floating underwater','wide soft reverb'],['drums','percussion','hi-hat','fast notes','sub bass heavy','boomy'])
P2=(['soft celesta and felt piano playing the same slow motif','warm mellotron strings in the middle register','dreamy ocean calm','long reverb tails'],['drums','percussion','fast notes','boomy bass','dark drone'])
def um(a):
    try:mus(*a)
    except Exception as e:print(a[0],type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,[('az2',*P1),('az3',*P2),('az4',*P1),('az5',*P2)]))
