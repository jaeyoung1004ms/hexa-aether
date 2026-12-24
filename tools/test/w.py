from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read().replace("    // 안전한 초기화","    window.__g={state,startBattle,checkVictory};\n    // 안전한 초기화",1)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_context(service_workers='block').new_page();E=[];g.on('pageerror',lambda e:E.append(str(e)));g.route('**/*',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8') if r.request.url.endswith('/hx/') else r.abort());g.goto('http://localhost/hx/')
    K="()=>{const s=__g.state;__g.startBattle({mode:'free',mapId:'plains',size:'S'});s.units.find(u=>u.isMaster&&u.team==='ai').hp=0;__g.checkVictory()}"
    g.evaluate(K);g.wait_for_timeout(700);a=(not g.evaluate("document.getElementById('resultModal').classList.contains('hidden')"));g.wait_for_timeout(1000);print('0.7초',a,'1.7초',(not g.evaluate("document.getElementById('resultModal').classList.contains('hidden')")))
    g.evaluate("document.getElementById('resultModal').classList.add('hidden')");g.evaluate(K);g.evaluate("__g.startBattle({mode:'free',mapId:'plains',size:'S'})");g.wait_for_timeout(1800);print('바로 새 전투를 시작하면 안 뜸',not (not g.evaluate("document.getElementById('resultModal').classList.contains('hidden')")),E);b.close()
