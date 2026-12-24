"""0.24.1, after an independent review: double tap, effort strip, copies never overwrite a better one, alarm follows the sound switch,
typed text survives back, Today after a workout, first workout, back for linking and the error panel."""
import os as _os, subprocess, sys, time
from playwright.sync_api import sync_playwright
import _nosplash  # noqa: F401
_APP = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", ".."))
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8841", "-d", _APP], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
URL = "http://localhost:8841/index.html"
P = F = 0; errs = []
def ok(c, m, extra=""):
    global P, F
    if c: P += 1; print("PASS", m)
    else: F += 1; print("FAIL", m, extra)
SEED = """() => { const R = window.Repsmith, S = R.S, D = 864e5;
  const I = (id, exId) => ({ id, exId, method: 'H1', scheme: 'straight', sets: 3, reps: '6-9', rpe: 8, rpeMax: 9, rest: 120, warmups: 0 });
  S.templates = [{ id: 'tp1', name: 'Plan A', perWeek: 2, createdAt: 1, updatedAt: 1, skips: [], adjust: {}, days: [
    { id: 'd1', name: 'Upper', items: [I('a', 'bench-press'), I('b', 'barbell-row')] }, { id: 'd2', name: 'Lower', items: [I('c', 'romanian-deadlift')] }] },
    { id: 'tp2', name: 'Plan B', perWeek: 1, createdAt: 1, updatedAt: 1, skips: [], adjust: {}, days: [{ id: 'e1', name: 'Full', items: [I('z', 'dip')] }] }];
  Object.assign(S.settings, { activeTemplateId: 'tp1', onboarded: true, seenIntro: true, bkSnooze: Date.now() + 9 * D });
  S.sessions = []; const wk = R.weekStart(Date.now());
  for (let i = 0; i < 60; i++) { const at = i ? wk - i * 3.5 * D + 18 * 36e5 : Date.now() - 36e5, day = S.templates[0].days[i % 2 ? 0 : 1];
    S.sessions.push({ id: 's' + i, name: day.name, templateId: 'tp1', dayId: day.id, startedAt: at, endedAt: at + 50 * 6e4, items: day.items.map((it, j) => ({ id: 'x' + i + j, exId: it.exId,
      sets: [0, 1, 2].map(q => ({ id: 'q' + i + j + q, kind: 'work', weight: String(100 - i * .5), reps: '6', rpe: '8', done: true })) })) }); }
  S.view = 'today'; R.render(); return R.persist('templates', 'settings', 'sessions'); }"""
FAKE = """window.__calls = []; window.Capacitor = { isNativePlatform: () => true, nativePromise: (p, m, a) => { window.__calls.push([p, m, a]);
  if (window.__fail && window.__fail(p, m, a)) return Promise.reject(new Error('EACCES'));
  if (m === 'stat') return window.__exists ? Promise.resolve({ size: 1 }) : Promise.reject(new Error('missing'));
  if (m === 'checkPermissions' || m === 'requestPermissions') return Promise.resolve({ display: 'granted', publicStorage: 'granted' });
  if (m === 'checkExactNotificationSetting') return Promise.resolve({ exact_alarm: 'granted' }); return Promise.resolve({}); } };"""
HIDE = "v => { Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => v }); document.dispatchEvent(new Event('visibilitychange')); }"
st = lambda p: p.evaluate("() => ({ v: Repsmith.S.view, sheet: !!Repsmith.S.sheet, con: !!Repsmith.S.con, pop: !!Repsmith.S.pop, d: (history.state && history.state.rs) || 0 })")
def click(p, q): p.locator(q).first.click(); p.wait_for_timeout(180)
def back(p): p.evaluate("() => history.back()"); p.wait_for_timeout(200)
def fresh(b, fake=False, w=390):
    ctx = b.new_context(viewport={"width": w, "height": 844}, locale="pl-PL", has_touch=True)
    if fake: ctx.add_init_script(FAKE)
    p = ctx.new_page(); p.set_default_timeout(6000); p.on("pageerror", lambda e: errs.append(str(e)))
    p.goto(URL); p.wait_for_function("() => window.Repsmith && document.querySelector('.nav')"); p.wait_for_timeout(200)
    p.evaluate("() => { const x = document.querySelector('[data-a=intro-ok]'); if (x) x.click(); }"); p.evaluate(SEED); p.wait_for_timeout(200); return ctx, p
