import os,json,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY'];os.makedirs('m',exist_ok=True)
G=['instrumental cinematic hip-hop trailer','exactly 90 BPM','4/4','huge deep reverb','film score quality, wide, powerful, premium','constant tempo','original composition']
NG=['vocals','singing','choir words','fade in','fade out','tempo change','cheesy','EDM','rock','comedy']
M=dict(orbita=(['deep space atmosphere','analog synth and low brass'],['low sub drone and one slow deep pulse per beat','thin high glassy tone rising in tension','no drums'],['massive low brass and sub impact on the very first beat','slow heavy kick and cracking snare with long reverb','bold simple three-note brass motif']),
cordas=(['dark cellos and contrabass','organic wood and stone percussion'],['tense low cello tremolo growing','single deep taiko hit on each beat','no snare, no hats'],['enormous taiko and string hit on the very first beat','heavy hip-hop drums, dramatic cello riff']),
piano=(['lonely felt piano and huge sub bass','mysterious, elegant, ironic grandeur'],['sparse low piano notes with long echo','rising airy tension, no drums'],['giant sub and piano hit on the very first beat','slow hard hip-hop beat with claps, dramatic strings']))
sec=lambda n,p,neg,ms:dict(section_name=n,positive_local_styles=p,negative_local_styles=neg,duration_ms=ms,lines=[])
def um(k):
    g,a,b=M[k];c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=G+g,negative_global_styles=NG,sections=[sec('Tension',a,['drums','snare','full beat'],3333),sec('Reveal',b+['full energy from the first beat'],['build up','quiet'],8000)]))
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:b=urllib.request.urlopen(r,timeout=100).read();open(f'm/{k}.mp3','wb').write(b);print(k,len(b)//1000,'KB',flush=True)
    except urllib.error.HTTPError as e:print(k,e.code,e.read()[:200].decode(errors='replace'))
    except Exception as e:print(k,type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,M))
