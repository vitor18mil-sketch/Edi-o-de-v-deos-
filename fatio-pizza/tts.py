import os,json,sys,base64,urllib.request as u
T="Saiu do forno! Hoje tem pizza! Qual é a sua? Pra quem ama um clássico: Marguerita! Tomate, manjericão... e queijo puxando! Pra quem gosta intenso: Pepperoni! Crocante na borda, derretendo no meio! Pra quem quer tudo: Fatiô Completa! Massa artesanal, molho da casa e muito queijo! Com refri geladinho! Escolheu? Então, pede Fatiô!"
def go(v,m,out,st,T=T,sp=1.0):
  b={"text":T,"model_id":m,"voice_settings":{"stability":st,"similarity_boost":.8,"style":.5 if 'v2' in m else 0,"use_speaker_boost":True,"speed":sp}}
  if 'v2' not in m or 'turbo' in m: b["language_code"]="pt"
  r=u.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_192",json.dumps(b).encode(),{"xi-api-key":os.environ["ELEVENLABS_API_KEY"],"Content-Type":"application/json"})
  try:j=json.load(u.urlopen(r,timeout=90))
  except u.HTTPError as e: print(out,e.code,e.read()[:300]);return
  open(out+'.mp3','wb').write(base64.b64decode(j['audio_base64']));json.dump(j['alignment'],open(out+'.json','w'))
  print(out,j['alignment']['character_end_times_seconds'][-1])
if __name__=='__main__': go(sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),sp=float(sys.argv[5]))
