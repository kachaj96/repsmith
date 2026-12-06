"""0.22: designmotionhq patterns. Undo instead of "are you sure?" (set menu, remove exercise, past set, workout, measurement, run),
the whole-app error panel, drag-to-close sheets and empty screens with a next step. Real UI at 390 px, Polish."""
import os as _os, subprocess, sys, time
from playwright.sync_api import sync_playwright
import _nosplash  # noqa: F401
_APP = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", ".."))
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8822", "-d", _APP], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
SHOTS = _os.environ.get("SHOTS")
P = F = 0; errs = []
def ok(c, m, extra=""):
    global P, F
    if c: P += 1; print("PASS", m)
    else: F += 1; print("FAIL", m, extra)

PLAN = """() => { const R = window.Repsmith, S = R.S;
  S.templates = [{ id: 'tp1', name: 'Test', perWeek: 3, createdAt: 1, updatedAt: 1, skips: [], adjust: {}, days: [
    { id: 'd1', name: 'Upper', items: [
      { id: 'i1', exId: 'machine-chest-press', method: 'H1', scheme: 'straight', sets: 3, reps: '8-10', rpe: 8, rpeMax: 8, backoffSets: 0, backoffReps: '', backoffPct: 90, rest: 90, warmups: 0 },
      { id: 'i2', exId: 'cable-curl', method: 'H1', scheme: 'straight', sets: 2, reps: '10-12', rpe: 9, rpeMax: 9, backoffSets: 0, backoffReps: '', backoffPct: 90, rest: 90, warmups: 0 } ] },
    { id: 'd2', name: 'Pusty', items: [] }] }];
  S.settings.activeTemplateId = 'tp1'; S.settings.onboarded = true; S.settings.focus = false; R.persist('templates', 'settings'); R.render(); }"""
ev = lambda p, js: p.evaluate(js)
def toast(p): return p.locator("#toast").inner_text() if p.locator("#toast:not([hidden])").count() else ""
def undo(p): p.locator("#toast button[data-a=toast-undo]").click(); p.wait_for_timeout(250)
def nsets(p, i): return ev(p, f"() => (window.Repsmith.S.active.items.find(x => x.id === '{i}') || {{ sets: [] }}).sets.length")

