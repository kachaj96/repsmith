"""The start animation plays on a real launch only, and the app tests open the app many times. Importing this module makes every
context start as a reload inside a session (sessionStorage flag), so the app is usable at once. e2e_splash.py does not import it."""
from playwright.sync_api import Browser, BrowserContext

_new_page = BrowserContext.new_page
def _ctx_new_page(self, *a, **k):
    if not getattr(self, "_nosplash", False):
        self.add_init_script("try { sessionStorage.setItem('smith.splash', 'played'); sessionStorage.setItem('repsmith.nointro', '1'); } catch (e) {}")
        self._nosplash = True
    return _new_page(self, *a, **k)
BrowserContext.new_page = _ctx_new_page

_browser_new_page = Browser.new_page
def _browser_new_page(self, **k):
    return self.new_context(**k).new_page()
Browser.new_page = _browser_new_page


# 0.21: the keypad walks kg -> reps -> RPE and "Zapisz serię" sits on the RPE step
def con_log(p):
    for _ in range(4):
        if p.locator("#con button[data-a=con-log]").count(): break
        p.locator("#con button[data-a=con-next]").click(); p.wait_for_timeout(60)
    p.locator("#con button[data-a=con-log]").click()

def con_field(p, k):
    p.evaluate("k => { const c = window.Repsmith.S.con; document.querySelector(`.set[data-set=\"${c.s}\"] button.fv[data-k=${k}]`).click(); }", k); p.wait_for_timeout(80)
