import gera,concurrent.futures as cf,os,json,urllib.request
B="Instrumental only. Exactly 120 BPM, constant tempo, 4/4. For a narrated beauty salon commercial with a female voice over, so leave the midrange open. "
Z=" Polished professional mix that sounds full on phone speakers. No vocals."
P={'t0':B+"Starts immediately with soft felt piano and warm pad, intimate, light pulse for 8 seconds, then acoustic pop groove with finger snaps, warm bass and gentle nylon guitar opens up, builds to a bright emotional lift at 24 seconds, ends with a final sustained chord at 34 seconds."+Z,
't1':B+"Elegant organic house, plucked acoustic guitar motif and soft kick from the first second, warm round bass, airy textures, hopeful and feminine, small breakdown at 23 seconds then an uplifting last section, clear final chord."+Z,
't2':B+"Warm acoustic pop, bright piano chords, light handclaps, soft brushed drums, tender and optimistic, sparse for the first 8 seconds, grows gradually, emotional peak at 25 seconds, resolves gently at the end."+Z}
def mu(k):
    if os.path.exists(f'm/{k}.mp3'):return k,'ja'
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(dict(prompt=P[k],music_length_ms=38000,force_instrumental=True,model_id='music_v1')).encode(),{'xi-api-key':gera.K,'Content-Type':'application/json'})
    try:open(f'm/{k}.mp3','wb').write(urllib.request.urlopen(r,timeout=110).read());return k,'ok'
    except Exception as e:return k,str(e)
with cf.ThreadPoolExecutor(3) as x:print(*x.map(mu,P))
