# FATIÔ: vídeo de portfólio para pizzarias

Vídeo vertical (1080×1920, 30 fps, 23,7 s) com letreiros sincronizados com a voz, pizza em 3D, trilha e efeitos.
**FATIÔ é uma marca fictícia.** Ao mostrar o vídeo, diga que é um projeto conceitual.

## Gerar o vídeo de novo

Precisa de `ffmpeg` e Python 3.

```bash
pip install -r requirements.txt
bash montar.sh        # baixa os clipes, mixa o som, renderiza e cria FATIO.mp4
```

`NUCLEOS=2 bash montar.sh` usa menos processador. Para ver só alguns instantes, sem renderizar tudo:

```bash
python3 full.py teste.jpg 1.0 9.0 22.5    # imagem com os segundos 1, 9 e 22,5
```

## Adaptar para um cliente

| O que trocar | Onde |
|---|---|
| Nome e logo | `film.py`, função `logo` (`s='FATIO'`, o acento é desenhado à parte), e a faixa `FATIÔ  •` em `mo.py`. Procure por `FATI` |
| Frases na tela | `film.py`, chamadas `rows(c,t,início,fim,'LINHA 1','LINHA 2',cores)`; tempos em segundos |
| Cores | `mo.py`, linhas `RED,YEL,CRE,GRE,WIN,ORA` e `DK` (tom escuro de cada uma) |
| Fontes | `mo.py`, `TF` (títulos) e `TP` (apoio) |
| Voz | texto e voz em `tts2.py`; o arquivo usado é `vo/lB.mp3` |
| Trilha e efeitos | pedidos em `snd.py`; volumes e tempos em `mix.py` |
| Pizzas | veja abaixo |

**Voz nova muda os tempos.** `python3 prep.py` lista o tempo de cada palavra do áudio original. A mixagem acelera a voz 1,1×
e começa em 0,05 s, então: tempo no vídeo = tempo da palavra ÷ 1,1 + 0,05. Ajuste os `rows(...)` e os efeitos em `mix.py`.

`tts2.py` e `snd.py` usam a variável de ambiente `ELEVENLABS_API_KEY` e **gastam créditos**. Nunca escreva a chave nos arquivos: este repositório é público.

### Trocar as pizzas pelas do cliente

Peça fotos tiradas **bem de cima**, pizza inteira, luz boa e fundo liso.

1. Recorte o fundo (`seg.py`, com o modelo BiRefNet_lite) ou em qualquer aplicativo.
2. Salve como PNG quadrado e transparente em `tex/`: `marg.png`, `pepp.png`, `oliv.png` ou `burr.png`.
3. Instale o `bpy` e apague as pastas de `r3/` da pizza trocada (ex.: `r3/marg`), senão os quadros antigos se misturam aos novos.
4. Rode `python3 jobs.py all` e depois `python3 interp.py marg pepp dough sauce cheese pepl basil`.
   O 3D demora bastante sem placa de vídeo; tire de `jobs.py` o que não mudou.
5. Se trocou o pepperoni, refaça também o close:
   `python3 bl.py '{"kind":"photo","name":"pepp","w":1900,"h":1900,"spp":10,"thr":2,"out":"r3/pepphi","frames":[[0,14,0]]}'`

## Arquivos

- `film.py`: as cenas. `mo.py`: letreiros, partículas e transições. `out.py`, `full.py`: renderização.
- `mix.py`: mixagem. `bl.py`, `jobs.py`, `interp.py`: pizza 3D no Blender. `texs.py`, `texs2.py`: texturas a partir das fotos.
- `r3/`: quadros 3D prontos (WebP). `tex/`, `cut/`: recortes. `au/`, `vo/`: som.

As fotos e os vídeos originais não estão aqui. `baixar_videos.sh` baixa os vídeos. As fotos só são necessárias para
refazer as texturas (`texs.py`): baixe em `https://www.pexels.com/photo/<número>/` e salve como `hi/<número>.jpg`.

## Origem do material

- **Fotos (Pexels):** 17907810, 16890470, 19260786, 6493112, 6488932, 8879617, 20115306, 19260826, 11176612, 1087902, 7223301.
- **Vídeos:** Pexels 16423978 (Rene Strgar) e Mixkit 44001 (Free License).
- **Voz, trilha e efeitos:** ElevenLabs.
- **Fontes:** Titan One e Poppins (SIL Open Font License, em `fonts/`).

Confira as licenças antes de um uso comercial. Para cliente real, prefira fotos da pizza dele.
