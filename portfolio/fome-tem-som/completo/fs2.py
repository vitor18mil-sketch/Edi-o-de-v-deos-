import re
s=open('/tmp/claude-0/s/747488133340/scratchpad/src/fs.py').read()
s=re.sub(r"dict\(chapa=.*?\)\.items\(\)","dict(brasa=['fire crackle','campfire crackling','embers crackling'],croc=['crunch bite','crispy crunch','eating chips crunch','toast bite']).items()",s,1)
s=s.replace("'meat sizzling and crackling on a hot grill','a big burst of fire, flame whoosh'","'fire crackling and popping','a crunchy bite into crispy food'").replace("t=='chapa'","t=='brasa'").replace("('chapa','fogo')","('brasa','croc')").replace('fs/l.json','fs/l2.json').replace('[1 TO 90]','[0.2 TO 60]')
exec(s)
