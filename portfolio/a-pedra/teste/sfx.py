import os,json,urllib.request,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY'];os.makedirs('b',exist_ok=True)
X=dict(luz=(1.6,'Large vintage stage spotlight switching on, one heavy electrical relay clunk followed by a faint warm hum, big empty studio, realistic recording, no music, no voice'),
neon=(.9,'Small neon sign tube flickering on once, short delicate electric buzz and glass tick, close microphone, realistic recording, no music, no voice'))
def g(a):
    n,i=a;r=urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192',json.dumps(dict(text=X[n][1],duration_seconds=X[n][0],prompt_influence=(.45,.6,.75,.6)[i])).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:open(f'b/{n}_{i}.mp3','wb').write(urllib.request.urlopen(r,timeout=60).read())
    except Exception as e:print(n,i,e)
with cf.ThreadPoolExecutor(2) as x:list(x.map(g,[(n,i) for n in X for i in range(4)]))
