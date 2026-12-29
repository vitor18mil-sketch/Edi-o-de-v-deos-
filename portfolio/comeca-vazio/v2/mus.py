import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY']
NG=['vocals with words','rap','singing lyrics','harsh noise','distortion','clipping','tempo change','muffled','lo-fi','cheesy stock music','EDM festival supersaw lead','silence','dirty mix','too many instruments at once']
B=['exactly 90 BPM','F minor','instrumental','polished modern mix, clean and punchy, clear sparkling highs, 4/4','starts exactly on the first beat','premium tech brand film, motion design showreel']
V={'a':B+['cinematic trap and liquid drum and bass hybrid, crisp double-time hi-hats and shakers over half-time kick and snare','deep clean sub bass','bright plucked synth and glass bells hook','vocal chops without words','big reverb throws'],
'b':B+['hip-hop beat with deep reverb, chopped soulful piano and string stabs','punchy kick, snappy snare, fast hi-hat rolls','clean sub bass','remix energy with stutter edits and drops','catchy marimba and bell hook']}
S=[('Empty screen',['minimal: soft ticking clock-like percussion, one curious bell note motif, warm low pulse, then drums and plucks stack up layer by layer, snare build rising to the drop'],['drop too early'],5334),
('Drop, ice and fabric',['big satisfying drop on the first beat: full drums, sub bass, bright hook, energetic and joyful'],['quiet'],5333),
('Horses and space',['same groove goes even wider: galloping percussion, strings join, then soaring and cosmic, highest energy'],['quiet'],5333),
('Final',['one last fill then everything collapses into a single huge hit on the first beat of the second bar, bell motif from the opening returns alone with long reverb'],['fade out too early'],6000)]
def um(a):
    n,i=a;sec=[dict(section_name=t,positive_local_styles=p,negative_local_styles=q,duration_ms=d,lines=[]) for t,p,q,d in S]
    c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=V[n],negative_global_styles=NG,sections=sec))
    for z in(1,2):
        r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
        try:x=urllib.request.urlopen(r,timeout=200).read();open(f'mus/{n}{i}.mp3','wb').write(x);print(n,i,len(x)//1000,'KB',flush=True);return
        except urllib.error.HTTPError as e:print(n,i,e.code,e.read()[:200].decode(errors='replace'),flush=True)
        except Exception as e:print(n,i,type(e).__name__,flush=True)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,[(n,i) for i in (0,1,2) for n in 'ab']))
