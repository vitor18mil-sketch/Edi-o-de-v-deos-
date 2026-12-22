# Vídeo 2: seu negócio em 5 estilos de animação (40 s, 1080×1920, 60 fps, 120 BPM)

| Tempo | Capítulo | O que acontece |
|---|---|---|
| 0–4 | Abertura | O feed passa rápido, ele vem correndo, freia o feed com a mão e pisca pelos 5 estilos |
| 4–10 | 1 Vetorial | Hambúrguer montado na batida, preço, clique no "Peça agora" |
| 10–16 | 2 Pixel art | Cena em 216×384 ampliada 5×: bate no bloco, saem moedas e rosquinhas, −50% |
| 16–22 | 3 Editorial | Caminhada, linhas em ouro que se desenham, anel e preço |
| 22–28 | 4 Comic pop | Painéis, corrida, "POW!", leve 3 pague 2 |
| 28–34 | 5 Cinema 3D | three.js: frascos de vidro, reflexo no piso, câmera em volta dele |
| 34–40 | Fecho | Pousa no play gigante, troca de estilo na batida, números para comentar, logo e DM |

Trocas de estilo: no ar, pelo play da camiseta, sempre no mesmo ponto da tela. Sem fade.

- `boneco.js`: marionete com ossos (malha em WebGL) que faz a arte parada andar, correr, pular e acenar.
- `c1.js` a `c5.js`, `fim.js`: um arquivo por capítulo. `cenas.js`: linha do tempo, trocas, desfoque de movimento, capa.
- `audio.py`: voz + 5 músicas + efeitos. Só corta a voz em silêncio (para se não for).
- `preparo/`: recorte, play roxo, brinco só na orelha esquerda e criação dos ossos.
- Render: `./montar.sh /tmp/seg audio/final.wav saida.mp4` · quadros soltos: `node render.js still pasta 1,2.5 rapido`

Arte do personagem, voz, música e vídeo não vão para o repositório (público).
Fontes: Montserrat, Inter, JetBrains Mono, Playfair Display, Bangers, Press Start 2P (todas OFL). three.js (MIT).
Todas as lojas e preços são fictícios.
