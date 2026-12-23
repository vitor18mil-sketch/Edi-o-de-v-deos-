L='https://www.pexels.com/'
com="Vídeos e fotos: Pexels, licença Pexels (uso comercial liberado, sem crédito obrigatório).\nPastilha gasta, pastilha nova e caixa: 3D próprio (avisado na tela).\nMúsica e efeitos: ElevenLabs. ATENÇÃO: só post normal; para anúncio pago ou vídeo de cliente, trocar a música.\nOficina Ponto Certo é marca fictícia (projeto demonstrativo)."
open('entrega/ficha_oficina_real.txt','w').write(f"""OFICINA REAL EDITADO: "Essa peça chegou aqui hoje"
Duração 22,4 s | 1080x1920 | 30 qps | H.264 | -14 LUFS
TEXTOS: ESSA PEÇA CHEGOU AQUI HOJE. / OLHA QUANTO MATERIAL JÁ FOI EMBORA. / É ESSE BARULHO QUE VOCÊ OUVE AO FREAR. / DIAGNÓSTICO ANTES. NÃO NO ACHISMO. / SAI A VELHA. ENTRA A NOVA. CONFERE TUDO. / E A PEÇA VELHA VOLTA PRA VOCÊ VER. / OUVIU UM BARULHO DIFERENTE? MANDA UM ÁUDIO NO WHATSAPP
{com}
FONTES
Vídeos: {' '.join(L+'video/'+i+'/' for i in('8470304','8987301','7564880','4489872'))}
Fotos: {' '.join(L+'photo/'+i+'/' for i in('8651900','6870299','30470930','34277926'))}
""")
open('entrega/ficha_oficina_comercial.txt','w').write(f"""OFICINA COMERCIAL NARRADO: "Você aprova antes"
Duração 30 s | 1080x1920 | 30 qps | H.264 | -14 LUFS
NARRAÇÃO (ElevenLabs v4, voz 2 "Lucas", escolhida pelo Vitor): Todo motorista conhece esse momento: um barulho novo, e a dúvida vem junto. É problema sério? Quanto vai custar? Dá pra confiar? Na Oficina Ponto Certo, você recebe o diagnóstico com foto e o orçamento antes de qualquer troca. Você aprova, a gente executa. E a peça que saiu volta com você. Sem surpresa na hora de pagar. Sem peça trocada à toa. Oficina Ponto Certo. Chama no WhatsApp e agenda sua revisão.
{com}
FONTES
Vídeos: {' '.join(L+'video/'+i+'/' for i in('8630309','8104040','8102794','9174926','4489872','6611949','7564880'))}
Fotos: {' '.join(L+'photo/'+i+'/' for i in('30470930','6870299','34277926'))}
""")
