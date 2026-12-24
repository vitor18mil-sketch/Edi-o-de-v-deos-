# narração cortada só no silêncio entre frases; f0 = quadro em que a frase começa no vídeo
import json,re
a=json.load(open('/tmp/claude-0/s/699197924864/scratchpad/sc/vz/bianca-v4.json'));t=''.join(a['characters']);s=a['character_start_times_seconds'];e=a['character_end_times_seconds']
W=[(m.group(),s[m.start()],e[m.end()-1]) for m in re.finditer(r'\S+',t)]
R={2:.42,3:.70,4:.86,5:.96,6:1.36,11:3.26,12:3.62,13:3.98,14:4.62};W0=[w[1] for w in W]      # começo real medido na gravação (o arquivo de tempos vinha adiantado)
I=[0,11,29,42,58,70];Q=[15,117,351,540,750,918]      # primeira palavra e quadro de cada frase
VOZ=[];PAL=[]
for n,i in enumerate(I):
    j=I[n+1] if n<5 else len(W);z=W[j-1][2];VOZ.append((W[i][1],z,Q[n]));PAL+=[(W[k][0],round(Q[n]+(R.get(k,W[k][1])-W[i][1])*30)) for k in range(i,j)]
if __name__=='__main__':
    print(VOZ);print([(i,*p) for i,p in enumerate(PAL)])
