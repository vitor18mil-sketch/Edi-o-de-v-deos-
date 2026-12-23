# Anúncio Pessegura (body splash) — 21,6 s, 9:16

- `preparar_arte.py`: remove os textos da arte e gera a máscara dos frascos.
- `render.py t saida.jpg 0 50 130`: prévia de quadros. `render.py INICIO FIM`: renderiza um trecho em `fr/`.
- Pastas esperadas ao lado: `A/` e `B/` (quadros dos vídeos do cliente), `L/` (quadros do Mixkit 3861 a 60 fps), `fonts/`, `fr/`.
- Ritmo: 100 BPM, um corte por compasso (2,4 s = 72 quadros).

Créditos: música Mixkit 105 e vídeo Mixkit 3861 (licença gratuita); sons Freesound CC0
536407 (spray), 701104 e 802465 (whoosh), 879797 e 880768 (brilho).
Fontes: Gilda Display, Sacramento, Montserrat (Google Fonts).
Mídias do cliente e vídeos finais não são versionados.

## v2: fundo trocado
Ordem: `preparar_arte.py` → `cenario.py` (gera `bg.png` e `peach.png` a partir da arte) →
`recortar_frascos.py 0..3` (4 processos; gera `mA/` e `mB/`) → `render.py`.
Recorte com o modelo ISNet (`mod/isn.onnx`, `isnet-general-use.onnx` dos releases do rembg) via `onnxruntime`.
`comp()` em `render.py` junta cenário, sombra de contato, reflexo e frascos reais.
