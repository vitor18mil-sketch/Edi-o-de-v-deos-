import sys,cv2,numpy as np
from seg import load,run
s=load('mod/isn.onnx',1);k=int(sys.argv[1])
J=[('B',i) for i in range(1,268)]+[('A',i) for i in range(110,345)]
for d,i in J[k::4]:
    a=run(s,cv2.imread(f'{d}/{i:04d}.jpg'),'isn');cv2.imwrite(f'm{d}/{i:04d}.png',(np.clip(a,0,1)*255).astype(np.uint8))