try:
  with sync_playwright() as pw:
    b = pw.chromium.launch()
    p = b.new_context(viewport={"width": 390, "height": 844}, locale="pl-PL", has_touch=True).new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.goto("http://localhost:8822/index.html"); p.wait_for_selector("text=Dziś trening")

    # --- empty screens name the next step
    ev(p, "() => window.Repsmith.A.nav({ dataset: { v: 'history' } })"); p.wait_for_timeout(200)
    ok(p.locator(".empty button[data-a=nav][data-v=today]").count() == 1, "history without workouts: 'Zacznij trening' button")
    ev(p, "() => window.Repsmith.A.nav({ dataset: { v: 'progress' } })"); p.wait_for_timeout(200)
    ok(p.locator(".empty button[data-a=nav][data-v=today]").count() == 1, "strength progress without workouts: 'Zacznij trening' button")
    ev(p, PLAN); ev(p, "() => { window.Repsmith.S._pickedDay = 'd2'; window.Repsmith.A.nav({ dataset: { v: 'today' } }); }"); p.wait_for_timeout(200)
    ok(p.locator(".empty button[data-a=open-plan][data-v=tp1]").count() == 1, "today, day without exercises: 'Edytuj plan' button")
    ev(p, "() => { window.Repsmith.S._pickedDay = 'd1'; window.Repsmith.render(); }"); p.wait_for_timeout(150)

    # --- workout: set menu delete with undo
    p.locator("button[data-a=start-day]").click(); p.wait_for_timeout(400)
    iid = ev(p, "() => window.Repsmith.S.active.items[0].id"); n0 = nsets(p, iid)
    p.locator(f"button[data-a=set-menu][data-i='{iid}']").first.click(); p.wait_for_timeout(250)
    p.locator("#sheet button[data-a=menu-pick][data-v=del]").click(); p.wait_for_timeout(250)
    ok(nsets(p, iid) == n0 - 1 and "Usunięto serię" in toast(p) and p.locator("#toast button[data-a=toast-undo]").count() == 1, "set menu: set removed at once, toast with Cofnij", f"{n0} -> {nsets(p, iid)} '{toast(p)}'")
    ok(p.locator("#toast.has-act").count() == 1, "undo toast has the countdown bar")
    bb = p.locator("#toast button[data-a=toast-undo]").bounding_box(); ok(bb and bb["height"] >= 44, "Cofnij is a 44 px target", str(bb))
    if SHOTS: p.screenshot(path=_os.path.join(SHOTS, "022-undo-toast.png"))
    undo(p); ok(nsets(p, iid) == n0 and "Cofnięto" in toast(p), "Cofnij brings the set back", f"{nsets(p, iid)} vs {n0}, toast={toast(p)!r}")

    # --- workout: remove exercise with undo
    n_items = ev(p, "() => window.Repsmith.S.active.items.length")
    ev(p, f"() => window.Repsmith.A['item-menu']({{ dataset: {{ i: '{iid}' }} }})"); p.wait_for_timeout(200)
    if p.locator("#sheet button[data-a=menu-pick][data-v=del]").count() == 0:
        p.locator("#sheet button[data-a=menu-pick][data-v=more]").click(); p.wait_for_timeout(200)
    p.locator("#sheet button[data-a=menu-pick][data-v=del]").click(); p.wait_for_timeout(250)
    ok(ev(p, "() => window.Repsmith.S.active.items.length") == n_items - 1 and "Usunięto:" in toast(p), "exercise removed at once, toast names it", toast(p))
    undo(p); ok(ev(p, "() => window.Repsmith.S.active.items.length") == n_items and ev(p, "() => window.Repsmith.S.active.items[0].id") == iid, "Cofnij puts the exercise back in its place")

    # --- drag a sheet down to close it
    p.locator(f"button[data-a=set-menu][data-i='{iid}']").first.click(); p.wait_for_timeout(300)
    ok(p.locator("#sheet .sheet-grab").count() == 1, "sheet has a drag handle")
    g = p.locator("#sheet .sheet-grab").bounding_box(); x, y = g["x"] + g["width"] / 2, g["y"] + 2
    p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x, y + 60, steps=4); p.mouse.move(x, y + 160, steps=6); p.mouse.up(); p.wait_for_timeout(400)
    ok(p.locator("#sheet").count() == 0, "dragging the handle down 160 px closes the sheet")
    p.locator(f"button[data-a=set-menu][data-i='{iid}']").first.click(); p.wait_for_timeout(300)
    g = p.locator("#sheet .sheet-grab").bounding_box(); x, y = g["x"] + g["width"] / 2, g["y"] + 2
    p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x, y + 40, steps=10); p.wait_for_timeout(300); p.mouse.up(); p.wait_for_timeout(400)
    ok(p.locator("#sheet").count() == 1 and p.locator("#sheet .sheet").evaluate("e => e.style.transform") in ("", "none"), "a short slow drag snaps back")
    ev(p, "() => window.Repsmith.A['sheet-close']()"); p.wait_for_timeout(150)

    # --- error panel
    ev(p, "() => setTimeout(() => { throw new Error('boom-022'); }, 0)"); p.wait_for_timeout(300)
    txt = p.locator("#crash:not([hidden])").inner_text() if p.locator("#crash:not([hidden])").count() else ""
    ok("Coś poszło nie tak" in txt and "Wróć do treningu" in txt and "Uruchom ponownie" in txt, "uncaught error: panel with Wróć do treningu and Uruchom ponownie", txt[:200])
    if SHOTS: p.screenshot(path=_os.path.join(SHOTS, "022-crash.png"))
    p.locator("#crash button[data-crash=back]").click(); p.wait_for_timeout(300)
    ok(p.locator("#crash:not([hidden])").count() == 0 and ev(p, "() => window.Repsmith.S.view") == "workout" and ev(p, "() => !!window.Repsmith.S.active"), "back: panel gone, the workout is still there")
    ev(p, "() => { Promise.reject(new Error('rej-022')); }"); p.wait_for_timeout(300)
    ok(p.locator("#crash:not([hidden])").count() == 1, "unhandled promise rejection shows the panel too")
    p.locator("#crash button[data-crash=back]").click(); p.wait_for_timeout(200)
    ev(p, "() => { const e = new Error('x'); e.name = 'AbortError'; Promise.reject(e); }"); p.wait_for_timeout(300)
    ok(p.locator("#crash:not([hidden])").count() == 0, "a cancelled share (AbortError) is not an error")
    errs.clear()

    # --- finish, then past set / workout / measurement / run delete with undo
    ev(p, """() => { const R = window.Repsmith, S = R.S; S.active.items.forEach(it => it.sets.forEach(s => { s.weight = '40'; s.reps = '10'; s.done = true; })); R.persist('active'); }""")
    ev(p, "() => window.Repsmith.A.finish()"); p.wait_for_timeout(300)
    p.locator("#sheet button[data-a=summary-save]").click(); p.wait_for_timeout(400)
    sid = ev(p, "() => (window.Repsmith.S.sessions[0] || {}).id")
    ok(bool(sid), "workout finished and saved", str(ev(p, "() => [window.Repsmith.S.view, window.Repsmith.S.sheet && window.Repsmith.S.sheet.type]")))
    if sid:
        ev(p, f"() => window.Repsmith.A['open-session']({{ dataset: {{ v: '{sid}' }} }})"); p.wait_for_timeout(250)
        p.locator(f"button[data-a=session-del][data-v='{sid}']").click(); p.wait_for_timeout(300)
        ok(ev(p, "() => window.Repsmith.S.sessions.length") == 0 and p.locator("#sheet").count() == 0 and "Usunięto trening" in toast(p), "workout deleted at once (no 'are you sure?'), toast with Cofnij", toast(p))
        undo(p); ok(ev(p, "() => window.Repsmith.S.sessions.length") == 1, "Cofnij restores the workout")
        # past set
        sh = ev(p, f"() => {{ const s = window.Repsmith.S.sessions[0], it = s.items[0]; return {{ type: 'editSet', sesId: s.id, itemId: it.id, setId: it.sets[0].id, n: it.sets.length }}; }}")
        ev(p, f"() => {{ const R = window.Repsmith, S = R.S; S.sheet = {{ type: 'editSet', sesId: '{sh['sesId']}', itemId: '{sh['itemId']}', setId: '{sh['setId']}' }}; R.A['es-del'](); }}"); p.wait_for_timeout(250)
        cnt = lambda: ev(p, f"() => {{ const s = window.Repsmith.S.sessions.find(x => x.id === '{sid}'); const it = s && s.items.find(x => x.id === '{sh['itemId']}'); return it ? it.sets.length : -1; }}")
        ok(cnt() == sh["n"] - 1 and p.locator("#toast button[data-a=toast-undo]").count() == 1, "past set deleted, toast with Cofnij")
        undo(p); ok(cnt() == sh["n"], "Cofnij restores the past set")
    # measurement
    ev(p, "() => { const R = window.Repsmith, S = R.S; S.measurements = [{ id: 'm1', at: Date.now(), weight: 80 }]; R.persist('measurements'); S.sheet = { type: 'measure', editId: 'm1' }; R.A['m-del'](); }"); p.wait_for_timeout(250)
    ok(ev(p, "() => window.Repsmith.S.measurements.length") == 0 and "Usunięto pomiar" in toast(p), "measurement deleted at once, toast with Cofnij")
    undo(p); ok(ev(p, "() => window.Repsmith.S.measurements.length") == 1, "Cofnij restores the measurement")
    # run
    ev(p, "() => { const R = window.Repsmith, S = R.S; S.runs = [{ id: 'r1', at: Date.now(), distM: 5000, sec: 1500 }]; R.persist('runs'); S.sheet = { type: 'run', editId: 'r1' }; R.A['run-del'](); }"); p.wait_for_timeout(250)
    ok(ev(p, "() => window.Repsmith.S.runs.length") == 0 and "Usunięto bieg" in toast(p), "run deleted at once, toast with Cofnij")
    undo(p); ok(ev(p, "() => window.Repsmith.S.runs.length") == 1, "Cofnij restores the run")

    ok(not errs, "no page errors", str(errs[:3]))
    b.close()
finally:
    srv.terminate()
print(f"{P} pass, {F} fail"); sys.exit(1 if F else 0)
