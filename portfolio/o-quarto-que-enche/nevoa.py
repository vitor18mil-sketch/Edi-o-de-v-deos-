# nevoa do filme: um grupo so, com valores que mudam no tempo. Soma o caminho dentro do aquario com o caminho dentro da agua do quarto
VAL={}
def _grupo():
    G=D.node_groups.new('nevoa','ShaderNodeTree');f=G.interface
    for n,io in(('dens','INPUT'),('tanque','INPUT'),('fac','OUTPUT')):f.new_socket(n,in_out=io,socket_type='NodeSocketFloat')
    f.new_socket('cor',in_out='OUTPUT',socket_type='NodeSocketColor');N,L=G.nodes,G.links;i=N.new('NodeGroupInput');o=N.new('NodeGroupOutput')
    for k,v in(('nivel',-.9),('camz',.8),('dt',1.),('dq',.15),('cheio',0.)):VAL[k]=N.new('ShaderNodeValue').outputs[0];VAL[k].default_value=v
    g=N.new('ShaderNodeNewGeometry');p=N.new('ShaderNodeSeparateXYZ');q=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],p.inputs[0]);L.new(g.outputs['Incoming'],q.inputs[0]);cd=N.new('ShaderNodeCameraData')
    tq=conta(N,'MULTIPLY',conta(N,'MULTIPLY',conta(N,'DIVIDE',conta(N,'MAXIMUM',p.outputs[1],0),conta(N,'MAXIMUM',conta(N,'ABSOLUTE',q.outputs[1]),.25)),VAL['dt']),i.outputs['tanque'])
    lo=conta(N,'MINIMUM',p.outputs[2],VAL['camz']);hi=conta(N,'MAXIMUM',p.outputs[2],VAL['camz']);fr=conta(N,'MINIMUM',conta(N,'MAXIMUM',conta(N,'DIVIDE',conta(N,'SUBTRACT',VAL['nivel'],lo),conta(N,'ADD',conta(N,'SUBTRACT',hi,lo),.0005)),0),1)
    qt=conta(N,'MULTIPLY',conta(N,'MULTIPLY',cd.outputs['View Distance'],fr),VAL['dq'])
    L.new(conta(N,'SUBTRACT',1,conta(N,'EXPONENT',conta(N,'MULTIPLY',conta(N,'MULTIPLY',conta(N,'ADD',tq,qt),i.outputs['dens']),-1))),o.inputs['fac'])
    m=N.new('ShaderNodeMix');m.data_type='RGBA';L.new(VAL['cheio'],m.inputs[0]);L.new(rampa(N,conta(N,'DIVIDE',p.outputs[2],AG),NEV),m.inputs[6]);L.new(rampa(N,conta(N,'DIVIDE',conta(N,'ADD',p.outputs[2],.85),2.8),NEV),m.inputs[7]);L.new(m.outputs[2],o.inputs['cor']);return G
NG_NEVOA=_grupo()
def nevoa(N,dens=1.,tanque=1.):
    g=N.new('ShaderNodeGroup');g.node_tree=NG_NEVOA;g.inputs['dens'].default_value=dens;g.inputs['tanque'].default_value=tanque;return g.outputs['fac'],g.outputs['cor']
