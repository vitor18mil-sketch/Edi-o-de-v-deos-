s=open('../us/som_gera.py').read();exec(s[:s.index('M=[')])
R=', professional film sound design, clean recording, no music, no voice'
F=dict(queda=(2.5,'Falling fast through the sky, powerful wind rush building up and passing the camera'),
dobra=(2.0,'A gigantic city block unfolding and slamming into place, massive deep concrete and steel rumble ending in one heavy thud'),
fogo=(2.0,'Large flame igniting suddenly, powerful fire whoosh then short crackle'),
agua=(2.0,'Camera plunging underwater, deep splash then muffled bubbles'),
onda=(3.0,'Large ocean wave rising and crashing close to the camera, powerful and clear'),
gira=(2.0,'Many large sheets spinning around the listener faster and faster, swirling air whoosh that gets sucked away'),
logo=(2.5,'Elegant deep cinematic hit with soft shimmering tail, premium brand logo reveal'))
J=[('sound-generation',dict(text=t+R,duration_seconds=d,prompt_influence=(.45,.6,.75,.6)[i]),f's/{n}_{i}.mp3') for n,(d,t) in F.items() for i in range(4)]
with cf.ThreadPoolExecutor(2) as x:list(x.map(lambda a:post(*a),J))
