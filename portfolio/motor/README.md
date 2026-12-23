# Motor dos comerciais de portfólio
Um motor só (`motor.py`) e um arquivo de configuração por nicho: `../oficina/peca.py` e `../salao/peca.py` (planos, frases, cor e som).

    python3 motor.py ../oficina PASTA_DOS_CLIPES rvm_mobilenetv3_fp32.onnx PASTA_DOS_SONS fechar

- `quadros 40,103` gera imagens de teste; `planos dono,capo fechar` refaz só alguns planos.
- Clipes: Pexels, salvos como `ID.mp4` (os IDs estão em cada `peca.py`). Sons: Freesound CC0.
- `assets/` (fora do git): `oficina.ttf` (Saira Extra Condensed 700), `salao.ttf` e `salao-it.ttf` (Cormorant Garamond 600), `m600.ttf`, `m800.ttf` (Montserrat) e os dois PNGs da `identidade/`.
- Clipes, sons e vídeos prontos nunca entram no repositório (é público).
- Antes de entregar: olhar o vídeo a cada 5 quadros. Conferir frase em cima de rosto, marca de terceiros, piscada no corte e pele estourada.
