import cv2,subprocess,numpy as np
S=[('a0',0,0,74),('a1',74,74,144),('e0',144,144,158),('e1',158,158,174),('e2',174,174,194),('e3',194,194,216),('f0',216,216,254),('f1',254,254,288),('f2',288,288,324),('f3',324,324,358),('g0',358,358,396),('g1',396,396,424),('h0',424,424,432),('g2a',432,432,450),('g2b',450,450,468),('g3a',468,468,486),('g3b',486,486,504),('d0a',504,504,543),('d0b',543,543,580),('d1a',580,580,620),('d1b',620,620,657),('d2',657,657,727),('d3',727,727,810)]
L=[]
for k,(f,o,a,b) in enumerate(S):L.append(f"[{k}:v]trim=start_frame={a-o}:end_frame={b-o},setpts=PTS-STARTPTS[v{k}]")
fc=';'.join(L)+';'+''.join(f'[v{k}]' for k in range(len(S)))+f'concat=n={len(S)}:v=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]'
c=['ffmpeg','-y','-v','error']
for s in S:c+=['-i',f'sh_{s[0]}.mp4']
c+=['-i','t3.wav','-filter_complex',fc,'-map','[v]','-map',f'{len(S)}:a','-c:v','libx264','-preset','medium','-crf','16','-maxrate','28M','-bufsize','40M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r','30','-c:a','aac','-b:a','256k','-movflags','+faststart','entrega/uma_cena_seis_mundos.mp4']
subprocess.run(c,check=True)
