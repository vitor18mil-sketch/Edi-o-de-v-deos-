# Falta uma fatia (pizzaria, 27,2 s)
Vídeo de venda do @vitorantonio.edita. Pizzaria e aplicativo fictícios, com aviso na tela.

**Versão 3 (visual refeito, 25/12/2026).** História, voz e tempos são os mesmos da versão 2. O Vitor recusou o visual dela: "cores chapadas, não parece algo profissional, ícones e tudo mais".

O que mudou, e vale para os próximos:
- **Roxo é luz, não tinta.** Sem fundo roxo liso e sem raios. O fundo é o forno real, fora de foco, com luz roxa de recorte.
- **Objeto com material e luz físicos** (Blender/Cycles): celular de titânio e vidro, pratos de cerâmica, impressora, papel e carimbo.
- **Tela do app com a foto em primeiro lugar**, fundo escuro, uma família só de ícones finos (Phosphor, licença MIT).
- **Texto sem caixa inclinada:** linha leve + linha forte, subindo por máscara. Caixa roxa só na palavra que importa.
- **Acabamento de câmera:** profundidade de campo, borrão de movimento e grão fino.

Conferir sempre: textura que espelha ou estica (forma manchas), letra branca sobre queijo, corte misturado pelo borrão de movimento, enquadramento igual dos dois lados do corte.

Arquivos:
- `cena3d.py A|B|C QUADROS PASTA AMOSTRAS ESCALA`: celular (A e B) e comanda (C) no Blender. Um processo por vez.
- `ui.js`, `ui.html`, `roda_ui.js`: tela do app e comanda, quadro a quadro.
- `pos.py`: amplia o render, devolve a nitidez das letras e imprime "sem vídeo" nos pratos vazios (`selo.js` gera a arte).
- `cena.js`, `base.js`, `icone.js`, `index.html`: pizza, forno, textos e tela final (three.js + canvas).
- `roda.js PASTA LISTA`: grava os quadros. `mix.py`: voz, música e efeitos.
- Não ficam aqui (repositório público): clipes, voz, música, sons e vídeo pronto. Fontes em `sons_e_licencas.txt`.
