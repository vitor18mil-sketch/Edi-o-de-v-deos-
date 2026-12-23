import gera,concurrent.futures as cf,os,json,urllib.request
gera.S=S=dict(
larga=(.7,'Heavy worn steel brake pad dropped onto a wooden workbench, single solid metallic thud, close mic'),
freia=(1.8,'Worn car brake pads squealing, high metallic screech as the car slows to a stop, realistic recording'),
raspa=(1.2,'Metal scraping on metal, worn brake pad grinding on a disc, slow, close mic'),
lanterna=(.5,'Flashlight click on, small plastic switch, close mic'),
catraca=(1.2,'Ratchet wrench clicking quickly while tightening a bolt, realistic workshop recording, close mic'),
torquimetro=(.8,'Torque wrench reaching torque, two slow turns then one firm click, close mic'),
chavefixa=(1.0,'Steel wrench placed on an engine bolt and turned, metallic clinks, workshop'),
panomao=(1.0,'Mechanic wiping hands with a cotton rag, soft fabric rubbing, close mic'),
gravaaudio=(.6,'Phone voice message recording start, short soft modern blip'),
poe=(.6,'Small steel part placed gently on a cloth covered table, soft muted metal tap'))
B="Instrumental only. Exactly 112.5 BPM, constant tempo. For a short car repair workshop video. "
Z=" Starts immediately at full energy with no intro. Polished professional mix that sounds full on phone speakers. No vocals."
P={'o1':(26000,B+"Confident modern blues rock groove, gritty electric guitar riff, tight real drums, round electric bass, clean and trustworthy mood, breakdown at 15 seconds, clear final hit."+Z),
'o2':(26000,B+"Stylish indie funk, muted guitar, live drums with punchy snare, warm bass line, handclaps, honest and upbeat, clear final hit."+Z),
'o3':(26000,B+"Dark modern hip hop beat with live drums, slide guitar hook, deep bass, industrial percussion of real tools, cool and confident, clear final hit."+Z)}
B="Instrumental only. Exactly 105 BPM, constant tempo. For a narrated car repair workshop commercial. Leaves space for a voice over. "
P|={'q1':(38000,B+"Begins sparse and slightly tense with muted electric guitar and soft pulse for 9 seconds, then a warm indie groove with real drums, bass and bright clean guitar opens up, trustworthy and optimistic, ends with a final sustained chord. Polished professional mix that sounds full on phone speakers. No vocals."),
'q2':(38000,B+"Begins with a lone low piano note pattern and light ticking percussion for 9 seconds, then uplifting indie instrumental with drums, bass and clean guitar arpeggio, sincere and confident, resolves at the end. Polished professional mix that sounds full on phone speakers. No vocals.")}
def mu(k):
    if os.path.exists(f'm/{k}.mp3'):return
    ms,t=P[k];r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(dict(prompt=t,music_length_ms=ms,force_instrumental=True,model_id='music_v1')).encode(),{'xi-api-key':gera.K,'Content-Type':'application/json'})
    try:open(f'm/{k}.mp3','wb').write(urllib.request.urlopen(r,timeout=100).read())
    except Exception as e:print(k,e,getattr(e,'read',lambda:b'')()[:120])
if __name__=='__main__':
    a=cf.ThreadPoolExecutor(3);b=cf.ThreadPoolExecutor(2);j=[a.submit(gera.g,(n,i)) for n in S for i in range(4)]+[b.submit(mu,k) for k in P];[x.result() for x in j]
    print(sum(os.path.exists(f'b/{n}_{i}.mp3') for n in S for i in range(4)),'de',4*len(S),[k for k in P if os.path.exists(f'm/{k}.mp3')])
