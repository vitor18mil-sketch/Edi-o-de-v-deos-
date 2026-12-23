# 3B: Salão animado, "A luz que acompanha o fio" (15 s)
Cabelo em fios 3D (Blender/Cycles), mulher de costas, sem personagem em vetor. Marca fictícia Studio Luz & Fio.
- `cabelo.py` gera os fios · `cena.py` material e corpo · `filme.py` luz, câmera e pincel (variável `SO`: `pincel`, `frente`, `fundo`, `cabelo`) · `lista.py` quadros-chave.
- `monta.py` interpola, junta as camadas, corrige o tom e põe textos · `som_3b.py` mixagem · `final.sh` exporta e confere.
## Lições
- Renderizar mulher e cenário em **camadas separadas**: interpolar tudo junto deforma o arco. O cenário usa um movimento único (homografia).
- Na borda do quadro, usar só o quadro-chave que tem imagem ali; repetir a borda "dobra" o cabelo.
- Luz alta sobre a cabeça cria linha reta de brilho ("touca"): manter a luz baixa.
- Laranja perto da raiz parece clareamento sem matização: puxar para mel/bege.
- Pincel de mecha: chato, cerda reta, com produto na ponta. O redondo parece de maquiagem.
- Chamada com a palavra entre aspas: MANDA “LUZ” NA DM.
