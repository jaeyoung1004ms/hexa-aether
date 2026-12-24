import sys
WHO=sys.argv[1] if len(sys.argv)>1 else 'warlord'
import subprocess,time,base64
from playwright.sync_api import sync_playwright
import cv2,numpy as np
from PIL import Image
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,SUMMON_DEFS,MASTER_CLASSES,spawnSummon,camera,focusOnTile,hexDist,performAttack,HEX_DIRS};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8138','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':700},device_scale_factor=1.5,service_workers='block');g=c.new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8138/hexa-aether/');g.wait_for_timeout(1500);print(g.evaluate("document.getElementById('assetCountMini').textContent"))
    R=g.evaluate("""async(who)=>{const g=__g,s=g.state,W=ms=>new Promise(r=>setTimeout(r,ms));let c0;for(let sd=5;sd<60&&!c0;sd++){g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'wild',seed:sd,playerMasterId:'warlord',aiMasterId:'warlord',foe:g.FOE_LEVELS.easy});s.battleId++;s.isBusy=true;s.activeId=null;s.units.forEach(u=>u.hp=0);
     const F=s.tiles.filter(t=>t.terrain!=='pillar'),at=(q,r)=>F.find(t=>t.q===q&&t.r===r);const c=F.find(t=>[0,3].every(d=>{const h=g.HEX_DIRS[d],n=at(t.q+h.q,t.r+h.r),m=at(t.q+2*h.q,t.r+2*h.r);return n&&m})&&!t.isCrystal);if(!c)continue;c0=c;for(const t of F)if(g.hexDist(t,c)<4)t.height=1;
     const M=s.units.find(u=>u.isMaster&&u.team==='player');M.q=c.q;M.r=c.r;M.hp=M.maxHp=99;M.knockback=false;const MC=['summoner','paladin','thief','mage','ranger','assassin','eclipse'];if(MC.includes(who)){Object.assign(M,{classId:who,element:g.MASTER_CLASSES.find(x=>x.id===who).element,range:g.MASTER_CLASSES.find(x=>x.id===who).range})}else if(who!=='warlord'){const d=g.SUMMON_DEFS.find(x=>x.id===who);Object.assign(M,{isMaster:false,defId:who,classId:undefined,element:d.element,name:d.name,range:d.range})}const def=g.SUMMON_DEFS[0];const K=M.range>1?2:1;const mk=(d,t)=>{const h=g.HEX_DIRS[d],u=g.spawnSummon(def,'ai',c.q+h.q*K,c.r+h.r*K,(d+3)%6);u.hp=u.maxHp=99;return u};const L=mk(3),Rr=mk(0);M.facing=3;g.camera.zoom=K>1?1.35:1.9;g.focusOnTile(c.q,c.r);await W(1200);
     const cv=document.getElementById('hexCanvas'),o=[];let on=true;const t0=performance.now();const k=cv.width/cv.clientWidth,w=(M.range>1?300:250)*k,h=(M.range>1?276:230)*k;const tmp=document.createElement('canvas');tmp.width=375;tmp.height=345;const x=tmp.getContext('2d');const f=()=>{x.drawImage(cv,cv.width/2-w/2,cv.height/2-h*.62,w,h,0,0,375,345);o.push([performance.now()-t0,tmp.toDataURL('image/jpeg',.93),M.atkFrame]);if(on)requestAnimationFrame(f)};f();
     await W(350);await g.performAttack(M,L,{ignoreCounter:true});await W(450);await g.performAttack(M,Rr,{ignoreCounter:true});await W(400);on=false;return o}}""",WHO)
    b.close();print(E,len(R),'프레임',{k:sum(x[2]==k for x in R) for k in(0,1,2)})
finally:srv.kill()
im=[cv2.imdecode(np.frombuffer(base64.b64decode(u.split(',')[1]),np.uint8),1)[...,::-1] for _,u,_ in R];T=[t for t,*_ in R]
keep=[0]
for i in range(1,len(T)):
    if T[i]-T[keep[-1]]>=38:keep.append(i)
G=[Image.fromarray(cv2.resize(im[i],(300,276),interpolation=cv2.INTER_AREA)).quantize(96,dither=0) for i in keep];D=[max(30,int(T[b]-T[a])) for a,b in zip(keep,keep[1:])]+[300]
G[0].save(f'attack_{WHO}.gif',save_all=True,append_images=G[1:],duration=[round(d*1.0,-1) for d in D],loop=0)
idx=[next(i for i,x in enumerate(R) if x[2]==0),next(i for i,x in enumerate(R) if x[2]==0)+6]+[i for i,x in enumerate(R) if x[2]==1][1:4]+[i for i,x in enumerate(R) if x[2]==2][1:3]
if WHO in('ranger','x','nix','undine','mage','summoner','eclipse'):
    st=next(i for i,x in enumerate(R) if x[2]==0);en=next(i for i,x in enumerate(R) if x[2]==2)+3;idx=[st+(en-st)*k//7 for k in range(8)]
half=len(R)//2;idx+= [i for i,x in enumerate(R) if x[2]==1 and i>half][2:3]
Image.fromarray(np.vstack([np.hstack([im[i] for i in idx[:4]]),np.hstack([im[i] for i in idx[4:8]])])).save(f'ai_{WHO}.png')
