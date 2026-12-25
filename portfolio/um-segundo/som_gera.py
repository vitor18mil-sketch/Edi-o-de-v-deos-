import os,json,urllib.request,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY']
def post(u,b,o):
    if os.path.exists(o):return
    r=urllib.request.Request('https://api.elevenlabs.io/v1/'+u+'?output_format=mp3_44100_192',json.dumps(b).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:open(o,'wb').write(urllib.request.urlopen(r,timeout=100).read());print('ok',o)
    except Exception as e:print(o,e,getattr(e,'read',lambda:b'')()[:200])
M=["Instrumental, exactly 150 BPM. Cinematic hybrid trailer percussion for a fast montage: tight punchy taiko and low toms, crisp metallic clock-like ticks on sixteenth notes, deep sub pulse, dark distorted bass stabs. Starts immediately at full energy on beat one, no intro. Dry, precise, modern, premium film trailer mix. No vocals, no melody.",
"Instrumental, exactly 150 BPM half-time. Dark modern electronic montage music: hard punchy kick and snare, fast sixteenth hi-hats, gritty analog bass riff, tight and dry, high fashion film energy. Starts immediately at full energy on beat one, no intro. Clean premium mix. No vocals.",
"Instrumental, exactly 150 BPM. Organic cinematic drums, live recorded: big floor toms, snare rolls, hand claps, deep bass hits, driving sixteenth pulse of muted strings. Starts immediately at full energy on beat one, no intro, builds. Premium film mix. No vocals."]
R=', close microphone, clean professional recording, no music, no voice'
F=dict(tique=(.5,'Single tick of a large antique mechanical wall clock, crisp wooden metallic tick'),
abre=(1.0,'Soft deep airy swell as an eye opens in the dark, subtle breath of air, cinematic, intimate'),
sobe=(1.2,'Fast rising reverse cymbal and air suction swell that stops abruptly, cinematic riser'),
bate=(2.0,'One huge deep cinematic impact, tight sub boom with a short metallic top, long low tail'),
fogos=(1.0,'Single firework burst in the night sky, one bang with short crackle'),
turbina=(1.0,'Jet engine turbine spinning up, short powerful whoosh pass'),
gota=(.8,'Single water drop falling into a still pool, clear resonant drip in a cave'))
J=[('music',dict(model_id='music_v1',prompt=m,music_length_ms=10000,force_instrumental=True),f's/mus{i}_{v}.mp3') for i,m in enumerate(M) for v in(0,1)]
J+=[('sound-generation',dict(text=t+R,duration_seconds=d,prompt_influence=(.45,.6,.75,.6)[i]),f's/{n}_{i}.mp3') for n,(d,t) in F.items() for i in range(4)]
with cf.ThreadPoolExecutor(2) as x:list(x.map(lambda a:post(*a),J))
