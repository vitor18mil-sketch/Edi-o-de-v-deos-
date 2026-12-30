# Versão 3 (82,6 s, "o show"): como refazer

Sem música nem vídeo aqui. Tudo na tela é calculado em código.

1. `python ceu.py` (uma vez) → `ceu32.npy`. As nuvens de cor (`vol1.npy` a `vol4.npy`) são criadas sozinhas na primeira vez (`vol.py`).
2. `python cena3.py fotos 55.2 80.8` mostra quadros soltos (pasta `m/`).
3. `bash roda.sh 1` calcula o filme em 4 processos (cerca de 2 h, 4 GB em `q/`); `roda.sh 4` faz um rascunho.
4. `python mix.py` prepara a música (só volume, sem limitador), `python conf.py` confere ritmo, quadros parados e o laço.
5. `python monta.py saida.mp4 1 15` põe a marca e a música.

Lições: nuvem de cor feita só de pontos vira névoa; com volume, sombra própria e relevo vira pó. Nuvem nova na frente, a velha some antes de a câmera chegar nela. Bicho contra a nuvem precisa de duas telas (fundo e bicho) para o contorno não serrilhar. Peixe nunca colado na câmera.
