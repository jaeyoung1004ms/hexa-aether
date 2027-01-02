# 로고 인트로: 처음에 한 번 나오고, 길이·건너뛰기·다시 보기·WebGL 없을 때까지 확인
import os,subprocess,time
os.environ['LOGO']='1'
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8189','-d','www'],stdout=-3,stderr=-3);time.sleep(1);bad=0
def ck(n,v,x=''):
    global bad
    print('ok  ' if v else 'FAIL',n,x);bad+=not v
ON="document.getElementById('jylab-intro').style.display==='grid'&&!document.getElementById('jylab-intro').classList.contains('is-hiding')"
LOG="""(()=>{window.__t={};new MutationObserver(()=>{const e=document.getElementById('jylab-intro');if(e&&e.classList.contains('is-hiding')&&!__t.end)__t.end=performance.now()}).observe(document,{subtree:true,attributes:true,childList:true});
const f=WebGLRenderingContext.prototype.drawArrays;WebGLRenderingContext.prototype.drawArrays=function(...a){__t.start=__t.start||performance.now();__t.n=(__t.n||0)+1;return f.apply(this,a)}})()"""
LIT="()=>{const c=document.getElementById('jylab-canvas'),k=document.createElement('canvas');k.width=c.width;k.height=c.height;const x=k.getContext('2d');x.drawImage(c,0,0);const d=x.getImageData(0,0,k.width,k.height).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i]+d[i+1]+d[i+2]>300)n++;return n}"
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for path in('/hexa-aether/','/hexa-aether/play/'):
        U='http://localhost:8189'+path;er=[]
        def dev(w=390,h=844,js=LOG):
            c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,service_workers='block',has_touch=True);g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.add_init_script(js);g.goto(U,wait_until='commit');return g
        g=dev();g.wait_for_selector('#jylab-intro');ck(path+' 맨 앞에 로고',g.evaluate(ON));g.wait_for_function("window.__t.start");
        for i,w in enumerate((350,500,600)):
            g.wait_for_timeout(w);
            if path=='/hexa-aether/':g.screenshot(path=f'lg{i}.png')
        if path=='/hexa-aether/':
            from PIL import Image
            h=Image.open('lg1.png').convert('RGB');W,H=h.size;box=[h.getpixel((x,y)) for x in range(0,W,7) for y in range(0,H,7) if not(W*.3<x<W*.7 and H*.4<y<H*.6)]
            ck('로고 밖은 모두 순수 검정, 안내 글자 없음',set(box)=={(0,0,0)} and not g.locator('.jylab-hint').count(),list(set(box))[:3])
        g.wait_for_function("window.__t.end",timeout=9000);t=g.evaluate("__t");d=t['end']-t['start'];ck('길이 1.95+0.28초',2150<d<2700,f"{d:.0f}ms, {t['n']}장");g.wait_for_timeout(500)
        ck('끝나면 타이틀',g.is_visible('#page-title') and not g.is_visible('#jylab-intro') and g.evaluate("!document.documentElement.classList.contains('jylab-on')"))
        g.reload();g.wait_for_timeout(500);ck('새로 고쳐도 다시 안 나옴',not g.is_visible('#jylab-intro'))
        g.tap('#page-title');g.wait_for_timeout(400);g.tap('#introSkip');g.wait_for_timeout(300)
        ck('스크롤 없음',g.evaluate("document.documentElement.scrollHeight<=innerHeight&&document.documentElement.scrollWidth<=innerWidth"))
        g.evaluate("document.querySelector('[data-page=settings],[data-go=settings]')?.click()");g.wait_for_timeout(400)
        if not g.is_visible('#logoBtn'):g.evaluate("for(let e=document.getElementById('logoBtn');e;e=e.parentElement)e.classList.remove('hidden')")
        if path=='/hexa-aether/':g.locator('#logoBtn').scroll_into_view_if_needed();g.screenshot(path='lg3.png')
        g.click('#logoBtn');g.wait_for_timeout(400);ck('설정에서 다시 보기',g.evaluate(ON))
        g.keyboard.press('Space');g.wait_for_timeout(600);ck('스페이스로 건너뛰고 다시 켜지지 않음',not g.is_visible('#jylab-intro'))
        g.click('#logoBtn');g.wait_for_timeout(200);g.evaluate("document.getElementById('jylab-intro').click()");g.evaluate("replayStudioIntro({sound:true})");g.wait_for_timeout(700);ck('건너뛴 직후 다시 봐도 안 사라짐',g.evaluate(ON))
        g=dev();g.wait_for_function("window.__t.start");g.wait_for_timeout(200);g.touchscreen.tap(200,400);g.wait_for_timeout(450);ck('한 번 누르면 건너뜀, 타이틀은 그대로',not g.is_visible('#jylab-intro') and g.is_visible('#page-title'))
        g=dev(js="HTMLCanvasElement.prototype.getContext=(f=>function(t,...a){return /webgl/.test(t)?null:f.call(this,t,...a)})(HTMLCanvasElement.prototype.getContext)");g.wait_for_timeout(1900);ck('WebGL 없으면 그림만 서서히',g.evaluate(ON) and g.evaluate(LIT)>3000);g.wait_for_timeout(2500);ck('그래도 타이틀로',not g.is_visible('#jylab-intro'))
        g=dev(js="WebGLRenderingContext.prototype.getShaderParameter=()=>false");g.wait_for_timeout(1900);ck('셰이더 오류여도 로고가 보임',g.evaluate(LIT)>3000)
        g=dev(844,390);g.wait_for_timeout(1500);q=g.locator('#jylab-canvas').bounding_box();ck('가로 화면에도 들어감',q['y']>=-1 and q['y']+q['height']<=391,q)
        ck('오류 없음',not er,er[:3])
    b.close()
finally:srv.kill()
raise SystemExit(bad>0)
