from film import *;import time
ts=[float(x) for x in sys.argv[2:]];o=[]
for t in ts:
  a=time.time();o.append(render(t,10));print(t,round(time.time()-a,1),flush=True)
cv2.imwrite(B+sys.argv[1],np.hstack(o))
