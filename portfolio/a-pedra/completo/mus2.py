import sys;src=open('mus.py').read();exec(src[:src.index("def um(k)")])
g,a,b=M['cordas']
V=dict(A=(['same heavy hip-hop drums and dramatic low cello riff, slow and powerful','one deep taiko accent every two beats'],['one enormous final taiko and low string hit on the very first beat','then a long dark cello note ringing out in huge reverb, no drums']),
B=(['deep taiko, contrabass ostinato and hard snare with long reverb','cello melody rising step by step, growing intensity'],['gigantic final hit on the very first beat','low strings sustain and slowly decay in a cathedral reverb']),
C=(['minimal heavy kick and cracking snare, dark bowed cello riff, wood percussion','builds a little every bar'],['massive final impact on the very first beat','single contrabass drone fading naturally in deep reverb']))
def um(k):
    d,e=V[k];c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=G+g,negative_global_styles=[x for x in NG if x!='fade out'],sections=[sec('Drive',d+['full energy from the first beat'],['intro','quiet','build up'],8000),sec('Final hit',e,['snare','hats','new melody'],6000)]))
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:x=urllib.request.urlopen(r,timeout=90).read();open(f'm/cont_{k}.mp3','wb').write(x);print(k,len(x)//1000,'KB',flush=True)
    except urllib.error.HTTPError as e:print(k,e.code,e.read()[:200].decode(errors='replace'))
    except Exception as e:print(k,type(e).__name__)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,V))
