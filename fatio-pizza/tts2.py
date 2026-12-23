import tts,concurrent.futures as c
T="[excited] Saiu do forno! Hoje tem pizza! [curious] Qual é a sua? [excited] Pra quem ama um clássico: Marguerita! Tomate, manjericão... e queijo puxando! [mischievously] Pra quem gosta intenso: [excited] Pepperoni! Crocante na borda, derretendo no meio! Pra quem quer tudo: Fatiô Completa! Massa artesanal, molho da casa, e muito queijo! E um refri bem gelado! Escolheu? Então, pede Fatiô!"
J=[('33B4UnXyTNbgLmdEDh5P','kA',.3),('33B4UnXyTNbgLmdEDh5P','kB',.5),('7lu3ze7orhWaNeSPowWx','lA',.3),('7lu3ze7orhWaNeSPowWx','lB',.5)]
with c.ThreadPoolExecutor(4) as e: list(e.map(lambda j:tts.go(j[0],'eleven_v3','vo/'+j[1],j[2],T=T,sp=1.1),J))
