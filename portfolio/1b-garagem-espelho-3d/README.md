# 1B Garagem Espelho: lavagem completa em 3D (22 s, 1080×1920, 30 fps, 120 BPM)

Marca fictícia. Blender (bpy 5.3.1) + textos em Canvas + trilha própria em Python.

| Tempo | Cena |
|---|---|
| 0–2 | Roda enlameada cai: "Seu carro tá assim?" |
| 2–9 | Por fora: rodas, espuma, enxágue, luva, secagem |
| 9–15,5 | Por dentro: aspiração, saídas de ar, couro, hidratação |
| 15,5–19 | Resultado e nome da marca |
| 19–22 | "Chama no WhatsApp" e assinatura |

- `python 3d/filme.py PASTA 648 1152 16 0-660`: gera os quadros e continua de onde parou. **Rodar um processo só**: dois juntos ficam cerca de 6x mais lentos.
- `txt/grava.js`: textos transparentes. `som/trilha.py`: trilha e efeitos.
- `acaba.py`: acabamento dos quadros (ampliação, nitidez, grão, limpeza de reflexos). `final_video.sh`: monta o vídeo cheio e o leve.
- Depois do `acaba.py`, nesta ordem: `furo.py` (fecha furos na espuma da roda), copiar os quadros 112–156 de `pos/` para `pos_esp/`, `borda.py` (alisa o contorno da espuma) e `pano.py 392 465` (espuma que atravessa o pano, cena do couro).
- `capa3d.py` + `txt/capa.js`: capa metade suja, metade limpa.
- Caminhos de textura e fonte apontam para a pasta de trabalho; baixar de novo pelas fichas de licença.
