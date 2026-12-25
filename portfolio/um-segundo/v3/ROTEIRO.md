# "Um segundo", versão 3 (música Épica)

Mesmas cenas da versão 2, com o tempo refeito em cima da música original escolhida pelo Vitor em 25/12/2026 (opção 3, "Épica", ElevenLabs). 27,8 s, 834 quadros, 30 fps, looping.

**O que se aprendeu:** acertar só a contagem reta (uma troca por batida) não basta. Cada música tem o próprio fraseado: medir golpe por golpe (`mapa2.py`) e montar em cima dele.

- Partes cheias: golpes nos passos 0, 4, 8, 10 e 12 de cada compasso (16 passos). A rajada troca nesses passos, mais o 14; a torre gira em 4, 8, 10 e 12.
- Queda: sem bateria. As trocas caem nas notas soltas: cabe o (237), mundo (251), inteiro. (265), céu abre (332), onda (388), inunda (403), para. (464). A luz do fogo sobe com a subida da música (497) e o fogo entra na volta (531).
- Final: olho fecha e a logo bate juntos (739), @ (748), Orçamento na DM (758), volta ao começo (818).
- Câmera: tranco de 1,2% a 2,2% em cada golpe, com volta em curva.
- Som: a música, um pouco mais de ataque nas notas soltas da queda, e dois efeitos (onda 389, fogo 531).

`cenas3.py` usa os arquivos de `../v2/`. `sinc.py` mede som contra imagem no MP4 pronto.
