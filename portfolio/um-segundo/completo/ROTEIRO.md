# Um segundo: vídeo completo (28,8 s, 9:16, 30 fps, 150 batidas por minuto)

Pedido do Vitor em 25/12/2026: 25 a 30 s, uma coisa se transforma na outra, em looping, sem ficar preso no olho, hip-hop com reverb, quedas, subidas e remix. **Versão 1 não aprovada em 25/12/2026** (sem identidade, fora do ritmo, partes que não casam, música parecendo cortada em 4,8 s). A versão 2 será montada sobre a música que o Vitor vai mandar.

| Quadros | Imagem | Letra | Som |
|---|---|---|---|
| 0 a 47 | olho fechado, luz roxa, abre, câmera entra na pupila | um segundo | batida abafada, relógio |
| 48 a 143 | rajada de 16 imagens no mesmo círculo, começa lenta e acelera | luz, céu, tempo, força, vida, tudo | batida cheia, gagueja no fim |
| 144 a 239 | planeta dentro da íris, câmera entra nele | cabe o mundo inteiro. | golpe, reverb, grave some e volta subindo |
| 226 a 287 | queda pelas nuvens até a rua | | batida ao contrário |
| 288 a 335 | cidade, a rua sobe e dobra por cima | dobra | volta de uma vez |
| 332 a 383 | túnel com parede de rua filmada de cima, as luzes viram fogo | | batida cheia, gagueja |
| 384 a 430 | fogo | queima | batida cheia |
| 430 a 456 | a tela gira 180 graus, a chama vira tinta | | fita para e volta ao contrário |
| 456 a 528 | tinta na água, a onda cresce dentro dela com espuma na borda | | abafado, abre aos poucos |
| 526 a 575 | onda, freia e congela | inunda / para. | cheio, fita para |
| 576 a 690 | torre com todas as cenas suspensas, três andares girando | Se dá para imaginar, | quase silêncio, reverb, caixa acelera |
| 672 a 767 | redemoinho, galáxia, a galáxia é a íris, o olho fecha | dá para editar. | a volta mais forte, picotada, sugada |
| 768 a 863 | logo, @vitorantonio.edita, Orçamento na DM; volta ao quadro 0 | | golpe, cauda, batida longe |

## Como refazer
`pega.py` e `extrai.py` (tiram os quadros dos clipes), `prep.py`, `cenas.py` (todos os quadros, cerca de 12 minutos; os quadros da torre dependem dos anteriores), `remix.py`, `monta.sh`, `confere.py`.
Remix: `remix.py trap_0 .035 2,2,3,4,5,6,10,11,12,13,14,15,9,1,16,17,16 remA.wav 3 3` (música 1) e `remix.py soul_1 .037 2,2,3,4,5,6,8,7,10,11,12,13,9,1,14,16,14 remC.wav -5 -3` (música 2).
Cuidado: chamar `cv2.setNumThreads(1)` antes de dividir em processos, senão trava.

## Fontes
- Pexels, além dos clipes do teste: 11745320 (cidade entre nuvens), 855557 (nuvens), 37675189 (rua à noite), 32976289 (cidade; usar só a faixa direita, o resto tem marcas reais), 19298496, 4389495, 29936073, 11804373 (fogo), 9669108 (tinta), 33672927 (onda), 856528 (galáxia).
- Música e efeitos: ElevenLabs (plano Creator). Post e anúncio pago na internet; não TV, rádio nem cinema.
- Clipes, músicas e vídeo pronto não ficam aqui.
