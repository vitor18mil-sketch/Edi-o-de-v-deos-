# Ficha: tour de imóvel a partir de fotos (15 s)

- **Para quem:** quem aluga casa por temporada e só tem fotos. Passa no Reels, no Story e no WhatsApp.
- **Sentir:** calma e vontade de estar ali. **Entender:** as fotos do anúncio viram um vídeo.
- **Frase única:** "Suas fotos viram uma visita."
- **Estilo:** cinema (um só). Devagar, sem rajada e sem letra de impacto.

## Técnicas
1. **Principal: câmera 3D dentro da foto.** Cada ponto da foto ganha distância e a câmera anda de verdade. Motivo: é a visita.
2. **Apoio: passagem pelo vidro.** Toda troca atravessa uma janela. Motivo: liga os cômodos sem inventar a casa.
3. **Apoio: água viva.** Ondulação leve só na piscina. Motivo: sem ela a fachada parece congelada.

## Fora, e por quê
Gerador de vídeo (pode inventar móvel), efeitos sonoros (a calma vem só do piano), títulos e logo (pedido do Vitor), gente, zoom em foto chapada, cozinha de outra casa.

## Visual travado
Luz de fim de tarde, sala e quarto recoloridos para o entardecer (só cor, nunca forma); verticais sempre retas; 1080x1920, 30 quadros/s; única letra: "projeto demonstrativo" pequeno (Montserrat).

| Tempo | O que se vê | Câmera | Vira a próxima |
|---|---|---|---|
| 0 a 3,80 | fachada ao pôr do sol | avança sobre a piscina | mergulha no vidro alto |
| 3,80 a 7,61 | sala e mar | chega freando, avança para a janela | atravessa a janela |
| 7,61 a 11,42 | cama, depois banheira e vista | desliza da cama para a janela | atravessa a janela |
| 11,42 a 15 | piscina, mar e horizonte | passa pela coluna e repousa | fim |

## Material
- Fotos: Pexels 31817157, 31817163, 31817153 e 31817168 (Ahmet ÇÖTÜR), mesma série. Não ficam no repositório. A série não tem cozinha.
- Música: original, ElevenLabs Music, opção 1 (piano), 63 BPM; trocas na primeira batida de cada compasso. Pode em post e anúncio na internet; para entregar a cliente, ver a regra do `CLAUDE.md`.
- Modelos: Depth Anything V2 Small e LaMa (Apache 2.0). Versões maiores e MoGe fora: licença não comercial.

## Como refazer
Pasta com as fotos (`<id>.jpg`, 5200 px), `model/` (`das.onnx`, `lama.onnx`) e `letra.png` (1080x1920, transparente):
`0_musica.py mus` → `1_profundidade.py <ids>` → `2_camadas.py fachada|sala|quarto|piscina` → `3_camera.py saida.mp4 0 450`. Precisa de libegl1 e libgl1-mesa-dri.
Os contornos em `2_camadas.py` são medidos para estas fotos; foto nova pede contorno novo.

## Skills
`diretor`, `coordenador-de-video`, `padrao-de-animacao`.

## Histórico
- 01/01/2027: teste de 6 s (fachada e sala) aprovado ("Pode fazer").
- 01/01/2027: vídeo de 15 s entregue, aguardando ok. Inspetor reprovou a 1ª montagem (ilha deformada no fim, espreguiçadeira derretendo, trocas de 0,15 s, emendas no céu); corrigido: menos percurso, móveis rígidos, passagem de 0,58 s nascendo dentro do vidro, mar e piscina num plano só. Lição: **percurso curto de câmera vale mais que percurso longo**.
- Limites que ficaram: sombras de sol forte na sala (a foto é de dia); deslize no quarto é o trecho mais rápido; parte atrás dos objetos e da laje é pintada pelo programa.
