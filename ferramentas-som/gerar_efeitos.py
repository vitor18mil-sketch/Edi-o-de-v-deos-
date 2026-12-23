import os,json,urllib.request,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY'];R=', close microphone, clean professional foley recording, dry, no music, no voice'
S=dict(
giro=(2.5,'Car wheel spinning fast on a hub in a garage then slowing down, soft rubber and air whirr, low rumble'),
chiado=(1.6,'Worn car disc brakes squealing as a car slowly comes to a stop, realistic metal brake squeal'),
tranco=(.8,'Heavy car wheel stops abruptly, single deep suspension thunk with slight metal rattle'),
parafusa=(1.2,'Pneumatic impact wrench burst loosening a car wheel lug nut, fast rattling hammering'),
porcas=(1.0,'A few steel lug nuts dropping and bouncing on a concrete garage floor'),
tiraroda=(1.0,'Heavy car wheel pulled off the hub, rubber and metal scrape and thud'),
desmonta=(1.2,'Heavy mechanical metal parts separating, solid steel clunk followed by a short airy movement'),
clique=(.5,'Single small crisp ratchet click of a metal hand tool'),
ar=(.7,'Short soft deep whoosh of a heavy object passing by, cinematic, smooth'),
ar2=(.6,'Quick clean airy swish transition, soft, subtle'),
cai=(1.0,'Rusty steel brake pad dropped on a metal workbench, one heavy thud, short ring'),
nova=(.8,'New solid metal car part placed firmly on a workbench, one clean satisfying clack'),
encaixa=(.6,'Metal brake pad snapping into its bracket, one crisp solid mechanical click clack'),
pinca=(.8,'Heavy steel brake caliper seating into place, one solid deep metal clunk'),
roda=(1.0,'Heavy car wheel with tire slammed onto the hub, one deep powerful thump with rubber and metal'),
torque=(.6,'Torque wrench click, two crisp metal clicks'),
pneu=(1.0,'Car tire bouncing once on concrete floor, deep rubber thump'),
toque=(.5,'Soft modern interface pop, short warm tap'))
def g(a):
    n,i=a;o=f'b/{n}_{i}.mp3'
    if os.path.exists(o):return
    d,t=S[n];r=urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192',json.dumps(dict(text=t+R,duration_seconds=max(.5,d),prompt_influence=(.45,.6,.75,.6)[i])).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:b=urllib.request.urlopen(r,timeout=60).read();open(o,'wb').write(b)
    except Exception as e:print(o,e,getattr(e,'read',lambda:b'')()[:150])
if __name__=='__main__':
    with cf.ThreadPoolExecutor(4) as x:list(x.map(g,[(n,i) for n in S for i in range(4)]))
    print(len(os.listdir('b')),'arquivos')
