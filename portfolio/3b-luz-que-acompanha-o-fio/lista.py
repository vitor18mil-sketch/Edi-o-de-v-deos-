A=[*range(0,72,8),71];B=[*range(72,140,8),139];B2=[*range(140,208,8),207];C=[*range(208,310,5),309];D=[*range(310,420,8),*range(420,450,10),449]
def _s(a,b,p):return [*range(a,b-1,p),b-1]
FU=_s(140,208,4)+_s(208,310,4)+_s(310,420,4)+[*range(420,450,10),449]
if __name__=='__main__':
    import sys;L=[*C,*D,*B2,*A,*B];print(*L[int(sys.argv[1])::2])
