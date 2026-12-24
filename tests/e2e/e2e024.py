"""0.24: the phone's back button, the running rest survives a reload, rest alarm and automatic copy in the Android app (bridge faked),
Today with the week and today's loads, the plan in use, the log by month, all lifts, forgiving search."""
import os as _os, subprocess, sys, time
from playwright.sync_api import sync_playwright
import _nosplash  # noqa: F401
_APP = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", ".."))
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8824", "-d", _APP], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
URL = "http://localhost:8824/index.html"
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
    b = pw.chromium.launch()
    # --- 1. back
    ctx, p = fresh(b)
    ok(st(p)["d"] == 0, "back: Today is the bottom of the history", st(p))
    click(p, "button[data-a=nav][data-v=plans]"); click(p, "[data-a=open-plan]"); click(p, "[data-a=plan-item-menu]")
    s = st(p); ok(s["pop"] and s["d"] == 3, "back: tab, plan and menu are three layers", s)
    back(p); s = st(p); ok(not s["pop"] and s["v"] == "plan", "back closes the menu, the plan stays", s)
    back(p); ok(st(p)["v"] == "plans", "back from the plan goes to Plans", st(p))
    back(p); s = st(p); ok(s["v"] == "today" and s["d"] == 0, "back from a tab goes to Today", s)
    click(p, "button[data-a=settings]"); back(p); s = st(p); ok(not s["sheet"] and s["v"] == "today", "back closes a sheet", s)
    click(p, "button[data-a=settings]"); click(p, "button[data-a=sheet-close]"); p.wait_for_timeout(200); ok(st(p)["d"] == 0, "closing with X leaves nothing in the history", st(p))
    for v in ("plans", "library", "today", "plans", "today"): p.locator(f"button[data-a=nav][data-v={v}]").first.click()
    p.wait_for_timeout(400); ok(st(p)["d"] == 0, "fast tab taps keep the history in step", st(p))
    click(p, "button[data-a=nav][data-v=plans]"); click(p, "[data-a=wiz-start]"); click(p, "[data-a=wiz-pick]"); click(p, "[data-a=wiz-pick]"); i = p.evaluate("() => Repsmith.S.wiz.i")
    back(p); ok(i == 2 and p.evaluate("() => Repsmith.S.wiz.i") == 1, "back in the plan picker returns to the previous question", i)
    back(p); back(p); back(p); ok(st(p)["v"] == "today" and st(p)["d"] == 0, "and then leaves it", st(p))
    # --- 2. workout: keypad, rest survives a reload
    click(p, "button[data-a=start-day]"); click(p, ".sets .set .fv"); ok(st(p)["con"], "keypad open"); back(p); s = st(p); ok(not s["con"] and s["v"] == "workout", "back closes the keypad, not the workout", s)
    click(p, ".cta-dock .btn"); p.wait_for_timeout(300); left = p.evaluate("() => Repsmith.S.timer.endAt")
    p.reload(); p.wait_for_function("() => window.Repsmith && document.querySelector('.wk-bar')"); p.wait_for_timeout(300)
    ok(p.evaluate("() => Repsmith.S.timer && Repsmith.S.timer.endAt") == left and p.locator("#timer").count() == 1, "the running rest continues after a reload")
    back(p); ok(st(p)["v"] == "today" and p.evaluate("() => !!Repsmith.S.active"), "back from the workout minimizes it", st(p))
    click(p, "button[data-a=nav][data-v=workout]"); click(p, "[data-a=timer-skip]"); ok(p.evaluate("() => !Repsmith.S.active.rest"), "a skipped rest is forgotten"); ctx.close()
    # --- 3. screens
    ctx, p = fresh(b, w=320)
    ok(p.locator(".wd").count() == 7 and p.locator(".wd.done").count() == 1 and p.locator(".wd.now").count() == 1, "Today: the week, today's workout ticked")
    ok(p.locator(".bm-wrap.day .bm-m.on").count() > 0, "Today: muscles of the day"); tg = p.locator(".td-row .tgt").all_inner_texts()
    ok(len(tg) == 2 and all("kg" in x for x in tg), "Today: today's load per exercise", tg)
    click(p, "button[data-a=start-day]"); g = p.locator(".goal").first.inner_text(); ok(tg[0] in g or tg[0].split(" ×")[0] in g, "the load on Today is the load in the workout", (tg[0], g))
    p.evaluate("() => { Repsmith.S.active = null; Repsmith.stopTimer(); Repsmith.S.view = 'today'; Repsmith.render(); }")
    click(p, "button[data-a=nav][data-v=plans]"); ok(p.locator(".pn-day").count() == 2 and p.locator(".pn-day.next .name").inner_text() == "Upper" and "Plan B" in p.locator("main").inner_text(), "Plans: days of the plan in use, next one marked, other plans below")
    over = lambda: p.evaluate("() => document.documentElement.scrollWidth - innerWidth"); o1 = over()
    click(p, "button[data-a=nav][data-tab=journal]"); n = p.locator(".hist").count(); ok(n == 40 and p.locator(".mon").count() >= 4 and p.locator(".rh-b > span").count() == 12, "Log: months, 12 weeks, first 40 workouts", n)
    click(p, "[data-a=hist-more]"); ok(p.locator(".hist").count() == 60 and p.locator("[data-a=hist-more]").count() == 0, "Log: older workouts on demand"); o2 = over()
    click(p, "button[data-a=jr-tab][data-v=strength]"); ok(p.locator(".lifts .row").count() == 3 and p.locator(".spark polyline").count() == 3, "Strength: every lift with its line"); o3 = over()
    a = p.locator(".chart .cd").count(); click(p, "[data-a=prog-range][data-v='all']"); ok(p.locator(".chart .cd").count() > a, "Strength: chart range")
    click(p, ".lifts .row >> nth=1"); ok(p.locator(".lifts .row.on").count() == 1 and p.locator(".headline .eyebrow").inner_text().split(" · ")[0] in p.locator(".lifts .row.on").inner_text(), "Strength: a tap opens the lift")
    ok(max(o1, o2, o3) <= 0, "no sideways overflow at 320 px", (o1, o2, o3))
    click(p, "button[data-a=nav][data-v=library]"); p.fill("#libq", "plaskiej lawce sztangi"); p.wait_for_timeout(150); r = p.locator("#liblist .name").all_inner_texts()
    ok(len(r) > 0 and all("płaskiej" in x.lower() for x in r), "search: no accents, any word order", r[:3]); p.fill("#libq", "qqqq"); p.wait_for_timeout(100); ok("Nic nie znaleziono" in p.locator("#liblist").inner_text(), "search: says when nothing matches")
    fast = p.evaluate("""() => { const S = Repsmith.S, src = S.sessions.slice(); for (let r = 1; r < 9; r++) src.forEach(x => S.sessions.push({ ...x, id: x.id + '_' + r, startedAt: x.startedAt - r * 210 * 864e5, endedAt: x.endedAt - r * 210 * 864e5 }));
      S.view = 'progress'; S.prog.tab = 'strength'; const a = performance.now(); Repsmith.render(); return performance.now() - a; }"""); ok(fast < 400, "Strength opens quickly with 540 workouts", round(fast)); ctx.close()
    # --- 4. Android app, bridge faked
    ctx, p = fresh(b, fake=True); calls = lambda m: p.evaluate("m => window.__calls.filter(c => c[1] === m)", m)
    click(p, "button[data-a=start-day]"); click(p, ".cta-dock .btn"); p.wait_for_timeout(200); ok(not calls("schedule"), "no system alarm while the app is on screen")
    p.evaluate(HIDE, "hidden"); p.wait_for_timeout(150); c = calls("schedule"); n = c[0][2]["notifications"][0] if c else {}
    ok(len(c) == 1 and n["channelId"] == "rest" and n["schedule"]["allowWhileIdle"] and n["isExactNotification"] and abs(p.evaluate("t => Date.parse(t) - Repsmith.S.timer.endAt", n["schedule"]["at"])) < 5, "phone locked: alarm at the end of the rest", c)
    k = len(calls("cancel")); p.evaluate(HIDE, "visible"); p.wait_for_timeout(100); ok(len(calls("cancel")) == k + 1 and len(calls("schedule")) == 1, "back in the app: the alarm is taken back")
    click(p, "[data-a=timer-skip]"); p.evaluate(HIDE, "hidden"); p.wait_for_timeout(100); ok(len(calls("schedule")) == 1, "no rest, no alarm"); p.evaluate(HIDE, "visible")
    ok(not calls("writeFile"), "no copy before the workout is finished"); click(p, "[data-a=finish]"); click(p, "[data-a=summary-save]"); p.wait_for_timeout(200); w = calls("writeFile")
    ok(len(w) == 1 and w[0][2]["directory"] == "DOCUMENTS" and w[0][2]["path"].startswith("Repsmith/repsmith-auto-"), "a finished workout writes a copy to Documents", [x[2]["path"] for x in w])
    d = p.evaluate("t => { const o = JSON.parse(t); return [o.app, o.sessions.length, o.sessions.some(x => x.rest)]; }", w[0][2]["data"]); ok(d == ["repsmith", 61, False], "the copy is a full backup with the new workout", d)
    p.evaluate("() => { window.__calls.length = 0; delete Repsmith.S.settings.bkFile; window.__fail = (q, m, a) => m === 'writeFile' && /auto-\\d{4}-\\d\\d\\.json$/.test(a.path); Repsmith.S.view = 'today'; Repsmith.render(); }")
    click(p, "button[data-a=start-day]"); click(p, ".cta-dock .btn"); click(p, "[data-a=finish]"); click(p, "[data-a=summary-save]"); p.wait_for_timeout(200); w = calls("writeFile")
    ok(len(w) == 2 and not p.evaluate("() => Repsmith.S.settings.autoBkErr"), "a file from an earlier install: the copy goes next to it", [x[2]["path"] for x in w]); ctx.close()
    ok(not errs, "no page errors", errs[:3]); b.close()
finally: srv.kill()
print(f"0.24 tests: {P} pass, {F} fail"); sys.exit(1 if F else 0)
