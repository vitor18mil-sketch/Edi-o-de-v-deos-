# 3 efeitos (ElevenLabs), 4 opcoes de cada.  efeitos.py PASTA
import os,sys,json,urllib.request as u
O=sys.argv[1];os.makedirs(O,exist_ok=True);K=os.environ['ELEVENLABS_API_KEY'];R=', realistic clean field recording, no music, no voice'
S=dict(bolhas=(6,'Gentle aquarium air bubbles rising in a quiet fish tank, close, soft and delicate'),
saida=(3.5,'Large mass of water bursting out through an opening and splashing, one big smooth water surge followed by falling droplets on a wooden floor'),
fundo=(7,'Underwater ambience, hydrophone recording, deep muffled water movement with soft distant bubbles, calm'))
for n,(d,t) in S.items():
    for i in range(4):
        o=f'{O}/{n}_{i}.mp3'
        if os.path.exists(o):continue
        try:b=u.urlopen(u.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192',json.dumps(dict(text=t+R,duration_seconds=d,prompt_influence=(.4,.55,.7,.55)[i])).encode(),{'xi-api-key':K,'Content-Type':'application/json'}),timeout=60).read();open(o,'wb').write(b)
        except Exception as e:print(o,e,getattr(e,'read',lambda:b'')()[:200])
print(sorted(os.listdir(O)))
