exec(open('mus.py').read().split('def um')[0])
G=['exactly 112 BPM','E minor','instrumental','hip hop with deep warm 808 bass, big drums, claps, plucked nylon string guitar motif and Brazilian percussion (pandeiro, agogo), wide reverb','premium brand film, clean punchy mix, controlled bass','4/4']
SE=[S('Drop',['full power from the very first beat: 808 bass hit, kick, clap, guitar motif','head-nodding, emotional, confident','no intro'],['quiet','intro','build up'],8571),S('End',['one last huge 808 and guitar hit on the first beat, then only a long reverb tail'],['drums continue'],4286)]
def um(i):
    c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=G,negative_global_styles=NG,sections=SE))
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
    try:x=urllib.request.urlopen(r,timeout=115).read();open(f'm/d{i}.mp3','wb').write(x);print('d',i,len(x)//1000,'KB',flush=True)
    except urllib.error.HTTPError as e:print(e.code,e.read()[:300].decode(errors='replace'))
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,range(3)))
