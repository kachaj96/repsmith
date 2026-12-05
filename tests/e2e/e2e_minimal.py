"""0.21: minimal screens (research + approved mockup). One accent per screen on the main action, the main action docked in
reach of the thumb, each number once, details behind (i) / ⋯ / taps; the plan as text with a drop-down menu; a one-time intro."""
import os as _os, subprocess, sys, time, json
from playwright.sync_api import sync_playwright
import _nosplash  # noqa: F401
_APP = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", ".."))
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8796", "-d", _APP], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
URL = "http://localhost:8796/index.html"
P = F = 0; errs = []
def ok(c, m, extra=""):
    global P, F
    if c: P += 1; print("PASS", m)
    else: F += 1; print("FAIL", m, extra)

SEED = """() => { const R = window.Repsmith, S = R.S;
  const I = (id, exId, o) => ({ id, exId, method: 'H1', scheme: 'topback', sets: 1, reps: '5-9', rpe: 10, rpeMax: 10, backoffSets: 1, backoffReps: '10-12', backoffPct: 90, rest: 120, warmups: 0, ...o });
  S.templates = [{ id: 'tp1', name: 'Upper Dominance 3 dni', perWeek: 3, createdAt: 1, updatedAt: 1, skips: [], adjust: {}, days: [
    { id: 'd1', name: 'Upper 1', items: [I('a', 'incline-machine-press', { cue: ['Akcent na górną część klatki.', 'Upper chest.'] }), I('b', 'dip'), I('c', 'pull-up'), I('e', 'dumbbell-lateral-raise', { scheme: 'straight', sets: 2, reps: '15-20' }),
      I('f', 'cable-curl', { scheme: 'straight', sets: 3, reps: '6-9', perSet: [{ reps: '6-9', rpe: 10, rpeMax: 10 }, { reps: '10-12', rpe: 9, rpeMax: 9 }, { reps: '15-20', rpe: 8, rpeMax: 8 }] })] },
    { id: 'd2', name: 'Lower', items: [I('g', 'romanian-deadlift'), I('h', 'leg-press')] },
    { id: 'd3', name: 'Upper 2', items: [I('j', 'machine-chest-press')] }] }];
  S.settings.activeTemplateId = 'tp1'; S.settings.onboarded = true;
  const st = (w, r, q, kind) => ({ id: Math.random().toString(36).slice(2), kind, weight: String(w), reps: String(r), rpe: String(q), done: true });
  const t0 = Date.now() - 9 * 864e5;
  S.sessions = [{ id: 's1', name: 'Upper 1', templateId: 'tp1', dayId: 'd3', startedAt: t0, endedAt: t0 + 3600e3, items: [
    { id: 'x1', exId: 'incline-machine-press', sig: 'H1|5-9|topback', sets: [st(60, 8, 10, 'top'), st(55, 11, 9, 'backoff')] }] }];
  R.persist('templates', 'settings', 'sessions'); S.view = 'today'; R.render(); }"""
# elements painted in the accent colour (background), visible on screen
ACCENT = """() => { const probe = document.createElement('i'); probe.style.color = 'var(--accent)'; document.body.appendChild(probe); const acc = getComputedStyle(probe).color; probe.remove();
  return [...document.querySelectorAll('#app *, #pop *, .cta-dock *')].filter(e => { const r = e.getBoundingClientRect(); if (!r.width || !r.height || r.bottom < 0 || r.top > innerHeight) return false;
    const cs = getComputedStyle(e); return cs.backgroundColor === acc && cs.visibility !== 'hidden'; }).map(e => (e.innerText || e.className).trim().slice(0, 40)); }"""
NOOVER = "() => document.documentElement.scrollWidth <= innerWidth"
def today(p): p.evaluate("() => { window.Repsmith.S.view = 'today'; window.Repsmith.render(); }"); p.wait_for_timeout(200)

