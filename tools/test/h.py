import subprocess,time
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 1300','KO_WAIT = 0').replace("    // 안전한 초기화","    window.__g={state,startBattle,FOE_LEVELS,camera,hexToPixel,rotateView,pickTile,pickTarget,hexDist,viewDir,worldDir,DIR_ANGLES,HEX_DIRS,getDirIndex,refreshView,checkVictory,CAMPAIGN_STAGES,meta,settings,rot:()=>viewRot,generateMap,MAP_SHAPES};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8129','-d','www'],stdout=-3,stderr=-3);time.sleep(1)
def mk(b,w,h):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=1.5,has_touch=True,service_workers='block');g=c.new_page();g.E=[]
    g.on('pageerror',lambda e:g.E.append(str(e)));g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8129/hexa-aether/');g.wait_for_timeout(1800);return g
try:
  with sync_playwright() as p:
    b=p.chromium.launch();g=mk(b,390,760);n=[0]
    def shot():n[0]+=1;g.screenshot(path=f'h{n[0]}.png')
    vis=g.is_visible
    shot();g.touchscreen.tap(190,600);g.wait_for_timeout(500);print('intro',vis('#introText'));g.touchscreen.tap(190,400);g.touchscreen.tap(190,400);g.wait_for_timeout(500);shot()
    g.touchscreen.tap(190,400);g.touchscreen.tap(190,400);g.wait_for_timeout(500);print('menu',vis('#page-menu'),'resume hidden',not vis('#closeHubBtn'));shot()
    g.tap('[data-page-to=chars]');g.tap('#masterThumbs button:nth-child(3)');g.wait_for_timeout(400);shot();g.tap('#pageBack');print('hero',g.inner_text('#menuHeroName'))
    g.tap('[data-page-to=campaign]');g.wait_for_timeout(400);print('stages',g.locator('[data-stage]').count());shot()
    g.tap('[data-stage=stage_12]');g.wait_for_timeout(300);shot();g.tap('#pageBack');print('back to campaign',vis('#page-campaign'))
    g.tap('[data-stage=stage_2]');g.tap('#masterThumbs button:nth-child(2)');print(g.inner_text('#pageGo'));g.tap('#pageGo');g.wait_for_timeout(500);print('battle',g.evaluate("[__g.state.playerMasterId,__g.state.stageId]"))
    while vis('#dlgSkipBtn'):g.tap('#dlgSkipBtn')
    g.wait_for_selector('#dlgSkipBtn',state='visible',timeout=9000);g.wait_for_timeout(200);g.tap('#dlgSkipBtn') # 적의 시범 뒤 두 번째 대화
    g.wait_for_timeout(2500);shot()
    # 회전
    R=g.evaluate("""async()=>{const g=__g,s=g.state,W=ms=>new Promise(r=>setTimeout(r,ms)),o={bad:0,frames:[]};s.battleId++;s.isBusy=true;await W(600);s.units.forEach(u=>{u.animActive=false;u.lx=u.ly=0});const c=document.getElementById('hexCanvas').getBoundingClientRect();g.camera.zoom=.3;
     for(let k=0;k<6;k++){let miss=0,n=0;for(const t of s.tiles){const p=g.hexToPixel(t.q,t.r,t.height);const x=c.left+c.width/2+g.camera.x+p.x*g.camera.zoom,y=c.top+c.height/2+g.camera.y+p.y*g.camera.zoom;const h=g.pickTile(x,y);n++;if(h!==t){const hp=h&&g.hexToPixel(h.q,h.r,h.height);if(!h||h.height<=t.height)miss++}}
      const u=s.units[0];for(let d=0;d<6;d++){const a=g.hexToPixel(0,0),b=g.hexToPixel(g.HEX_DIRS[d].q,g.HEX_DIRS[d].r);const ang=Math.atan2((b.y-a.y)/.5,b.x-a.x);let e=Math.abs(ang-g.DIR_ANGLES[g.viewDir(d)]);if(e>Math.PI)e=2*Math.PI-e;if(e>.02||g.worldDir(g.viewDir(d))!==d)o.bad++}
      o.frames.push([g.rot(),n,miss]);const before=[g.camera.targetX,g.camera.targetY];g.rotateView(1);await W(60)}
     g.camera.zoom=1;return o}""")
    print('rotation',R)
    b2=g.evaluate("async()=>{const g=__g;g.startBattle({...{mode:'free',mapId:'twin_bridges',size:'M',shapeId:'hourglass',seed:4,playerMasterId:'thief',aiMasterId:'mage',foe:g.FOE_LEVELS.easy}});await new Promise(r=>setTimeout(r,900));}")
    g.evaluate("document.getElementById('rotateBtn').click()");g.wait_for_timeout(500);shot();g.evaluate("document.getElementById('rotateBtn').click()");g.wait_for_timeout(500);shot()
    # 전투 중 메뉴에서 캐릭터를 바꿔도 진행 중인 전투는 유지
    g.tap('#openHubBtn');print('resume',vis('#closeHubBtn'));g.tap('[data-page-to=chars]');g.tap('#masterThumbs button:nth-child(2)');print('keep battle master',g.evaluate("__g.state.playerMasterId"));g.tap('#pageBack');shot();g.tap('#closeHubBtn');print('returned',not vis('#hubModal'))
    g.tap('#openHubBtn');g.tap('[data-page-to=settings]');g.wait_for_timeout(300);shot();g.tap('#autoEndBtn');print('autoEnd',g.evaluate("__g.settings.autoEnd"),g.evaluate("localStorage.getItem('hexa_aether_settings')"));g.tap('#pageBack')
    g.tap('[data-page-to=free]');g.wait_for_timeout(300);shot();g.tap('#pageGo');g.tap('#pageBack');print('back free',vis('#page-free'));g.tap('#pageBack');g.tap('[data-page-to=shop]');g.wait_for_timeout(200);shot()
    # 승리 후 다음 스테이지
    g.evaluate("()=>{const g=__g;g.startBattle({mode:'campaign',stageId:'stage_5',mapId:'eclipse_ruins',size:'L',shapeId:'zigzag',foe:g.FOE_LEVELS.easy,playerMasterId:'thief',aiMasterId:'eclipse'})}")
    g.tap('#dlgSkipBtn');g.evaluate("()=>{const s=__g.state;s.units.find(u=>u.isMaster&&u.team==='ai').hp=0;__g.checkVictory()}");g.wait_for_timeout(200);g.tap('#dlgSkipBtn');g.wait_for_timeout(300);g.tap('#joinOk');g.wait_for_timeout(300);g.tap('#boonCards button');g.wait_for_timeout(200);shot();print(g.inner_text('#resNextBtn'));g.tap('#resNextBtn');print('pick',vis('#page-pick'),g.inner_text('#pickSummary')[:20],g.E)
    f=mk(b,1280,760);f.screenshot(path='hd1.png');f.evaluate("document.getElementById('page-title').click();document.getElementById('introSkip').click()");f.wait_for_timeout(300);f.screenshot(path='hd2.png')
    k=mk(b,375,600);k.evaluate("document.getElementById('page-title').click();document.getElementById('introSkip').click()");k.wait_for_timeout(300);k.screenshot(path='hd3.png');b.close()
finally:srv.kill()
import cv2,numpy as np
I=[cv2.resize(cv2.imread(f'h{i}.png'),(390,760),interpolation=cv2.INTER_AREA) for i in range(1,n[0]+1)]
print(len(I));cv2.imwrite('hA.png',np.hstack(I[:6]));cv2.imwrite('hB.png',np.hstack(I[6:12]))
