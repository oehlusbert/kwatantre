import json,subprocess,numpy as np,soundfile as sf
from neural import speak,SR
subprocess.run(['node','-e','''
const fs=require("fs"),{Speak:K}=require("./site/speak.js");K.load(JSON.parse(fs.readFileSync("site/words.json")));K.index(JSON.parse(fs.readFileSync("site/back.json")));
const A=[["I love you.",["u"]],["The bridge is closed.",["a"]],["The bridge is closed.",["e","e","a"]],["A ship sank near the island last night.",["ën"]],["What is your name?",[],null],["May I come in?",[],"yes"],["All human beings are born free and equal in dignity and rights.",["o"]],["Last night I opened the door to a cat.",["a"]]];
fs.writeFileSync("data/gal.json",JSON.stringify(A.map(([t,s,r])=>({t,s,r,w:K.speak(t).map(x=>x.w).join(" "),a:r?K.speak(r)[0].w:null}))))'''],check=True)
G=json.load(open('data/gal.json'));out=[]
for i,g in enumerate(G):
    q=g['t'].endswith('?');ph=(' '.join(g['s'])+' , ' if g['s'] else '')+g['w']+(' shë ?' if q else ' .');v='if_sara' if i%2==0 or q else 'im_nicola'
    y,r,_=speak(ph,v,.95);A=[np.zeros(1200),y/np.abs(y).max()*.75]
    if g['a']: z,_,_=speak(g['a']+' .','im_nicola',.85);A+=[np.zeros(1500),z/np.abs(z).max()*.75]
    sf.write('data/g.wav',np.concatenate(A+[np.zeros(3000)]),SR);subprocess.run(f'ffmpeg -y -loglevel error -i data/g.wav -af loudnorm=I=-17:TP=-1.5 -ar 44100 -ac 1 -b:a 80k site/say{i}.mp3',shell=True,check=True);print('REC',i,round(r,1),ph,g['a'])
