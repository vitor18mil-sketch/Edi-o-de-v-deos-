# "Um segundo", versão 2

27,8 s, 834 quadros, 30 fps, 1080×1920, em looping. Feito em cima da música que o Vitor mandou (95 batidas por minuto, compassos 15 a 25, sem corte e sem filtro). Batida = 18,947 quadros.

O que mudou da versão 1: música única e inteira, cores naturais (roxo só na luz do olho, no anel fino e na logo), duas famílias de letra (Montserrat e Playfair), sem triângulos, sem túnel, sem "dobra".

| Quadros | Cena | Letra (quadro da batida) | Técnica |
|---|---|---|---|
| 0–75 | olho abre | um (0), segundo (19) | curva + borrão, mergulho na pupila |
| 76–226 | rajada: eclipse, lua, relógio, mecanismo, turbina, roda-gigante, buraco negro, fogos, duas flores, gota, lente | luz, céu, tempo, força, brilho, vida, tudo | mesmo círculo no mesmo lugar; giro que freia e acelera |
| 227–332 | planeta na íris (a música esvazia sozinha) | cabe o (231), mundo (246), inteiro. (265) | encaixe e câmera lenta |
| 332–378 | queda, uma altura por batida: planeta, céu (341), mar (360), onda (379) | | a nuvem esconde cada troca; corte com a espuma do mesmo lado |
| 379–454 | onda | inunda (407) | chegada na batida, desacelera |
| 455–530 | o tempo para | para. (455) | congelado, câmera anda, respingo em camadas |
| 531–586 | fogo na volta da batida | queima (549) | chamas filmadas sobem na frente da água parada |
| 587–681 | a câmera recua: torre com as cenas | Se dá para (606) imaginar, (625) | recuo; a torre gira uma cena por batida; cartões com as cenas rodando |
| 682–738 | galáxia vira íris | dá para (691) editar. (701) | encaixe |
| 739–833 | olho fecha, logo, volta ao começo | @vitorantonio.edita, Orçamento na DM | encaixe e looping |

Som: a música só com volume ajustado, mais dois efeitos reais (onda em 380, fogo em 531).

Clipes, música, sons, fontes e o vídeo pronto não ficam aqui (repositório público).

Arquivos: `cenas2.py` monta os quadros (usa `velho.py`, `faz.py`, `motor.py`, `lista.py`); `telas2.py` prepara as imagens da rajada; `relogio_limpo.py` apaga a gravação do mecanismo; `pega.py` extrai os clipes; `som.py` prepara o som (trocar MUSICA.mp4 pelo arquivo do Vitor); `monta.sh` e `confere.py` fecham e conferem.
