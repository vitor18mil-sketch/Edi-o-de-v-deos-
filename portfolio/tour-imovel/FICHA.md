# Ficha: tour de imóvel a partir de fotos (teste de 6 s)

- **Para quem:** quem aluga casa por temporada e só tem fotos. Passa no Reels, no Story e no WhatsApp.
- **Sentir:** calma e vontade de estar ali. **Entender:** as fotos do anúncio viram um vídeo.
- **Frase única:** "Suas fotos viram uma visita."
- **Estilo:** cinema (um só). Devagar, sem rajada e sem letra de impacto.

## Técnicas
1. **Principal: câmera 3D dentro da foto.** Cada ponto da foto ganha distância e a câmera anda de verdade. Motivo: é a visita.
2. **Apoio: passagem pelo vidro.** O vidro alto da fachada é o da sala. Motivo: liga os cômodos sem inventar a casa.
3. **Apoio: água viva.** Ondulação leve só na piscina. Motivo: sem ela a fachada parece congelada.

## Fora, e por quê
Gerador de vídeo (pode inventar móvel), música e efeitos (só depois do movimento aprovado), títulos e logo (pedido do Vitor), gente, zoom em foto chapada, cozinha de outra casa.

## Visual travado
Luz de fim de tarde, sala levemente aquecida; verticais sempre retas; 1080x1920, 30 quadros/s; única letra: "projeto demonstrativo" pequeno (Montserrat).

| Tempo | O que se vê | Câmera | Vira a próxima |
|---|---|---|---|
| 0 a 3 s | fachada ao pôr do sol | avança sobre a piscina, indo para o vidro alto | acelera e atravessa o vidro |
| 3 a 6 s | sala com vista para o mar | chega freando, avança para a janela | fim do teste |

## Material
- Fotos: Pexels 31817157 e 31817163 (Ahmet ÇÖTÜR), mesma série. Não ficam no repositório.
- Modelos: Depth Anything V2 Small e LaMa (Apache 2.0). As versões maiores e o MoGe ficaram fora: licença não comercial.

## Skills
`diretor`, `coordenador-de-video`, `padrao-de-animacao`.

## Como refazer
Numa pasta com as duas fotos (`<id>.jpg`, 5200 px) e `model/` (`das.onnx`, `lama.onnx`), mais `letra.png` (1080x1920, transparente):
`1_profundidade.py 31817157 31817163` → `2_camadas.py fachada` e `sala` → `3_camera.py saida.mp4 0 180`. Precisa de libegl1 e libgl1-mesa-dri.
Os contornos em `2_camadas.py` são medidos para estas fotos; foto nova pede contorno novo.

## Teste de 6 s (01/01/2027): entregue, aguardando ok
Defeitos conhecidos: fachada ao entardecer e sala de dia; riscos nas espreguiçadeiras do fundo durante o mergulho no vidro; franja leve no canto do sofá; leve ondulação em algumas linhas da fachada.
