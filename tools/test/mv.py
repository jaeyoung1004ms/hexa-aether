# 이동 다시 고르기(손가락 탭으로)와 넉백 미리보기. mv.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,nextTurn,hexToPixel,updateHUD,hexDist,getReachable,moveOptions,performAttack,selectActive,forecast,focusOnTile,HEX_DIRS,autoEnd,pickTarget};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8143','-d','www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[]
def T(n,v):print(('ok  ' if v else 'FAIL'),n)
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8143/hexa-aether/');g.wait_for_timeout(1500)
    U="const G=__g,s=G.state,u=s.units.find(x=>x.id===s.activeId);"
    def start(m,who):
      g.evaluate("([m,who])=>{const g=__g;g.startBattle({mode:'free',mapId:'plains',size:'S',shapeId:'wild',seed:5,playerMasterId:m,aiMasterId:'mage',foe:g.FOE_LEVELS.easy});const s=g.state;s.battleId++;s.isBusy=false;s.units.forEach(u=>u.oaTimer=30);s.units.find(u=>u.team==='player'&&(who==='m'?u.isMaster:!u.isMaster)).oaTimer=0;g.nextTurn();g.camera.zoom=1.3}",[m,who]);g.wait_for_timeout(200);g.evaluate("()=>{"+U+"s.menuId=null;G.updateHUD();G.focusOnTile(u.q,u.r)}");g.wait_for_timeout(1000)
    def tap(k):
      x=g.evaluate("k=>{const G=__g,t=G.state.map.get(k),p=G.hexToPixel(t.q,t.r,t.height),c=document.getElementById('hexCanvas').getBoundingClientRect(),z=G.camera.zoom;return [c.left+c.width/2+G.camera.x+p.x*z,c.top+c.height/2+G.camera.y+p.y*z]}",k);g.touchscreen.tap(*x);g.wait_for_timeout(1100)
    # 화면 안에 있고 다른 것에 가리지 않아 실제로 누를 수 있는 칸
    HIT="const seen=k=>{const G=__g,t=G.state.map.get(k),p=G.hexToPixel(t.q,t.r,t.height),c=document.getElementById('hexCanvas').getBoundingClientRect(),z=G.camera.zoom,x=c.left+c.width/2+G.camera.x+p.x*z,y=c.top+c.height/2+G.camera.y+p.y*z,h=document.elementFromPoint(x,y);return h&&h.id==='hexCanvas'&&G.pickTarget(x,y)===t};"
    opts=lambda no:g.evaluate("no=>{"+HIT+"return [...__g.state.reachable.keys()].filter(k=>!no.includes(k)&&seen(k))}",no)
    def shot():g.screenshot(path='mv_.png');S.append(cv2.imread('mv_.png'))
    st=lambda:g.evaluate("()=>{"+U+"return u?{at:u.q+','+u.r,moved:u.hasMoved,undo:!!s.undo,n:s.reachable.size,mp:s.playerMp,own:s.tiles.filter(t=>t.owner==='player').length}:null}")
    start('warlord','x');h=st();ks=opts([])
    A=ks[0];tap(A);a=st();T('첫 이동',a['at']==A and a['undo'] and a['n']==h['n']);shot();B=opts([h['at']])[-1]
    tap(B);z=st();T('다른 칸을 누르면 바로 바뀜',z['at']==B and z['undo'] and z['n']==h['n'])
    tap(h['at']);z=st();T('처음 자리로 돌아감',z['at']==h['at'] and not z['moved'])
    # 마정석 점령 보상이 두 번 쌓이지 않는지
    start('thief','m');g.evaluate("()=>{"+U+""+HIT+"const t=s.map.get([...s.reachable.keys()].find(seen));t.isCrystal=true;t.owner=null}");h=st();ks=opts([])
    tap(ks[0]);a=st();ks=opts([h['at']]);tap(ks[-1]);z=st();T('점령 보상 되돌림',a['mp']>h['mp'] and z['mp']==h['mp'] and z['own']==h['own'] and z['at']==ks[-1]);print('   ',h,a,z)
    # 넉백 4가지: 밀림, 추락, 벽, 유닛. 이동 뒤 공격하면 못 바꿈
    for kind in('push','fall','wall','unit'):
      start('paladin','x')
      r=g.evaluate("""kind=>{"""+U+"""const e=s.units.find(x=>x.team==='ai'&&x.isMaster),o=s.units.find(x=>x.team==='player'&&x!==u);s.units.forEach(x=>{if(![u,e,o].includes(x))x.hp=0});e.hp=e.maxHp=60;
        const at=(q,r)=>s.map.get(q+','+r),ok=t=>t&&t.terrain!=='pillar'&&!t.isCrystal;for(const t of s.tiles){if(!ok(t))continue;for(const d of G.HEX_DIRS){const m=at(t.q+d.q,t.r+d.r),n=at(t.q+2*d.q,t.r+2*d.r);if(!ok(m)||(kind==='wall'?n:!ok(n)))continue;
        const f=s.tiles.find(x=>ok(x)&&G.hexDist(x,t)>4);u.q=t.q;u.r=t.r;e.q=m.q;e.r=m.r;t.height=1;m.height=kind==='fall'?2:1;if(n)n.height=kind==='fall'?0:1;if(kind==='unit'){o.q=n.q;o.r=n.r}else{o.q=f.q;o.r=f.r}
        G.selectActive();G.focusOnTile(m.q,m.r);const k=G.forecast(u,e);return [u.defId,k.kb&&k.kb.type,k.kb&&k.kb.dmg,k.dmg,e.hp,kind==='push'||kind==='fall'?n.q+','+n.r:e.q+','+e.r]}}}""",kind)
      g.wait_for_timeout(1300);shot()
      z=g.evaluate("async()=>{"+U+"const e=s.units.find(x=>x.team==='ai'&&x.isMaster);u.hasMoved=true;s.undo={id:u.id,q:u.q,r:u.r};s.reachable=G.moveOptions(u);const n=s.reachable.size;await G.performAttack(u,e,{ignoreCounter:true});G.updateHUD();return [e.q+','+e.r,60-e.hp,n,s.reachable.size,!!s.undo]}")
      T('넉백 '+kind+' 예상=실제, 공격 뒤 이동 잠김',z[0]==r[5] and z[1]==r[3] and z[3]==0 and not z[4] and r[1]==('push' if kind=='fall' else kind));print('   ',r,z)
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('mv.png',cv2.resize(np.hstack(S),(1950,760),interpolation=cv2.INTER_AREA))
