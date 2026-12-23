# Portfólio VA: estética automotiva, versão 2 (22 s, 1080x1920, 30 fps)

Substitui `portfolio/estetica`, reprovada pelo Vitor (infantil, fontes e objetos ruins, recorte do teto com defeito).

- Só imagem real, de uma única filmagem (Tima Miroshnichenko, Pexels): 6872065, 6872066, 6872068, 6872070, 6872071, 6872072, 6872073, 6872093, 6872466, 6872476, 6872477.
- Baixar como `ID.mp4`: verticais em 1440x2560, horizontais em 3840x2160.
- Uma fonte só: Inter Tight (`@fontsource/inter-tight`, convertida para `assets/it500.ttf` e `assets/it600.ttf`). Logo de `identidade/` também em `assets/`.
- Um efeito de camada: "cuidado" atrás do profissional, preso ao movimento do fundo (`rvm_mobilenetv3_fp32.onnx`).
- Cortes no pulso da trilha, a cada 72 quadros a partir do 12.
- Uso: `python3 montar.py clipes modelo.onnx`, depois `./fechar.sh pasta_sons`. Sons CC0 listados em `som.py`.
