import subprocess,numpy as np
P=[]
for c,o,t0,k0,n in((124821,'A',3.25,-60,76),(124829,'B',1.67,0,120)):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'{c}.mp4','-vf','scale=480:270,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    v=np.frombuffer(r,'u1').reshape(-1,270,480).astype(float);d=abs(np.diff(v,axis=0)).mean((1,2))
    u=[0]+[i+1 for i in range(len(d)) if d[i]>.35*np.median(np.sort(d[max(0,i-3):i+4])[-4:])]
    a=int(np.searchsorted(np.array(u)/59.94,t0))+k0;s=u[a:a+n];print(o,len(u),'unicos; usa',len(s),'de %.2f a %.2f s'%(s[0]/59.94,s[-1]/59.94),'(quadro 61: %.2f)'%(s[60]/59.94))
    P.append(subprocess.Popen(['ffmpeg','-v','error','-y','-i',f'{c}.mp4','-vf','select='+'+'.join(f'eq(n\\,{i})' for i in s),'-fps_mode','vfr','-q:v','2',f'{o}/%03d.jpg']))
[p.wait() for p in P]
