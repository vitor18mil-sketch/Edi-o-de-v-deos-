# Mar ou espaço? (como refazer)

Sem música, fontes nem vídeo aqui (repositório público). Tudo na tela é calculado em código: não há foto, clipe nem imagem de IA.

1. `python ceu.py` (céu, uma vez) → `ceu32.npy`
2. `python mus.py` (ElevenLabs, chave em `ELEVENLABS_API_KEY`) e `python mix.py` (escolhida a "c1"; compassos 2 a 11, 0 e 1)
3. `python cena.py fotos saida.jpg 0 5.5 17` para ver quadros soltos
4. `python cena.py filme q 0 3` (e `1 3`, `2 3` em paralelo): 900 quadros, cerca de 1 hora em 4 núcleos
5. `python monta.py saida.mp4 1 15` (letras, logo oficial e som)

Precisa de numba, scipy, opencv, pillow, librosa, pedalboard e ffmpeg. Fontes: Instrument Serif e Inter Tight (licença aberta OFL).

Como o laço fecha: o mundo se repete 120 unidades adiante, a câmera é uma curva periódica e todo movimento completa voltas inteiras em 30 s.
