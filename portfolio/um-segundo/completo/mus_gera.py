import re
s=open('../us/som_gera.py').read();exec(s[:s.index('M=[')])
B=' Exactly 150 BPM felt in half-time at 75 BPM. Instrumental only, no singing. Professionally mixed, wide, punchy, radio quality.'
M=dict(
boom='Hard hip-hop beat, boom bap meets modern trap. Dusty chopped soul sample with vinyl texture, heavy knocking kick, fat cracking snare, deep 808 bass, swung hi-hats. Producer showcase energy, sample flips and chops, beat switches, short drops where the drums cut out and slam back in.',
jazz='Cinematic hip-hop beat. Chopped jazz piano and horn stabs, crunchy live drum break, big snare, rolling sub bass, turntable cuts. Confident, stylish, sneaker commercial energy. The beat drops out and comes back harder.',
trap='Epic dark hip-hop beat. Huge brass stabs and choir chops, booming 808, sharp snare, rapid hi-hat rolls, massive drops with tension and release. Luxury film trailer attitude.',
glitch='Glitch hop / hip-hop beat for a creative video editor showreel. Chopped and stuttered samples, tape stops, reversed hits, big boom bap drums, warm analog bass, catchy hook riff. Playful, powerful, modern.',
soul='Uplifting triumphant hip-hop beat. Pitched-up chopped soul strings and piano sample loop, hard drums, deep bass, claps, goosebumps emotional hook. Grand and cinematic, big drop.')
J=[('music',dict(model_id='music_v1',prompt=t+B+' Starts right away on beat one.',music_length_ms=32000,force_instrumental=True),f's/{k}_{v}.mp3') for k,t in M.items() for v in(0,1)]
with cf.ThreadPoolExecutor(2) as x:list(x.map(lambda a:post(*a),J))
