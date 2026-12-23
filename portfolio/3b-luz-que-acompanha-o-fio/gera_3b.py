import gera,gera_2a as g2,concurrent.futures as cf,os
gera.S=S=dict(
pincelada=(1.6,'Soft wide brush gliding slowly down through long dry hair, delicate bristle whisper, very close mic, quiet beauty salon'),
pincelcurta=(.8,'Quick soft brush stroke on hair, silky bristle swish, close mic'),
cabelo=(1.4,'Long silky hair swinging in slow motion, soft airy fabric-like swoosh, elegant, close mic'),
brilho=(1.8,'Delicate tiny glass chimes shimmering softly, warm and elegant, real recording, short tail'),
escova=(1.2,'Hair brush pulled through long hair, soft realistic bristles, close mic'),
pote=(.6,'Brush gently tapped once on a small ceramic bowl, soft, close mic'),
respirar=(1.2,'Soft low airy whoosh, elegant transition, warm, subtle'))
B="Instrumental only. Exactly 106 BPM, constant tempo. For an elegant hair salon film. "
Z=" Polished professional mix that sounds full on phone speakers. No vocals."
g2.P=P={'s1':(20000,B+"Warm sophisticated soul-house: felt piano chords, soft round bass, light brushed drums and finger snaps. First 4 beats sparse and intimate, then the groove enters, opens up brighter with lush strings at 7 seconds, resolves on a warm final chord."+Z),
's2':(20000,B+"Modern luxury beauty commercial: plucked acoustic guitar and Rhodes, subtle deep bass, crisp soft percussion, starts immediately but intimate, blooms at 7 seconds with airy pads, clear final chord."+Z),
's3':(20000,B+"Elegant downtempo nu-disco: muted guitar, silky electric piano, smooth bass, soft kick and shaker, feminine, confident, warm, uplifting change at 7 seconds, clear ending."+Z)}
if __name__=='__main__':
    a=cf.ThreadPoolExecutor(3);b=cf.ThreadPoolExecutor(2);j=[a.submit(gera.g,(n,i)) for n in S for i in range(4)]+[b.submit(g2.mu,k) for k in P];[x.result() for x in j]
    print(sum(os.path.exists(f'b/{n}_{i}.mp3') for n in S for i in range(4)),'de',4*len(S),[k for k in P if os.path.exists(f'm/{k}.mp3')])
