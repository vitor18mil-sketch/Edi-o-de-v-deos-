# 2B: o freio explodido (oficina, animado)

17 s, 30 qps, 512 quadros, 112,5 BPM (16 quadros por batida). Marca fictícia Oficina Ponto Certo.

1. `anim.py SAIDA 810 1440 12 0-512`: 3D no Blender/Cycles. Peças em `freio.py`, que reaproveita a roda de `../1b-garagem-espelho-3d/`.
2. `monta.py SAIDA f p J N`: letreiros, fundos e transições por cima do 3D.
3. `som.py`: mixagem com efeitos e música do ElevenLabs (os áudios não ficam no repositório).
4. `final_video.sh`: exporta o MP4 completo e o do WhatsApp.

O que o agente no papel de cliente pegou, para não repetir: pastilha mora na lateral do disco e não no eixo; disco tem furo e não pino; porca aperta em estrela; comparar peças sempre no mesmo ângulo; frase importante fica pelo menos 1 s inteira na tela.
