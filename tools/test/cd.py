# 기록 옮기기: 한 기기의 코드를 다른 기기에 넣으면 같은 기록, 잘못된 코드는 거절, 두 번 눌러야 바뀜
import subprocess,time,json,base64
from playwright.sync_api import sync_playwright
src=open('/home/claude/hexa-aether/index.html',encoding='utf-8').read();A="    // 안전한 초기화"
src=src.replace(A,"    window.__g={meta:()=>meta,saveMeta,settings,saveSettings,openPage,makeCode,readCode,codeSum,BOONS,RELICS,CAMPAIGN_STAGES,MASTER_KIT};\n"+A,1)
srv=subprocess.Popen(['python3','-m','http.server','8188','-d','www'],stdout=-3,stderr=-3);time.sleep(1);bad=0;U='http://localhost:8188/hexa-aether/'
def ck(n,v,x=''):
    global bad
    print('ok  ' if v else 'FAIL',n,x);bad+=not v
try:
  with sync_playwright() as p:
    b=p.chromium.launch();er=[]
    def dev():
        c=b.new_context(viewport={'width':375,'height':667},device_scale_factor=2,service_workers='block',has_touch=True,permissions=['clipboard-read','clipboard-write']);g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)))
        g.route('**/hexa-aether/',lambda r:r.fulfill(body=src,content_type='text/html; charset=utf-8'));g.goto(U);g.wait_for_timeout(600);g.evaluate("()=>{__g.settings.introSeen=true;__g.saveSettings()}");return g
    a=dev();a.evaluate("()=>{const g=__g,m=g.meta();m.shards=345;m.cleared=['stage_1','stage_2','stage_3'];m.goals={stage_1:[0,1],stage_3:[1]};m.boons={[g.BOONS[0].id]:1,[g.BOONS[2].id]:1};m.master.hp=2;m.elements.water=3;m.relics=[g.RELICS[0].id];m.equippedRelic=g.RELICS[0].id;m.bestRun=4;g.settings.decks={summoner:g.MASTER_KIT.warlord.deck.slice()};g.settings.master='paladin';g.settings.guardSeen=['stance'];g.saveMeta();g.saveSettings();g.openPage('settings')}")
    a.tap('#codeBtn');a.wait_for_timeout(300);a.tap('#codeCopy');a.wait_for_timeout(200);code=a.evaluate("navigator.clipboard.readText()");a.screenshot(path='cd0.png')
    ck('복사',code.startswith('TS1.') and '복사했어요' in a.inner_text('#codeCopy'),f'{len(code)}자');M=a.evaluate("()=>{const {run,...m}=__g.meta();return JSON.stringify(m)}")
    c=dev();c.evaluate("localStorage.setItem('hexa_aether_battle','x')");c.evaluate("__g.openPage('settings')");c.tap('#codeBtn');c.fill('#codeIn',code[:-9]);ck('잘린 코드는 거절',c.is_disabled('#codeLoad') and '맞지 않아요' in c.inner_text('#codeMsg'))
    c.fill('#codeIn','[카톡] 기록:\n'+code[:200]+'\n'+code[200:]);ck('줄바꿈·앞글이 섞여도 읽음',not c.is_disabled('#codeLoad'),c.inner_text('#codeMsg'));c.tap('#codeLoad');ck('한 번으로는 안 바뀜',c.evaluate("__g.meta().shards")==0,c.inner_text('#codeMsg'));c.screenshot(path='cd1.png')
    c.tap('#codeLoad');c.wait_for_timeout(2200);N=c.evaluate("()=>{const {run,...m}=__g.meta();return JSON.stringify(m)}")
    ck('기록이 똑같음',json.loads(M)==json.loads(N),N[:160]);ck('덱·캐릭터도 옮겨짐, 옛 전투는 지움',c.evaluate("[__g.settings.master,__g.settings.decks.summoner.length,localStorage.getItem('hexa_aether_battle')]")==['paladin',5,None])
    r=c.evaluate("""()=>{const g=__g,enc=o=>{const b=btoa(unescape(encodeURIComponent(JSON.stringify(o)))).replace(/\\+/g,'-').replace(/\\//g,'_').replace(/=+$/,'');return `TS1.${b}.${g.codeSum(b)}`};
      const x=g.readCode(enc({m:{shards:-5,cleared:['<img>','stage_1'],goals:{stage_1:[7,'x',1]},boons:{zzz:9,[g.BOONS[0].id]:999},relics:['no'],equippedRelic:'no',master:{hp:1e9},elements:null},s:{decks:{summoner:['bad']},master:'x',guardSeen:[1,{}]}}));return [x.meta.shards,x.meta.cleared,x.meta.goals,x.meta.boons,x.meta.relics,x.meta.equippedRelic,x.meta.master.hp,x.settings,g.BOONS[0].max,g.readCode(enc(null)),g.readCode('')]}""")
    ck('이상한 값은 걸러냄',r[0]==0 and r[1]==['stage_1'] and r[2]=={'stage_1':[1]} and list(r[3].values())==[r[8]] and r[4]==[] and r[5] is None and r[6]==20 and r[7]=={'decks':{},'master':None,'guardSeen':[]} and r[9] is None and r[10] is None,r)
    ck('오류 없음',not er,er[:3]);b.close()
finally:srv.kill()
raise SystemExit(bad>0)
