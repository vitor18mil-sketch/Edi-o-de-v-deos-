import os,json,urllib.request,concurrent.futures as cf
P=["Instrumental only. 120 BPM, constant tempo. Premium hair salon commercial, warm modern pop-house groove: soft punchy kick, crisp finger snaps, round deep bass, warm Rhodes chords, airy plucks, feminine, elegant and confident, polished professional mix. Groove starts immediately from the first second. A short breath with drums dropping out around second 14, full groove returns at second 15. No vocals.","Instrumental only. 120 BPM, constant tempo. Luxury beauty brand ad, chic minimal nu-disco: funky clean guitar, warm electric bass, tight claps, silky strings accents, bright and sunny but sophisticated, broadcast quality mix. Groove starts immediately from the first second, no intro, no vocals."]
def g(i):
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(dict(prompt=P[i],music_length_ms=22000,force_instrumental=True,model_id='music_v1')).encode(),{'xi-api-key':os.environ['ELEVENLABS_API_KEY'],'Content-Type':'application/json'})
    try:open(f'm/sal{i}.mp3','wb').write(urllib.request.urlopen(r,timeout=100).read())
    except Exception as e:print(i,e,getattr(e,'read',lambda:b'')()[:300])
with cf.ThreadPoolExecutor(2) as x:list(x.map(g,[0,1]))
