# Teste de camadas VA (12 s, 1080x1920, 30 fps, 90 BPM)

Teste das técnicas do `PADRAO-DE-EDICAO.md` com um clipe de banco de vídeo.

| Tempo | Cena |
|---|---|
| 0–2,7 | Preto e branco com roxo: palavra atrás e anel de texto girando na frente |
| 2,7–4,7 | Efeito preso ao rosto (478 pontos) |
| 4,7–7,3 | Objetos 3D em volta |
| 7,3–9,3 | Colagem |
| 9,3–12 | Assinatura VA |

- `preparar.py`: recorta o fundo verde, rastreia rosto e contorno. `cena.js`: as cenas. `som.py`: trilha. `montar.sh`: junta tudo.
- Clipe: Mixkit 28287 (Mixkit Stock Video Free License), sem áudio. Sons: Freesound CC0, IDs em `som.py`.
- Fora do repositório, por ser público: clipe, sons, fontes e quadros. Ficam em `assets/` e `saida/`.
- `assets/` precisa de: `three/` (three.js r188, de `apresentacao-vitor/assets/three` na branch `claude/practical-ride-515de9`),
  `logo-com-nome-fundo-escuro.png` (de `identidade/`) e as fontes `M.ttf` (Montserrat), `J.ttf` (JetBrains Mono) e `P.ttf` (Permanent Marker).
- Python: `mediapipe`, `opencv-python-headless`, `numpy` e o modelo `face_landmarker.task`. No Linux, também `libegl1` e `libgles2`.
- Para gravação com fundo real, trocar a função `alfa` por RobustVideoMatting (testado em poucos quadros, com bom recorte).
