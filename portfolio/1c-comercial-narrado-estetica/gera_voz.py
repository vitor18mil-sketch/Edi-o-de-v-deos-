import sys;sys.path.insert(0,'/tmp/claude-0/s/699197924864/scratchpad/voz')
from gen import tts,V
T="Você lembra de quando seu carro brilhava assim? O tempo, o sol e a lavagem errada vão apagando ele aos poucos. Aqui, cada carro passa por inspeção antes de qualquer produto encostar na pintura. O resultado não é milagre. É técnica, etapa por etapa, sem pressa. Você entrega a chave, e busca o carro com cara de novo. Garagem Espelho. Manda a foto do seu carro no WhatsApp e pede sua avaliação."
print(len(T))
for i,n in enumerate(('borges','moretti','davi'),1):tts(V[n],T,f'voz_{i}_{n}','eleven_v4',stability=.5,style=.1)
