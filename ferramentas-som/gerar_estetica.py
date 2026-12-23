import gera,concurrent.futures as cf,os,json,urllib.request
gera.S=S=dict(
rodaesc=(1.5,'Stiff brush scrubbing a wet soapy car wheel, quick back and forth strokes'),
espuma=(1.3,'Foam cannon spraying thick snow foam onto a car, soft airy wet spray'),
enxague=(1.6,'High pressure washer rinsing foam off a car body panel, strong water jet hitting metal'),
luva=(1.5,'Wet soapy microfiber wash mitt gliding over car paint, soft squishy water sound'),
secagem=(1.4,'Dry microfiber towel wiping smooth car paint, two gentle strokes'),
aspira=(1.6,'Vacuum cleaner nozzle moving back and forth over car carpet, steady motor'),
pincelar=(1.4,'Soft detailing brush sweeping over plastic car air vents, light quick strokes'),
couro=(1.3,'Soft brush gently scrubbing foam on a leather car seat, small circular strokes'),
pano=(1.2,'Cloth wiping a leather seat, two slow soft strokes'),
grave=(1.6,'Deep warm low cinematic impact, single hit, short tail, subtle'),
fitarolo=(.9,'Wide duct tape pulled fast from the roll'),
fitacola=(.6,'Hand pressing and smoothing adhesive tape flat on a metal car hood'),
fitapuxa=(1.4,'Long strip of adhesive tape peeled off a smooth metal surface in one continuous pull'),
esponja=(1.3,'Wet sponge with soapy water rubbing a car hood in circles'),
politriz=(1.9,'Electric dual action car polisher running steadily on car paint'),
farol=(.6,'Car headlights switched on, single solid relay click'))
P={'e1':(23000,"Instrumental only. Exactly 120 BPM. Premium car detailing commercial: modern deep house with real bass guitar, crisp claps, warm electric piano chords, elegant and confident, polished professional mix that sounds full on phone speakers. Groove starts immediately, constant tempo, no vocals."),
'e2':(23000,"Instrumental only. Exactly 120 BPM. Funky nu-disco groove, live drums, slap bass, clean rhythm guitar, stylish luxury car commercial, professional studio recording. Groove starts immediately, constant tempo, no vocals."),
'r1':(22000,"Instrumental only. Exactly 128 BPM. Sleek tech house for a black sports car commercial, punchy kick, rolling bass guitar, crisp hats, dark and stylish, polished professional mix that sounds full on phone speakers. Groove starts immediately, constant tempo, no vocals."),
'r2':(22000,"Instrumental only. Exactly 128 BPM. Energetic breakbeat with live drums, gritty electric bass riff and short guitar stabs, confident automotive commercial, professional studio recording. Groove starts immediately, constant tempo, no vocals.")}
def mu(k):
    if os.path.exists(f'm/{k}.mp3'):return
    ms,t=P[k];r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(dict(prompt=t,music_length_ms=ms,force_instrumental=True,model_id='music_v1')).encode(),{'xi-api-key':gera.K,'Content-Type':'application/json'})
    try:open(f'm/{k}.mp3','wb').write(urllib.request.urlopen(r,timeout=90).read())
    except Exception as e:print(k,e,getattr(e,'read',lambda:b'')()[:120])
if __name__=='__main__':
    a=cf.ThreadPoolExecutor(3);b=cf.ThreadPoolExecutor(2);j=[a.submit(gera.g,(n,i)) for n in S for i in range(4)]+[b.submit(mu,k) for k in P];[x.result() for x in j]
    print(sum(os.path.exists(f'b/{n}_{i}.mp3') for n in S for i in range(4)),'efeitos',[k for k in P if os.path.exists(f'm/{k}.mp3')])
