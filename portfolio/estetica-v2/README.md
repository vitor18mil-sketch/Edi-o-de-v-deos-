# Portfólio VA: estética automotiva (versão 3, 22,6 s, 1080x1920, 30 fps)

Substitui `portfolio/estetica`, reprovada pelo Vitor. A base da v2 foi aprovada; a v3 refaz cor, fontes e assinatura.

- Só imagem real, de uma única filmagem (Tima Miroshnichenko, Pexels): 6872065, 6872066, 6872068, 6872070, 6872071, 6872072, 6872073, 6872093, 6872466, 6872476, 6872477. Baixar como `ID.mp4`: verticais em 1440x2560, horizontais em 3840x2160.
- Fontes em `assets/`: `frase.ttf` (Archivo, largura 125, peso 700), `m600.ttf` e `m800.ttf` (Montserrat). Vêm de `@fontsource-variable/archivo` e `@fontsource/montserrat`.
- Também em `assets/`: `logo-com-nome-fundo-escuro.png` e `simbolo-transparente.png`, de `identidade/`.
- "CUIDADO" atrás do profissional usa `rvm_mobilenetv3_fp32.onnx`.
- Uso: `python3 montar.py clipes modelo.onnx`, depois `./fechar.sh pasta_sons`. Sons CC0 listados em `som.py`.
- A função `marca()` é a assinatura VA, para reaproveitar em todas as peças.
