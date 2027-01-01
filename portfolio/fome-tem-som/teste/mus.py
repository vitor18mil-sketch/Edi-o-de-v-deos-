import os,json,sys,urllib.request,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY'].strip();D=sys.argv[1]
def post(u,c,o):
    try: open(D+'/'+o,'wb').write(urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/'+u+'?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'}),timeout=110).read());return o
    except Exception as e: return o+' '+str(e)+str(getattr(e,'read',lambda:b'')()[:200])
base=', 96 BPM, instrumental, no vocals, premium food commercial, the full groove hits on the very first beat with no intro, a short drop at 7 seconds then full groove returns, clear final hit, polished modern mix'
P=dict(funk='Gritty heavy funk groove, fat live drums, growling electric bass riff, dirty wah guitar stabs, brass hits',
 blues='Swaggering stomp and clap blues rock, distorted slide guitar riff, huge kick, smoky and hot',
 trap='Dark minimal hip hop beat, deep 808, crisp snare, smoky electric guitar lick, confident and sexy')
R=', close microphone, real kitchen recording, dry, no music, no voice'
E=dict(chapa=(4,'Raw beef burger patty sizzling intensely on a very hot grill, fat crackling and popping'),
 fogo=(2.5,'Grease fire flare up on a barbecue grill, a deep burst of flame roaring up then dying'),
 toca=(1.2,'Raw meat patty placed on a scorching hot grill, sudden loud sizzle'))
J=[('music',dict(prompt=t+base,music_length_ms=15000,force_instrumental=True,model_id='music_v1'),f'mus/{k}.mp3') for k,t in P.items()]
J+=[('sound-generation',dict(text=t+R,duration_seconds=d,prompt_influence=(.45,.6,.75,.6)[i]),f'b/{k}_{i}.mp3') for k,(d,t) in E.items() for i in range(4)]
with cf.ThreadPoolExecutor(4) as x: print(list(x.map(lambda j:post(*j),J)))
