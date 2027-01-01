import os,json,urllib.request,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY'].strip()
def sec(n,d,p,neg=()): return dict(section_name=n,positive_local_styles=p,negative_local_styles=list(neg),duration_ms=d,lines=[])
def plan(g,ss): return dict(positive_global_styles=g+['instrumental','polished modern mix'],negative_global_styles=['vocals','lo-fi noise','abrupt cut'],sections=ss)
P={
 's_soul':plan(['neo soul','84 BPM','warm Rhodes','deep round bass','sensual','luxury beauty commercial'],[sec('hook',3000,['full groove from the first beat','confident']),sec('cuidado',7200,['stripped back','soft finger snaps','intimate','slowly rising tension','reverse swell at the end']),sec('solta',7000,['full groove returns big','lush strings','airy','warm final chord that rings out'])]),
 's_house':plan(['elegant downtempo','90 BPM','plucked strings','sub bass','crisp claps','fashion film'],[sec('hook',3000,['bold first hit','stylish']),sec('cuidado',7200,['minimal pulse','soft percussion','building tension','riser']),sec('solta',7000,['drop with wide strings and deep bass','cathartic','clean final hit'])]),
 'p_funk':plan(['quirky playful funk','104 BPM','pizzicato','slap bass','comedic','pet commercial'],[sec('bravo',5000,['sneaky tiptoe pizzicato','grumpy tuba','sparse','comic timing']),sec('espuma',3000,['rising drum fill','bubbly build']),sec('feliz',9200,['explosive happy funk groove','brass stabs','claps','joyful','clear final hit'])]),
 'p_swing':plan(['playful modern swing hop','108 BPM','upright bass','muted trumpet','comedic','pet commercial'],[sec('bravo',5000,['sneaky walking bass only','finger snaps','suspicious mood']),sec('espuma',3000,['drum roll build','rising']),sec('feliz',9200,['big happy electro swing beat','clarinet hook','bright','clear final hit'])])}
def f(k):
    b=json.dumps(dict(composition_plan=P[k],model_id='music_v1',respect_sections_durations=True)).encode()
    try: open(f'm/{k}.mp3','wb').write(urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',b,{'xi-api-key':K,'Content-Type':'application/json'}),timeout=110).read());return k,'ok'
    except Exception as e: return k,str(e),getattr(e,'read',lambda:b'')()[:300]
with cf.ThreadPoolExecutor(4) as x: [print(r) for r in x.map(f,[k for k in P if not os.path.exists(f'm/{k}.mp3')])]
