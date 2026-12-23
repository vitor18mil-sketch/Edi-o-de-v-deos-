# Portfólio VA: estética automotiva (18,5 s, 1080x1920, 30 fps, 120 BPM)

| Tempo | Cena | Clipe (Pexels) |
|---|---|---|
| 0–3 | BRILHO atrás do carro, luz correndo na lataria | 6157781 |
| 3–5 | Espuma cobre e revela | 32010541 |
| 5–7,5 | "À MÃO" atrás do profissional | 32010549 |
| 7,5–10,5 | Politriz e gotas em 3D | 37614851 |
| 10,5–12,5 | Quatro cortes de detalhe | 6872477, 12370189, 6157781 |
| 12,5–15,5 | Colagem antes × depois (efeito simulado, avisado na tela) | 6157781 |
| 15,5–18,5 | Assinatura | |

- Selo "demonstração de técnica" do começo até a assinatura. Textos entre y 220 e 1400. Sem contorno roxo no recorte.
- Uso: `python3 preparar.py clipes modelos assets video`, o mesmo com `carro`, depois `./montar.sh pasta_sons`.
- Nomes dos clipes: `pre` 6157781, `esp` 32010541, `det` 32010549, `pol` 37614851, `esponja` 6872477, `vap` 12370189.
- Modelos: `rvm_mobilenetv3_fp32.onnx` (RobustVideoMatting) e `isnet.onnx` (isnet-general-use, do rembg).
- `assets/` leva também three.js, fontes e logo, como em `teste-camadas-va/README.md`. Clipes, sons e vídeo ficam fora do repositório público.
