"""Música original (ElevenLabs Music): 3 opções, 4 compassos de 3,75 s (64 BPM). Uso: python3 0_musica.py pasta"""
import os,sys,json,urllib.request
from concurrent.futures import ThreadPoolExecutor
base=("Instrumental only, 64 BPM, 4/4, warm cinematic ambient for a luxury villa at golden hour. Calm, elegant, intimate. "
 "Music starts immediately on the first beat, no fade in. Clear soft downbeat at the start of every bar. Steady tempo. "
 "Grows gently bar by bar and opens up wide on the fourth bar, then a long natural resolved ending. No vocals, no drums fills, no risers, no sound effects. ")
op={'1_piano':"Felt piano with warm analog pads, soft sub bass on downbeats, airy strings on the fourth bar.",
 '2_guitarra':"Clean electric guitar with long reverb, warm Rhodes chords, soft brushed pulse, deep round bass.",
 '3_cordas':"Slow plucked harp and muted piano, lush string ensemble swelling, warm low cello."}
def g(k):
    r=urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',json.dumps({'prompt':base+op[k],'music_length_ms':19000,'force_instrumental':True}).encode(),{'xi-api-key':os.environ['ELEVENLABS_API_KEY'],'Content-Type':'application/json'})
    try: open(f'{sys.argv[1]}/{k}.mp3','wb').write(urllib.request.urlopen(r,timeout=170).read());return k,'ok'
    except urllib.error.HTTPError as e: return k,e.code,e.read()[:300]
if __name__=='__main__':
    with ThreadPoolExecutor(3) as p: print(*p.map(g,op),sep='\n')
