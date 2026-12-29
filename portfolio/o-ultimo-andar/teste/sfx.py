import os,json,urllib.request,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY'];R=', clean professional recording, no music, no voice'
S=dict(botao=(.5,'One firm press of a big metal elevator button, solid tactile mechanical click, close'),
ding=(1.5,'Single elegant elevator arrival chime, one clear bell ding with natural ring'),
porta=(1.2,'Heavy steel elevator doors sliding open quickly, smooth metallic rolling and air, ending with a soft thunk'),
fecha=(1.0,'Heavy steel elevator doors sliding closed quickly, ending with one solid metal thud'),
lava=(3.,'Violent volcano lava fountain erupting very close, deep roar with crackling and splattering molten rock'),
neve=(2.5,'Strong cold winter wind gust blowing through snowy trees, close, natural'),
nuvem=(2.5,'Huge soft high altitude wind, airy, wide open sky, deep and smooth'),
motor=(3.,'Inside a moving elevator cabin, low electric motor hum with subtle metal vibration'))
def g(a):
    n,i=a;o=f's/{n}_{i}.mp3';d,t=S[n];r=urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192',json.dumps(dict(text=t+R,duration_seconds=d,prompt_influence=(.45,.6,.75,.6)[i])).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    for z in(1,2):
        try:b=urllib.request.urlopen(r,timeout=60).read();open(o,'wb').write(b);return
        except Exception as e:q=e
    print(o,q,getattr(q,'read',lambda:b'')()[:150])
with cf.ThreadPoolExecutor(2) as x:list(x.map(g,[(n,i) for n in S for i in range(4)]))