try:
  with sync_playwright() as pw:
    b = pw.chromium.launch()
    # --- 1. the one-time intro (a context without the test flag that skips it)
    ctx = b.new_context(viewport={"width": 360, "height": 740}, locale="pl-PL", has_touch=True); ctx._nosplash = True
    ctx.add_init_script("try { sessionStorage.setItem('smith.splash', 'played'); } catch (e) {}")
    q = ctx.new_page(); q.on("pageerror", lambda e: errs.append(str(e)))
    q.goto(URL); q.wait_for_selector("text=Dziś trening"); q.wait_for_timeout(300)
    ok("Zanim zaczniesz" in q.locator("#sheet").inner_text() and q.locator("main .info", has_text="Zanim zaczniesz").count() == 0, "first start: the intro opens once as a window, not as a card on Today")
    q.locator("#sheet button[data-a=intro-ok]").click(); q.wait_for_timeout(300)
    ok(q.locator("#sheet").count() == 0, "Rozumiem closes it")
    q.reload(); q.wait_for_selector("text=Dziś trening"); q.wait_for_timeout(400)
    ok(q.locator("#sheet").count() == 0, "after a reload it does not come back")
    ctx.close()

    for w, scheme in [(360, "light"), (412, "dark")]:
        T = f"[{w} {scheme}]"
        p = b.new_context(viewport={"width": w, "height": 740}, locale="pl-PL", color_scheme=scheme, has_touch=True).new_page()
        p.on("pageerror", lambda e: errs.append(str(e)))
        p.goto(URL); p.wait_for_selector("text=Dziś trening"); p.evaluate(SEED); p.wait_for_timeout(300)
        # --- 2. Today
        main = p.locator("main").inner_text()
        ok("Upper 1" in p.locator(".hero h1").inner_text() and "5 ćwiczeń" in main and "Ten tydzień: 0 z 3" in main, f"{T} Today: day, count and week in words")
        ok(p.locator(".td-row").count() == 5 and "2 serie" in main and "3 serie" in main and "×" not in p.locator(".card").first.inner_text(), f"{T} Today: names and number of sets, no plan notation")
        cta = p.locator(".cta-dock button[data-a=start-day]").bounding_box(); nav = p.locator(".nav").bounding_box()
        ok(cta and cta["y"] + cta["height"] <= nav["y"] + 1 and cta["height"] >= 48, f"{T} Zacznij trening docked right above the tabs, in view", str(cta))
        acc = p.evaluate(ACCENT); ok(acc == ["Zacznij trening"], f"{T} Today: the only accent is Zacznij trening", str(acc))
        p.evaluate("() => window.scrollTo(0, document.body.scrollHeight)"); p.wait_for_timeout(150)
        last = p.locator(".td-row").last.bounding_box(); dock = p.locator(".cta-dock").bounding_box()
        ok(last["y"] + last["height"] <= p.locator(".cta-dock button").bounding_box()["y"] + 1, f"{T} the last row is not hidden under the docked button")
        ok(p.evaluate(NOOVER), f"{T} Today: no sideways scroll")
        p.locator("button[data-a=other-day]").click(); p.wait_for_timeout(200)
        items = [x.strip() for x in p.locator("#sheet button[data-a=menu-pick]").all_inner_texts()]
        ok(items == ["Lower", "Upper 2", "Pomiń: Upper 1", "Podgląd planu", "Pusty trening"] or (len(items) == 5 and items[2] == "Pomiń: Upper 1"), f"{T} Inny dzień: other days, skip, plan, empty workout", str(items))
        p.locator("#sheet button[data-a=menu-pick][data-v=d_d2]").click(); p.wait_for_timeout(250)
        ok(p.locator(".hero h1").inner_text() == "Lower", f"{T} picking a day changes Today")
        p.locator("button[data-a=other-day]").click(); p.wait_for_timeout(150); p.locator("#sheet button[data-a=menu-pick][data-v=d_d1]").click(); p.wait_for_timeout(250)

        # --- 3. workout
        p.locator(".cta-dock button[data-a=start-day]").click(); p.wait_for_timeout(500)
        if p.locator("button[data-a=ready-pick]").count(): p.locator("button[data-a=ready-pick][data-v='']").click(); p.wait_for_timeout(300)
        ok(p.locator(".ex-card").count() == 1 and p.locator(".ex-mini").count() == 4, f"{T} focus mode by default: the current exercise open, 4 on one line")
        goal = p.locator(".ex-card .goal").inner_text()
        ok(goal.startswith("Dziś 60 kg × 9") and "cel 5-9 @10, potem 10-12" in goal, f"{T} one goal line: today's load and the target", goal)
        ok(p.locator(".ex-card .sug, .ex-card .ex-tgt, .ex-card .cues-d, .ex-card .set .prev").count() == 0, f"{T} no separate suggestion, target, tips or previous column")
        ok("teraz" in p.locator(".ex-card .set.cur").inner_text().lower() and p.locator(".ex-card .set.cur").count() == 1, f"{T} the current set says Teraz")
        p.locator(".ex-card button[data-a=ex-info]").click(); p.wait_for_timeout(200)
        info = p.locator("#sheet").inner_text()
        ok("klatka piersiowa" in info and "maszyna" in info and "Akcent na górną część klatki." in info and "Dlaczego ten ciężar" in info, f"{T} (i): muscles, equipment, the tip and the reason", info[:160])
        p.locator("#sheet button[data-a=sheet-close]").first.click(); p.wait_for_timeout(200)
        pm = p.locator(".ex-card .pm-sets button").all(); ok(len(pm) == 2 and all((x.get_attribute("aria-label") or "") for x in pm) and all(x.bounding_box()["height"] >= 47.5 and x.bounding_box()["width"] >= 47.5 for x in pm), f"{T} + and − sets are 48 px icons with names")
        dl = p.locator(".cta-dock.wk button[data-a=dock-log]")
        ok(dl.inner_text().strip() == "Zapisz serię 1 · 60 × 9", f"{T} docked log button names the set and the values", dl.inner_text())
        acc = p.evaluate(ACCENT); ok(acc == ["Zapisz serię 1 · 60 × 9"], f"{T} workout: the only accent is Zapisz serię (Zakończ is neutral)", str(acc))
        dl.click(); p.wait_for_timeout(300)
        s0 = p.evaluate("() => { const s = window.Repsmith.S.active.items[0].sets[0]; return [s.weight, s.reps, s.done] }")
        ok(s0 == ["60", "9", True], f"{T} the docked button logs set 1 with the suggestion", str(s0))
        if p.locator("#timer").count(): p.evaluate("() => window.Repsmith.stopTimer()"); p.wait_for_timeout(100)
        ok("Zapisz serię 2" in p.locator(".cta-dock.wk button").inner_text(), f"{T} then it moves to set 2")
        ok(p.evaluate(NOOVER), f"{T} workout: no sideways scroll")
        p.locator("button[data-a=discard]").click(); p.wait_for_timeout(150); p.locator("button[data-a=confirm-yes]").click(); p.wait_for_timeout(300)

        # --- 4. plan
        p.evaluate("() => window.Repsmith.A['open-plan']({ dataset: { v: 'tp1' } })"); p.wait_for_timeout(300)
        ok(p.locator("main input").count() == 0 and p.locator("button[data-a=nav][data-v=plans].primary").count() == 0 and "Gotowe" not in p.locator("main").inner_text(), f"{T} plan: names as text, no fields, no Gotowe")
        ok("Aktywny" in p.locator(".pl-head").inner_text() and p.evaluate(ACCENT) == [], f"{T} plan: active in words, no accent (no single main action)")
        ok(p.locator(".pl-day").first.locator(".pl-row").count() == 5 and p.locator(".pl-day").nth(1).locator(".pl-row").count() == 0, f"{T} the first day is open, the others folded")
        ok("3 serie: 6-9, 10-12, 15-20" in p.locator("main").inner_text() and "2 serie · 2 min" in p.locator("main").inner_text(), f"{T} rows: sets and rest, or the set ranges")
        p.locator(".pl-day").nth(1).locator("button.chev[data-a=day-toggle]").click(); p.wait_for_timeout(200)
        ok(p.locator(".pl-day").nth(1).locator(".pl-row").count() == 2, f"{T} unfolding a day shows its exercises")
        p.locator("button[data-a=plan-item-menu][data-i=b]").click(); p.wait_for_timeout(200)
        pop = [x.strip() for x in p.locator("#pop button").all_inner_texts()]
        ok(pop == ["Ustawienia ćwiczenia", "Zamień ćwiczenie", "W górę", "W dół", "Seria łączona", "Usuń"] and p.locator("#pop button svg").count() == 6, f"{T} the ⋯ menu drops down with an icon and a word per action", str(pop))
        ok(p.evaluate("() => document.activeElement && document.activeElement.closest('#pop') !== null") and p.locator("button[data-a=plan-item-menu][data-i=b]").get_attribute("aria-expanded") == "true", f"{T} focus moves into the menu, the button says expanded")
        ok(all(x.bounding_box()["height"] >= 47.5 for x in p.locator("#pop button").all()) and p.evaluate(NOOVER) and p.evaluate("() => { const r = document.getElementById('pop').getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight; }"), f"{T} menu items 48 px, the menu stays on screen")
        p.keyboard.press("Escape"); p.wait_for_timeout(150)
        ok(p.locator("#pop").count() == 0 and p.evaluate("() => document.activeElement && document.activeElement.dataset.i === 'b'"), f"{T} Escape closes it and focus goes back to ⋯")
        p.locator("button[data-a=plan-item-menu][data-i=b]").click(); p.wait_for_timeout(150); p.mouse.click(5, 300); p.wait_for_timeout(150)
        ok(p.locator("#pop").count() == 0, f"{T} a tap outside closes it")
        p.locator("button[data-a=plan-item-menu][data-i=b]").click(); p.wait_for_timeout(150); p.locator("#pop button[data-v=down]").click(); p.wait_for_timeout(200)
        ok(p.evaluate("() => window.Repsmith.S.templates[0].days[0].items.map(i => i.id).join('')") == "acbef", f"{T} W dół moves the exercise")
        p.locator("button[data-a=plan-rename]").click(); p.wait_for_timeout(150); p.fill("#name-edit", "Mój plan"); p.locator("#sheet button[data-a=name-save]").click(); p.wait_for_timeout(200)
        ok(p.locator(".pl-head h1").inner_text() == "Mój plan", f"{T} the pencil renames the plan")
        p.locator(".pl-day").first.locator("button[data-a=day-menu]").click(); p.wait_for_timeout(150); p.locator("#sheet button[data-a=menu-pick][data-v=ren]").click(); p.wait_for_timeout(150)
        p.fill("#name-edit", ""); p.locator("#sheet button[data-a=name-save]").click(); p.wait_for_timeout(150)
        ok(p.locator("#sheet .err").count() == 1, f"{T} an empty name is refused")
        p.fill("#name-edit", "Góra A"); p.locator("#sheet button[data-a=name-save]").click(); p.wait_for_timeout(200)
        ok("Góra A" in p.locator(".pl-day").first.inner_text(), f"{T} the day menu renames the day")
        ok(p.evaluate(NOOVER), f"{T} plan: no sideways scroll")
        p.context.close()
    ok(errs == [], "no page errors", " | ".join(errs))
    b.close()
finally:
    srv.terminate()
print(f"\n{P} pass, {F} fail")
sys.exit(1 if F else 0)