try:
  with sync_playwright() as pw:
    b = pw.chromium.launch(); J = lambda p, x: p.evaluate("() => " + x); N = "Repsmith.S.active.items[0].sets.filter(x => x.done).length"
    log = lambda p: click(p, ".cta-dock .btn.primary")
    ctx, p = fresh(b)
    # --- 1. logging
    click(p, "button[data-a=start-day]"); J(p, "{ const x = document.querySelector('.cta-dock .btn.primary'); x.click(); document.querySelector('.cta-dock .btn.primary').click(); }"); p.wait_for_timeout(200)
    ok(J(p, N) == 1, "a double tap logs one set", J(p, N)); ok(p.locator(".ask-b button").count() == 4 and "Seria 1" in p.locator(".ask").inner_text(), "effort is asked right after the set")
    r = p.locator(".ask").bounding_box(); d = p.locator(".cta-dock .btn.primary").bounding_box(); m = p.locator("#timer .timer-inner").bounding_box(); ok(m["y"] + m["height"] <= r["y"] + 1 and r["y"] + r["height"] <= d["y"], "timer, question and main button do not overlap", (m, r, d))
    click(p, "[data-a=ask-rpe][data-v='9']"); ok(J(p, "Repsmith.S.active.items[0].sets[0].rpe") == "9" and p.locator(".ask").count() == 0, "one tap writes the RPE")
    p.wait_for_timeout(600); log(p); ok(J(p, N) == 2, "the next set logs normally"); click(p, ".ask .icon-btn"); ok(p.locator(".ask").count() == 0 and J(p, "Repsmith.S.active.items[0].sets[1].rpe") == "", "the question can be closed")
    # --- 2. typed text
    click(p, "[data-a=finish]"); p.fill("#sum-note", "bark ciągnie"); back(p); ok(not st(p)["sheet"], "back closes Finish"); click(p, "[data-a=finish]"); ok(p.input_value("#sum-note") == "bark ciągnie", "the note is still there"); click(p, "[data-a=summary-save]")
    click(p, "button[data-a=nav][data-v=today]"); tx = p.locator("main").inner_text(); ok("Na dziś zrobione" in tx and "Następny:" in tx and p.locator(".cta-dock").count() == 0 and p.locator("[data-a=start-day]").count() == 1, "Today says it is done and names the next day", tx[:120])
    click(p, "button[data-a=nav][data-v=plans]"); click(p, "[data-a=open-plan]"); click(p, "[data-a=edit-item]"); f = p.locator("#sheet input").first; old = f.input_value(); f.fill("7"); back(p); ok("Odrzucono zmiany" in p.locator("#toast").inner_text(), "an abandoned edit offers to come back", old)
    click(p, "[data-a=toast-undo]"); ok(st(p)["sheet"] and p.locator("#sheet input").first.input_value() == "7", "and does, with the typed value"); click(p, "button[data-a=sheet-close]")
    # --- 3. back: linking, error panel
    J(p, "{ const S = Repsmith.S, d = S.templates[0].days[0]; S.link = { where: 'plan', dayId: d.id, ids: [d.items[0].id] }; Repsmith.render(); }"); p.wait_for_timeout(150); back(p); ok(J(p, "!Repsmith.S.link") and st(p)["v"] == "plan", "back leaves linking, not the plan", st(p))
    J(p, "RepsmithCrash(new Error('test'))"); p.wait_for_timeout(150); back(p); ok(J(p, "document.getElementById('crash').hidden") and st(p)["v"] == "today", "back on the error panel goes home", st(p)); ctx.close()
    # --- 4. first workout, warm-ups; narrow phone
    ctx, p = fresh(b, w=320); wide = p.evaluate("() => 0"); click(p, "button[data-a=start-day]"); o = p.evaluate("() => { const c = document.createRange(); return [...document.querySelectorAll('.set')].map(r => { const q = r.querySelector('.pv'); if (!q) return 0; c.selectNodeContents(q); return c.getBoundingClientRect().right - r.querySelector('.fv').getBoundingClientRect().left; }); }")
    ok(o and max(o) <= 0, "320 px: last time's result stays in its column", o)
    J(p, "{ const S = Repsmith.S; S.active = null; S.sessions = []; S.templates[0].days[0].items[0].warmups = 2; S.view = 'today'; Repsmith.render(); }"); p.wait_for_timeout(150); click(p, "button[data-a=start-day]")
    ok("w zapasie" in p.locator(".goal").first.inner_text() and "20 × 8" in p.locator(".cta-dock .btn.primary").inner_text(), "first time: how to pick the weight, the empty bar for the warm-up", p.locator(".cta-dock").inner_text())
    click(p, "[data-a=skip-warm]"); ok(J(p, "Repsmith.S.active.items[0].sets.length") == 3, "warm-up skipped in one tap"); click(p, "[data-a=toast-undo]"); ok(J(p, "Repsmith.S.active.items[0].sets.length") == 5, "and brought back"); ctx.close()
    # --- 5. Android copies and alarm
    ctx, p = fresh(b, fake=True); calls = lambda m: p.evaluate("m => window.__calls.filter(c => c[1] === m)", m); paths = lambda: [c[2]["path"] for c in calls("writeFile")]
    J(p, "{ Repsmith.S.media = { 'bench-press': { imgs: [{ id: 'a', d: 'x'.repeat(5000) }], links: [] } }; }")
    def workout():
        J(p, "{ Repsmith.S._pickedDay = null; Repsmith.S.view = 'today'; Repsmith.render(); }"); click(p, "button[data-a=start-day]"); p.wait_for_timeout(100); p.evaluate("() => { const x = Repsmith.S.active.items[0].sets[0]; x.weight = '80'; x.reps = '6'; Repsmith.S._logAt = 0; Repsmith.render(); }"); log(p); click(p, "[data-a=finish]"); click(p, "[data-a=summary-save]"); p.wait_for_timeout(150)
    workout(); workout(); w = paths(); ok(len(w) == 2 and w[0] == w[1], "two workouts, one file", w); ok("xxxxx" not in calls("writeFile")[0][2]["data"], "photos stay out of the automatic copy")
    J(p, "{ Repsmith.S.sessions = []; }"); workout(); w = paths(); ok(w[2] != w[0], "an emptied log does not overwrite the full copy", w)
    J(p, "{ delete Repsmith.S.settings.bkFile; window.__exists = true; }"); workout(); workout(); w = paths(); ok(w[3] not in w[:3] and w[4] == w[3], "an unknown file is left alone, the new one is remembered", w)
    J(p, "{ Repsmith.S.settings.autoBkOff = true; }"); workout(); ok(len(paths()) == 5, "the switch turns copies off")
    J(p, "{ Repsmith.S.view = 'today'; Repsmith.render(); Repsmith.S._logAt = 0; }"); click(p, "button[data-a=start-day]"); log(p); J(p, "{ Repsmith.S.settings.sound = false; }"); p.evaluate(HIDE, "hidden"); p.wait_for_timeout(120); ok(not calls("schedule"), "sound off: no alarm")
    p.evaluate(HIDE, "visible"); p.wait_for_timeout(80); ok(len(calls("removeDeliveredNotifications")) > 0, "coming back clears the old notification"); J(p, "{ Repsmith.S.settings.sound = true; }"); p.evaluate(HIDE, "hidden"); p.wait_for_timeout(120); ok(len(calls("schedule")) == 1, "sound on: alarm set")
    p.evaluate("() => { window.__v = 0; navigator.vibrate = () => { window.__v++; return true; }; Repsmith.S.timer.endAt = Date.now() - 10; }"); p.wait_for_timeout(500); ok(p.evaluate("() => Repsmith.S.timer === null || Repsmith.S.timer.fired") and J(p, "window.__v") == 0, "the app stays silent when the alarm rings"); ctx.close()
    # permission: explained first, picked up when granted later
    ctx, p = fresh(b, fake=True); p.evaluate("() => { const o = window.Capacitor.nativePromise; window.__perm = 'prompt'; window.Capacitor.nativePromise = (q, m, a) => { if (q === 'LocalNotifications' && /Permissions$/.test(m)) { window.__calls.push([q, m, a]); if (m === 'requestPermissions') window.__perm = 'denied'; return Promise.resolve({ display: window.__perm }); } return o(q, m, a); }; }")
    p.evaluate(HIDE, "visible"); click(p, "button[data-a=start-day]"); log(p); p.wait_for_timeout(150); calls = lambda m: p.evaluate("m => window.__calls.filter(c => c[1] === m)", m)
    # the faked permission was "granted" at start, so the first check after the switch is the one that counts
    ok("zablokowanym" in p.locator("#sheet").inner_text() and not calls("requestPermissions"), "the alarm is explained before Android asks"); click(p, "[data-a=confirm-yes]"); p.wait_for_timeout(120); ok(len(calls("requestPermissions")) == 1, "then Android asks")
    p.evaluate("() => { window.__perm = 'granted'; }"); p.evaluate(HIDE, "visible"); p.wait_for_timeout(120); p.evaluate(HIDE, "hidden"); p.wait_for_timeout(120); ok(len(calls("schedule")) == 1, "a permission given later in Android works at once"); ctx.close()
    ok(not errs, "no page errors", errs[:3]); b.close()
finally: srv.kill()
print(f"0.24.1 tests: {P} pass, {F} fail"); sys.exit(1 if F else 0)
