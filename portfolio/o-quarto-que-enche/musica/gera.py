# 3 climas de musica original (ElevenLabs Music) no desenho do video: calma, abertura, fecho; o corte alinha a abertura com a saida dela (6 s).  gera.py PASTA [climas] [tentativas]
import os,sys,json,urllib.request as u,concurrent.futures as cf
O=sys.argv[1];os.makedirs(O,exist_ok=True);K=os.environ['ELEVENLABS_API_KEY']
G=['instrumental','cinematic, tender, sense of wonder','slow and spacious','deep natural reverb','high-end film score mix, warm, clean, wide','music starts immediately, no silence']
NG=['vocals','singing','spoken voice','choir words','drum kit','trap hats','EDM drop','horror','sad funeral mood','cheesy','lo-fi','distortion','sound effects','riser noise','abrupt cut']
M=dict(
cristal=(['felt piano and glass-like celesta, underwater shimmer','70 BPM, D major, lullaby-like hook of few notes'],['solo felt piano, close and intimate, a simple 4-note motif, almost nothing else'],['warm strings bloom underneath, celesta arpeggios sparkle, soft deep bass enters, the motif sings high, awe'],['strings settle, last piano notes of the motif resolve to the home chord, long natural decay']),
cordas=(['chamber strings and harp, solo cello lead','66 BPM, minor turning to major, noble and emotional'],['solo cello, one connected legato phrase over a very quiet warm low string drone that never stops'],['drone and cello flow without any gap into the full string orchestra opening wide in major, harp glissando waves, soft timpani swell, goosebumps, majestic but gentle'],['orchestra softens to a single sustained major chord with one harp note, resolved ending']),
sonho=(['warm analog synth pads, soft bell plucks, dreamy ambient electronic','80 BPM, floating, modern and elegant'],['one hushed bell pluck pattern with echo over a muffled filtered pad, like heard through glass'],['filter opens fully, lush wide pads, round sub bass pulse, glittering arpeggio, weightless and luminous'],['arpeggio slows and fades, warm pad resolves on the home chord, soft ending']))
s=lambda n,p,neg,ms:dict(section_name=n,positive_local_styles=p,negative_local_styles=neg,duration_ms=ms,lines=[])
def um(a):
    k,v=a;o=f'{O}/{k}_{v}.mp3'
    if os.path.exists(o):return o,'ja'
    g,x,y,z=M[k];c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=G+g,negative_global_styles=NG,sections=[s('Inside the glass',x+['very quiet, held breath'],['bass','percussion','loud','crescendo','silence'],8000),s('It gets out',y+['opens on the very first beat of this section, clearly bigger and louder','full arrangement, stays full'],['quiet','pause','silence','slow build'],6500),s('Card',z,['new melody','build up'],5500)]))
    try:b=u.urlopen(u.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'}),timeout=170).read();open(o,'wb').write(b);return o,'ok',len(b)
    except Exception as e:return o,repr(e),getattr(e,'read',lambda:b'')()[:300]
with cf.ThreadPoolExecutor(1) as x:
    for r in x.map(um,[(k,v) for v in map(int,(sys.argv[3] if len(sys.argv)>3 else '2,3,4').split(',')) for k in (sys.argv[2].split(',') if len(sys.argv)>2 else M)]):print(*r,flush=True)
