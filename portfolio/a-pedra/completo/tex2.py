from tex import um
from concurrent.futures import ThreadPoolExecutor as X
with X(4) as x:list(x.map(um,[(n,k,'4k') for n in('rock_boulder_dry','rock_08') for k in('Diffuse','Displacement')]))
