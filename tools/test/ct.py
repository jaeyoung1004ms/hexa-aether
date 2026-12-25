# 감독 모드: 잠금, 작전 카드, 자동 진행, 직접 두기, 작전 바꾸기, 결과. ct.png 생성
import subprocess,time
from playwright.sync_api import sync_playwright
import cv2,numpy as np
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace('KO_WAIT = 2700','KO_WAIT = 300').replace("    // 안전한 초기화","    window.__g={state,startBattle,camera,meta,settings,CAMPAIGN_STAGES,openPage,hurt,checkVictory,styleOf,planNow};\n    // 안전한 초기화",1)
srv=subprocess.Popen(['python3','-m','http.server','8157','-d','/home/claude/t/www'],stdout=-3,stderr=-3);time.sleep(1);S=[];E=[]
def chk(n,v,x=''):print('ok  ' if v else 'FAIL',n,x)
try:
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True,service_workers='block');g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)))
    g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto('http://localhost:8157/hexa-aether/');g.evaluate("localStorage.setItem('hexa_aether_settings','{\"introSeen\":true}')");g.reload();g.wait_for_timeout(1300)
    shot=lambda:(g.screenshot(path='ct_.png'),S.append(cv2.imread('ct_.png')))
    g.evaluate("__g.openPage('menu')");g.wait_for_timeout(300);shot();g.evaluate("__g.meta.cleared=[]")
    g.evaluate("()=>{const g=__g;g.meta.cleared=g.CAMPAIGN_STAGES.map(x=>x.id);g.settings.guardSeen=['block','perch','topple','afloat','assist','pierce','back','split','double','lava','tide','wind'];g.openPage('menu')}");g.tap('#menuCoach');g.wait_for_timeout(300);g.tap('[data-ctab=single]');g.wait_for_timeout(300);shot()
    drag=lambda q,x,y:g.evaluate("([q,x,y])=>{const e=document.querySelector(q),b=e.getBoundingClientRect(),p=(t,X,Y)=>e.dispatchEvent(new PointerEvent(t,{pointerId:1,bubbles:true,cancelable:true,clientX:b.left+b.width*(.5+X*.4),clientY:b.top+b.height*(.5-Y*.4)}));p('pointerdown',0,0);p('pointermove',x/2,y/2);p('pointermove',x,y)}",[q,x,y])
    up=lambda q:g.evaluate("q=>document.querySelector(q).dispatchEvent(new PointerEvent('pointerup',{pointerId:1,bubbles:true}))",q)
    drag('#prePad',.9,.9);up('#prePad');chk('작전판',g.inner_text('#preName')=='🔥 총공격');g.wait_for_timeout(200);shot()
    g.evaluate("document.getElementById('pageScroll').scrollTop=9999");g.wait_for_timeout(200);shot();g.tap('#pageGo');g.wait_for_timeout(300);chk('출전 준비',g.is_visible('#page-pick'));g.tap('#pageGo');g.wait_for_timeout(1200);shot()
    g.wait_for_timeout(11000);L=g.evaluate("[__g.state.log.length,__g.state.log.filter(e=>e.team==='player').length,__g.state.coach.hands]");chk('저절로 진행',L[1]>=2 and L[2]==0,L)
    g.tap('#coachTake')
    g.wait_for_function("__g.state.gameOver||(__g.state.coach.manual&&__g.state.coach.manual===__g.state.activeId)",timeout=60000);g.wait_for_timeout(700);shot()
    chk('직접 두기',g.evaluate("!__g.state.isBusy&&__g.state.coach.hands===1&&__g.state.selectedId===__g.state.activeId") and not g.is_disabled('#endTurnBtn'));n=g.evaluate("__g.state.log.length");g.tap('#endTurnBtn');g.wait_for_timeout(9000);chk('다시 자동',g.evaluate("__g.state.log.length")>n+1 and g.evaluate("__g.state.coach.hands")==1)
    # 작전판을 만지는 동안 멈춤
    drag('#coachPad',-.9,-.9);g.wait_for_timeout(4500);n=g.evaluate("__g.state.log.length");g.wait_for_timeout(3500);chk('끄는 동안 멈춤',g.evaluate("__g.state.log.length")==n and g.evaluate("__g.styleOf('player').threat")>1.3);shot();up('#coachPad')
    g.wait_for_timeout(7000);chk('놓으면 계속',g.evaluate("__g.state.log.length")>n);g.tap('#coachPause');g.wait_for_timeout(4500);n=g.evaluate("__g.state.log.length");g.wait_for_timeout(3000);chk('멈춤 버튼',g.evaluate("__g.state.log.length")==n);g.tap('#coachPause')
    a=g.inner_text('#coachSpirit');g.tap('#coachSpirit');chk('소환 방침',g.inner_text('#coachSpirit')!=a and g.evaluate("__g.styleOf('player').big")>1.5)
    for k in('land','line','weak'):g.tap(f'#coachOrders [data-order={k}]')
    chk('지시 두 개까지',g.evaluate("__g.styleOf('player').orders.join()")=='line,weak');g.wait_for_timeout(300);shot()
    g.evaluate("()=>{const g=__g;g.hurt(g.state.units.find(u=>u.isMaster&&u.team==='ai'),99);g.checkVictory()}");g.wait_for_selector('#resultModal:not(.hidden)',timeout=9000);g.wait_for_timeout(400);shot();chk('결과',"직접 둔 차례 1번" in g.inner_text('#resDesc'))
    g.tap('#resHubBtn');chk('감독 화면으로',g.is_visible('#page-coach'))
    b.close()
finally:srv.kill()
print('pageerror' if E else '오류 없음',E[:2]);cv2.imwrite('ct.png',np.hstack(S))
