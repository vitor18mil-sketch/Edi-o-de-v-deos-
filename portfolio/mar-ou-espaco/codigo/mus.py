import json,os,urllib.request,urllib.error,concurrent.futures as cf
K=os.environ['ELEVENLABS_API_KEY']
NG=['vocals with words','rap','singing lyrics','harsh noise','distortion','tempo change','fade out','muffled','lo-fi','one static drone chord','silence','abrupt stop','cheesy stock music','EDM festival lead','risers with noise']
V={'c':['exactly 96 BPM','D minor','instrumental','emotional melodic hip-hop beat with deep reverb','chord progression Dm - Bb - F - C, one chord per bar, always moving','bright crystalline bell and celesta melody, clear and memorable','airy wordless choir pads','warm sub bass','polished modern mix with clear sparkling highs, 4/4','starts exactly on the first beat','oceanic, cosmic, wondrous'],
'd':['exactly 96 BPM','D minor','instrumental','cinematic organic electronica, emotional and vast','chord progression Dm - Bb - F - C, one chord per bar, always moving','bright plucked arpeggio of harp and glass marimba that never stops','soaring strings','warm sub bass, big half-time drums with long reverb','polished modern mix with clear sparkling highs, 4/4','starts exactly on the first beat','awe, underwater and outer space']}
S=[('Galaxy',['bell melody over shimmering pads with a soft steady kick pulse and sub bass, already hypnotic and full from the very first beat'],['silence','very quiet'],5000),
('Jellyfish',['the beat enters: deep kick and snare with long reverb, melody glides like water'],['aggressive'],5000),
('Planet of fish',['groove grows: rolling hi-hats, plucked arpeggio sparkling like a thousand fish, tension rising toward the drop'],['aggressive','drop too early'],5000),
('The whale',['huge emotional drop on the first beat: enormous sub bass, wide strings and low brass, slow majestic half-time drums, epic and beautiful, loudest part'],['chaotic'],10000),
('Return',['the energy melts back: soft kick pulse, sub bass, the same bell melody and shimmering pads of the opening'],['final chord','ending','fade out'],5000),
('Galaxy again',['exactly the same as the opening: bell melody over shimmering pads with a soft steady kick pulse, continuing'],['final chord','ending','fade out'],8000)]
def um(a):
    n,i=a;sec=[dict(section_name=t,positive_local_styles=p,negative_local_styles=q,duration_ms=d,lines=[]) for t,p,q,d in S]
    c=dict(model_id='music_v1',composition_plan=dict(positive_global_styles=V[n],negative_global_styles=NG,sections=sec))
    for z in(1,2):
        r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps(c).encode(),{'xi-api-key':K,'Content-Type':'application/json'})
        try:x=urllib.request.urlopen(r,timeout=200).read();open(f'mus/{n}{i}.mp3','wb').write(x);print(n,i,len(x)//1000,'KB',flush=True);return
        except urllib.error.HTTPError as e:print(n,i,e.code,e.read()[:200].decode(errors='replace'),flush=True)
        except Exception as e:print(n,i,type(e).__name__,flush=True)
with cf.ThreadPoolExecutor(2) as x:list(x.map(um,[(n,i) for i in (0,1,2) for n in 'cd']))
