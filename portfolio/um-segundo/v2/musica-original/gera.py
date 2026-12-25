# musica original para "Um segundo": 95 bpm, 8 compassos de batida, 4 de queda, 8 de volta (depois corto no compasso)
import re,os
s=open('/tmp/claude-0/s/699197924864/scratchpad/us/som_gera.py').read();exec(s[:s.index('M=[')])
G=['instrumental hip-hop','exactly 95 BPM','4/4','deep spacious reverb and dub echo','punchy knocking drums','deep warm sub bass','professional modern mix, wide, loud, radio quality','starts immediately on beat one','constant tempo']
NG=['vocals','singing','rap','spoken voice','fade in','fade out','tempo change','cheesy','lo-fi quality','harsh noise','EDM','rock']
M=dict(
noturno=(['dark moody boom bap','minor key','dubby minor chord stabs drenched in reverb','smoky night city'],['heavy kick and cracking snare, swung hats','hypnotic short melodic hook'],['only echoing chord stabs and distant atmosphere, floating'],['drums slam back in harder','extra percussion and scratches']),
alma=(['cinematic soul hip-hop','original chopped soul strings and electric piano','emotional, triumphant, minor to major lift'],['hard dusty drums, deep bass, catchy string chop hook'],['strings and piano alone in huge reverb, longing, held breath'],['full beat returns with claps and bigger strings, goosebumps']),
jazz=(['jazz noir hip-hop','muted trumpet with long echo, Rhodes piano, upright bass feel','stylish, confident, premium commercial'],['tight boom bap drums, walking sub bass, trumpet riff hook'],['lonely muted trumpet and Rhodes in deep reverb, no drums'],['drums and bass drop back in with trumpet riff and turntable cuts']),
trap=(['epic cinematic trap hip-hop','dark choir pads, big low brass, pluck melody with echo','luxury film trailer attitude'],['booming 808, sharp snare, rolling hats, memorable pluck hook'],['choir pad and echoing pluck only, suspended in space'],['massive drop, 808 and brass hits return, high energy']),
kalimba=(['modern organic hip-hop','kalimba and glass-like plucks with ping-pong delay, warm analog bass','mysterious, curious, elegant'],['crisp punchy drums, bouncy bass, catchy kalimba hook'],['kalimba echoes and airy pad only, weightless'],['beat drops back in with layered percussion and stronger bass']))
sec=lambda n,p,neg,ms:dict(section_name=n,positive_local_styles=p,negative_local_styles=neg,duration_ms=ms,lines=[])
def corpo(k):
    g,a,b,c=M[k];return dict(model_id='music_v1',composition_plan=dict(positive_global_styles=G+g,negative_global_styles=NG,sections=[sec('Main groove',a+['full drums and bass from the very first beat'],['intro','build up'],20210),sec('Breakdown',b+['kick, snare and bass completely removed'],['drums','bass'],10105),sec('Drop return',c+['full energy from the first beat'],['outro'],20210)]))
J=[('music',corpo(k),f'{k}_{v}.mp3') for v in(0,1) for k in M if not os.path.exists(f'{k}_{v}.mp3')]
with cf.ThreadPoolExecutor(2) as x:list(x.map(lambda a:post(*a),J))
