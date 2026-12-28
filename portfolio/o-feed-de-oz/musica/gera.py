# 3 climas de musica original de 20 s para O feed de Oz: comeco baixinho, tornado, cor, fecho.  gera.py PASTA [climas] [tentativas]
import os,sys,json,urllib.request as u,concurrent.futures as cf
O=sys.argv[1];os.makedirs(O,exist_ok=True);K=os.environ['ELEVENLABS_API_KEY']
G=['instrumental','storybook wonder','original melody','high-end mix, warm, clean, wide, deep reverb','music starts immediately, no silence']
NG=['vocals','singing','spoken voice','horror','sad funeral mood','cheesy','lo-fi','distortion','sound effects','abrupt cut','well-known melody']
M=dict(
conto=(['celesta, music box, harp and full film orchestra','92 BPM, G major, fairy tale'],['solo music box, a tiny curious 5-note motif, quiet string shimmer'],['strings swirl in fast rising runs, low brass and timpani roll grow, spinning waltz-like energy'],['full orchestra bursts into bright major, the motif sung by soaring strings and horns, sparkling celesta, flying'],['orchestra relaxes, music box repeats the motif one last time, warm final chord']),
estrada=(['acoustic folk: fingerpicked guitar, fiddle, upright bass, hand claps and foot stomps','108 BPM, D major, adventurous road song'],['one lonely fingerpicked acoustic guitar, simple hook, dusty and quiet'],['fiddle joins spinning faster and faster, stomps begin, tension climbs'],['whole band opens, joyful fiddle melody over guitars, claps, big stomps, wide open road feeling'],['band drops to the guitar hook alone, final ringing chord']),
batida=(['modern hip-hop instrumental with cinematic strings','90 BPM, minor turning major, deep 808, crisp drums, lush reverb'],['dreamy reverbed electric piano loop, distant, no drums'],['filtered drums creep in, reversed pads and strings rise, snare build, tension'],['beat drops: deep 808, punchy drums, bright strings and bells hook, colorful, confident, head-nodding'],['drums fall away, electric piano loop echoes out, warm last chord']))
s=lambda n,p,neg,ms:dict(section_name=n,positive_local_styles=p,negative_local_styles=neg,duration_ms=ms,lines=[])
def um(a):
    k,v=a;o=f'{O}/{k}_{v}.mp3'
    if os.path.exists(o):return o,'ja'
    g,w,x,y,z=M[k];c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=G+g,negative_global_styles=NG,sections=[s('Grey',w+['very quiet and intimate'],['percussion','loud','silence'],5500),s('Cyclone',x+['steady crescendo'],['pause','silence'],4500),s('Colour',y+['opens on the very first beat of this section, clearly bigger and louder','stays full'],['quiet','pause','silence','slow build'],6000),s('Card',z,['new melody','build up'],4500)]))
    try:b=u.urlopen(u.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'}),timeout=170).read();open(o,'wb').write(b);return o,'ok',len(b)
    except Exception as e:return o,repr(e),getattr(e,'read',lambda:b'')()[:300]
with cf.ThreadPoolExecutor(1) as x:
    for r in x.map(um,[(k,v) for v in map(int,(sys.argv[3] if len(sys.argv)>3 else '2,3,4').split(',')) for k in (sys.argv[2].split(',') if len(sys.argv)>2 else M)]):print(*r,flush=True)
