# Vídeo 2, versão 2: 5 jeitos de fazer seu cliente parar (27 s, 1080×1920, 60 fps, 120 BPM)

| Tempo | Cena | Passagem para a próxima |
|---|---|---|
| 0–1,5 | Gancho: um produto a cada 0,25 s | o carro entra e empurra o título |
| 1,5–5,5 | 1 Vetorial: roda suja, espuma, jato | a aquarela cobre o carro |
| 5,5–9,5 | 2 Editorial: anel | a câmera atravessa o anel |
| 9,5–13,5 | 3 3D: perfume (three.js) | explosão rasga a tela |
| 13,5–17,5 | 4 Quadrinho: 8 desenhos/s | a imagem vira blocos |
| 17,5–21 | 5 Pixel: tela de 135×240 | encolhe e vira miniatura |
| 21–24 | Resumo dos 5 | entra na tela do celular |
| 24–27 | "Manda ESTILO na DM" e assinatura | |

- `carro.js` cena vetorial · `cenas.js` estilos 2 a 5 · `video.js` linha do tempo, passagens, resumo, final e capa (`jpg(-1)`).
- Uso: `python3 audio.py` · `./renderizar.sh` · `./montar.sh` · quadro solto: `node render.js still pasta 1,2.5 rapido`.
- Precisa, fora do repositório (público): `assets/` com personagens (ed1, co0, co1, d31, d32, p0, p1), logo, marca d'água, fontes e three; `som/fs/` com os sons; músicas em `../video-2-estilos/audio/`.
- Sons CC0 do Freesound: 532823, 683100, 637161, 535361, 104815, 785934, 785935.
- Lojas, produtos e preços são fictícios. Raios do quadrinho trocam só 2×/s, para não piscar.
