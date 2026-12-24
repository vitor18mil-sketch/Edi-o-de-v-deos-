# 3C: Salão narrado, "De volta à sua luz" (37 s)
Marca fictícia Studio Luz & Fio. Voz "Bianca" (opção 2, escolhida pelo Vitor em 24/12/2026). Só filmagem real (Pexels; IDs na `ficha.txt`). Entregue em 24/12/2026, **aprovado** em 24/12/2026.

Clipes, voz, música e vídeo pronto não ficam aqui (repositório público).
- `ext.sh` extrai os quadros · `voz_mapa.py` liga cada palavra ao quadro · `s3c.py` monta as cenas (`s3c.py PASTA q1 q2…` testa; `s3c.py PASTA p INICIO FIM` renderiza) · `roda.sh` renderiza em 4 processos · `mus3c.py` gera a música · `som_3c.py` mixagem (usa `ferramentas-som/mesa.py`) · `capa.py` capa · `final.sh` exporta e confere · `leve.sh` versão de WhatsApp de 5 MB em duas passadas · `anda.py` acha saltos e quadros parados.
- `s3c.py` importa a base de `../3a-morena-com-luz/s3a.py`; `capa.py` usa `monta_logo.py` do 3B.
## Lições
- **"O teste" não pode mostrar produto já aplicado:** usar a mão examinando uma mecha limpa. Quem é do ramo percebe.
- Frase sobre espelho pede espelho na tela.
- Marca estampada na capa: a área de limpeza tem que passar da marca com folga. Conferir com o brilho triplicado, em todos os quadros da cena.
- Letra nunca sobre olhos ou boca: trocar o plano, não só mover a letra.
- Clarear mechas por máscara fica manchado e amarela os dentes. Luz quente no quadro inteiro, com a pele protegida, funciona.
- Abrir com a primeira frase já escrita no quadro 0.
- Tempos de palavra do ElevenLabs podem vir adiantados no começo das frases: conferir com transcrição.
- `s3c.py p INICIO FIM` pula quadros que já existem: apagar os antigos antes de refazer um trecho.

## Versão 2 (24/12/2026, 36,5 s, a pedido do Vitor; aguardando ok)
- Mudou só o ritmo: 1 s do resultado antes do gancho, cartão final de 7 s para 3,5 s com marca, "MANDA LUZ NA DM" e assinatura juntos, cabelo com contraste e brilho levemente reforçados. Narração, letras e selo iguais; mesma trilha, com os compassos reencaixados.
- `v2.py` reaproveita os quadros da v1 (n = v1 + 30) e renderiza só os novos · `som_3c2.py` · `final2.sh` · `leve2.sh` · `anda2.py` · `capabase.py` (quadro limpo da capa).
- Capa nova em `../capas-grade/`.
- Lição: reforçar contraste no cabelo estoura a pele clara; `pele()` em `v2.py` segura só as altas luzes, com textura.
