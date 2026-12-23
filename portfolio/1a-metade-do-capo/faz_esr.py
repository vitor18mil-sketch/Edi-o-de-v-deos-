# converte o Real-ESRGAN general x4v3 (SRVGGNetCompact) para ONNX sem precisar do torch
import zipfile,pickle,numpy as np,onnx
from onnx import helper as H,numpy_helper as N,TensorProto as T
z=zipfile.ZipFile('esr.pth');raiz=z.namelist()[0].split('/')[0]
class St: pass
def reb(st,off,size,stride,*a): return st[off:off+int(np.prod(size))].reshape(size).copy()
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if n in('_rebuild_tensor_v2',):return reb
        if n=='OrderedDict':
            from collections import OrderedDict;return OrderedDict
        if n in('FloatStorage','HalfStorage'):return n
        raise Exception((m,n))
    def persistent_load(s,p): return np.frombuffer(z.read(f'{raiz}/data/{p[2]}'),'<f4' if p[1]=='FloatStorage' else '<f2')
d=U(z.open(f'{raiz}/data.pkl')).load();d=d.get('params',d);k=list(d);print(len(k),k[:4],k[-2:],d[k[0]].shape,d[k[-2]].shape)
n=[];ini=[];x='x';ids=sorted({int(a.split('.')[1]) for a in k})
for i in ids:
    w=d[f'body.{i}.weight'].astype('f4')
    if w.ndim==4:
        ini+=[N.from_array(w,f'w{i}'),N.from_array(d[f'body.{i}.bias'].astype('f4'),f'b{i}')];n.append(H.make_node('Conv',[x,f'w{i}',f'b{i}'],[f'o{i}'],pads=[1]*4))
    else:
        ini.append(N.from_array(w.reshape(-1,1,1),f'w{i}'));n.append(H.make_node('PRelu',[x,f'w{i}'],[f'o{i}']))
    x=f'o{i}'
n.append(H.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'))
ini.append(N.from_array(np.array([1,1,4,4],'f4'),'sc'));n.append(H.make_node('Resize',['x','','sc'],['up'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'));n.append(H.make_node('Add',['ps','up'],['y']))
g=H.make_graph(n,'g',[H.make_tensor_value_info('x',T.FLOAT,[1,3,None,None])],[H.make_tensor_value_info('y',T.FLOAT,None)],ini)
onnx.save(H.make_model(g,opset_imports=[H.make_opsetid('',17)],ir_version=9),'esr.onnx')
