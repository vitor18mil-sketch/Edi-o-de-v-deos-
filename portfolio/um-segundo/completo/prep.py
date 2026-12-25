import sys;from motor import *
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    with ProcessPoolExecutor(3) as x:list(x.map(tela,[r[1] for r in RJ]))
