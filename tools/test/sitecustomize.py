# 다른 시험에서는 로고 인트로를 건너뜀 (PYTHONPATH=. 로 실행). 로고 자체는 lg.py가 LOGO=1로 시험
import os
try:
    from playwright.sync_api import Browser,BrowserType
    J="try{sessionStorage.setItem('jylab_intro','1')}catch(e){}"
    def wrap(C,n):
        f=getattr(C,n)
        def g(self,*a,**k):
            r=f(self,*a,**k)
            if not os.environ.get('LOGO'):r.add_init_script(J)
            return r
        setattr(C,n,g)
    wrap(Browser,'new_context');wrap(Browser,'new_page');wrap(BrowserType,'launch_persistent_context')
except ImportError: pass
