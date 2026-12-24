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
    # focus mode: an "off" stored by an older version is reset once; switching it off again in 0.21 stays off
    q.evaluate("() => { const S = window.Repsmith.S; S.settings.focus = false; delete S.settings.ui021; window.Repsmith.persist('settings'); }"); q.wait_for_timeout(300)
    q.reload(); q.wait_for_selector("text=Dziś trening"); q.wait_for_timeout(400)
    ok(q.evaluate("() => [window.Repsmith.S.settings.focus, window.Repsmith.S.settings.ui021]") == [None, True], "an old stored focus=off is cleared once, so focus mode is on")
    q.evaluate("() => { window.Repsmith.S.settings.focus = false; window.Repsmith.persist('settings'); }"); q.wait_for_timeout(300)
    q.reload(); q.wait_for_selector("text=Dziś trening"); q.wait_for_timeout(400)
    ok(q.evaluate("() => window.Repsmith.S.settings.focus") is False, "turning it off after that is kept")
    ctx.close()

    for w, scheme in [(360, "light"), (412, "dark")]:
        T = f"[{w} {scheme}]"
        p = b.new_context(viewport={"width": w, "height": 740}, locale="pl-PL", color_scheme=scheme, has_touch=True).new_page()
        p.on("pageerror", lambda e: errs.append(str(e) + " @ " + (e.stack or "")[:400]))
        p.goto(URL); p.wait_for_selector("text=Dziś trening"); p.evaluate(SEED); p.wait_for_timeout(300)
        # --- 2. Today
        main = p.locator("main").inner_text()
        ok("Upper 1" in p.locator(".hero h1").inner_text() and "5 ćwiczeń" in main and "Ten tydzień: 0 z 3" in main, f"{T} Today: day, count and week in words")
        ok(p.locator(".td-row").count() == 5 and "2 serie" in main and "3 serie" in main and "@" not in p.locator(".card").first.inner_text(), f"{T} Today: names, sets and today's load, no plan notation (0.24)")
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
        ok(goal.startswith("Dziś 60 kg × 9") and "cel 5-9 · RPE 10, potem 10-12" in goal, f"{T} one goal line: today's load and the target", goal)
        ok(p.locator(".ex-card .sug, .ex-card .ex-tgt, .ex-card .cues-d, .ex-card .set .prev").count() == 0, f"{T} no separate suggestion, target, tips or previous column")
        ok("teraz" not in p.locator(".ex-card .sets").inner_text().lower() and p.locator(".ex-card .set.cur").count() == 1, f"{T} no Teraz word, the current set has only a frame")
        ok(p.locator(".ex-card .set-head span").first.inner_text().strip().lower() == "# · poprz.", f"{T} the first column is # · Poprz.", p.locator(".ex-card .set-head span").first.inner_text())
        pv = [x.strip() for x in p.locator(".ex-card .set .kind-btn .pv").all_inner_texts()]
        ok(pv == ["60×8 @10", "55×11 @9"], f"{T} the previous result of each set under its number", str(pv))
        ok([x.strip() for x in p.locator(".ex-card .set .fv.rpe").all_inner_texts()] == ["–", "–"], f"{T} RPE empty until entered (no target shown as a value)")
        p.locator(".ex-card button.icon-btn[data-a=ex-info]").click(); p.wait_for_timeout(200)
        info = p.locator("#sheet").inner_text()
        ok("Akcent na górną część klatki." in info and "Dlaczego ten ciężar" in info and "klatka piersiowa" not in info, f"{T} (i): the tip and the reason", info[:160])
        p.locator("#sheet button[data-a=sheet-close]").first.click(); p.wait_for_timeout(200)
        p.locator(".ex-card button[data-a=item-menu]").click(); p.wait_for_timeout(200)
        sub = p.locator("#sheet .menu-sub").inner_text()
        ok("klatka piersiowa" in sub and "maszyna" in sub, f"{T} ⋯: muscles and equipment", sub)
        p.locator("#sheet button[data-a=sheet-close]").first.click(); p.wait_for_timeout(200)
        ok(p.locator(".next-card .eyebrow").inner_text().strip().lower() == "dalej" and p.locator(".next-card .ex-mini").count() == 4 and "0 z 2" in p.locator(".next-card").inner_text(), f"{T} the next exercises in one Dalej card with 0 z N")
        ok(p.locator(".ex-card button[data-a=rest-start]").count() == 0 and "2:00" in p.locator(".wk-bar button[data-a=wk-timer]").inner_text(), f"{T} no separate play-rest button; the rest button on top shows the time")
        pm = p.locator(".ex-card .pm-sets button").all(); ok(len(pm) == 2 and all((x.get_attribute("aria-label") or "") for x in pm) and all(x.bounding_box()["height"] >= 47.5 and x.bounding_box()["width"] >= 47.5 for x in pm), f"{T} + and − sets are 48 px icons with names")
        dl = p.locator(".cta-dock.wk button[data-a=dock-log]")
        ok(dl.inner_text().strip() == "Zapisz serię 1 · 60 × 9", f"{T} docked log button names the set and the values", dl.inner_text())
        acc = p.evaluate(ACCENT); ok(acc == ["Zapisz serię 1 · 60 × 9"], f"{T} workout: the only accent is Zapisz serię (Zakończ is neutral)", str(acc))
        dl.click(); p.wait_for_timeout(300)
        s0 = p.evaluate("() => { const s = window.Repsmith.S.active.items[0].sets[0]; return [s.weight, s.reps, s.done] }")
        ok(s0 == ["60", "9", True], f"{T} the docked button logs set 1 with the suggestion", str(s0))
        if p.locator("#timer").count(): p.evaluate("() => window.Repsmith.stopTimer()"); p.wait_for_timeout(100)
        ok("Zapisz serię 2" in p.locator(".cta-dock.wk button[data-a=dock-log]").inner_text(), f"{T} then it moves to set 2")
        # keypad: 1-2-3 on top, -/+ step, Dalej walks kg -> powt. -> RPE -> Zapisz
        p.locator(".ex-card .set.cur button[data-k=weight]").click(); p.wait_for_timeout(250)
        keys = [x.strip() for x in p.locator("#con .con-pad button").all_inner_texts()]
        ok(keys[:3] == ["1", "2", "3"] and keys[4:7] == ["4", "5", "6"] and keys[8:11] == ["7", "8", "9"] and keys[7] == "−2,5" and keys[11] == "+2,5" and keys[12] == "," and keys[13] == "0" and keys[14] == "Dalej: powt.", f"{T} keypad laid out like a phone, with ±2,5 and Dalej", str(keys))
        ok(p.locator("#con .con-ctx").inner_text().strip() == "Seria 2 · kg" and p.locator(".cta-dock").count() == 0, f"{T} keypad title names the set and field, the docked button steps aside")
        for k in "57": p.locator(f"#con button[data-a=con-key][data-v='{k}']").click()
        p.wait_for_timeout(150)
        ok(p.locator(".ex-card .set.cur .fv.on").inner_text().strip() == "57", f"{T} the typed value shows in the row itself")
        p.locator("#con button[data-a=con-step][data-v='2.5']").click(); p.wait_for_timeout(150)
        ok(p.evaluate("() => window.Repsmith.S.active.items[0].sets[1].weight") == "59.5", f"{T} +2,5 adds to the typed value")
        p.locator("#con button[data-a=con-next]").click(); p.wait_for_timeout(150)
        ok(p.locator("#con .con-ctx").inner_text().strip() == "Seria 2 · powt." and p.locator("#con button[data-a=con-key][data-v='.']").is_disabled() and "Dalej: RPE" in p.locator("#con button[data-a=con-next]").inner_text(), f"{T} Dalej moves to reps (no comma for reps)")
        p.locator("#con button[data-a=con-key][data-v='1']").click(); p.locator("#con button[data-a=con-key][data-v='0']").click(); p.locator("#con button[data-a=con-next]").click(); p.wait_for_timeout(150)
        ok(p.locator("#con .con-grid button").count() == 9 and p.locator("#con button[data-a=con-log]").inner_text().strip() == "Zapisz serię 2", f"{T} then RPE and Zapisz serię")
        p.locator("#con button[data-a=con-rpe][data-v='9']").click(); p.wait_for_timeout(100); p.locator("#con button[data-a=con-log]").click(); p.wait_for_timeout(300)
        s1 = p.evaluate("() => { const s = window.Repsmith.S.active.items[0].sets[1]; return [s.weight, s.reps, s.rpe, s.done] }")
        ok(s1 == ["59.5", "10", "9", True], f"{T} the set is logged with the typed values", str(s1))
        ok(p.locator("#con .con-ctx").count() == 1 and p.locator("#con .con-ctx").inner_text().strip() == "Seria 1 · +kg", f"{T} after logging, the keypad moves to the next exercise (dips: +kg)", p.locator("#con").inner_text()[:60] if p.locator("#con").count() else "no keypad")
        if p.locator("#con").count(): p.locator("#con button[data-a=con-close]").click(); p.wait_for_timeout(150)
        if p.locator("#timer").count(): p.evaluate("() => window.Repsmith.stopTimer()"); p.wait_for_timeout(100)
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
        ok(pop == ["Ustawienia ćwiczenia", "Zamień ćwiczenie", "Przesuń", "Seria łączona", "Usuń"] and p.locator("#pop button svg").count() == 5, f"{T} the ⋯ menu drops down with an icon and a word per action", str(pop))
        ok(p.evaluate("() => document.activeElement && document.activeElement.closest('#pop') !== null") and p.locator("button[data-a=plan-item-menu][data-i=b]").get_attribute("aria-expanded") == "true", f"{T} focus moves into the menu, the button says expanded")
        ok(all(x.bounding_box()["height"] >= 47.5 for x in p.locator("#pop button").all()) and p.evaluate(NOOVER) and p.evaluate("() => { const r = document.getElementById('pop').getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth && r.bottom <= innerHeight; }"), f"{T} menu items 48 px, the menu stays on screen")
        p.keyboard.press("Escape"); p.wait_for_timeout(150)
        ok(p.locator("#pop").count() == 0 and p.evaluate("() => document.activeElement && document.activeElement.dataset.i === 'b'"), f"{T} Escape closes it and focus goes back to ⋯")
        p.locator("button[data-a=plan-item-menu][data-i=b]").click(); p.wait_for_timeout(150); p.mouse.click(5, 300); p.wait_for_timeout(150)
        ok(p.locator("#pop").count() == 0, f"{T} a tap outside closes it")
        p.locator("button[data-a=plan-item-menu][data-i=b]").click(); p.wait_for_timeout(150); p.locator("#pop button[data-v=mv]").click(); p.wait_for_timeout(150)
        ok([x.strip() for x in p.locator("#pop button").all_inner_texts()] == ["W górę", "W dół"], f"{T} Przesuń opens up / down")
        p.locator("#pop button[data-v=down]").click(); p.wait_for_timeout(200)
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
    # 0.21.2: changing the exercise in the plan (top + back-off -> per-set ranges) keeps "Poprz." by the order of the working sets
    p = b.new_context(viewport={"width": 360, "height": 740}, locale="pl-PL").new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
    p.goto(URL); p.wait_for_selector("text=Dziś trening"); p.evaluate(SEED); p.wait_for_timeout(300)
    p.evaluate("""() => { const R = window.Repsmith, it = R.S.templates[0].days[0].items[0]; Object.assign(it, { scheme: 'straight', sets: 2, reps: '6-9', perSet: [{ reps: '6-9', rpe: 10, rpeMax: 10 }, { reps: '10-12', rpe: 9, rpeMax: 9 }] }); R.persist('templates'); R.render(); }""")
    p.locator(".cta-dock button[data-a=start-day]").click(); p.wait_for_timeout(500)
    if p.locator("button[data-a=ready-pick]").count(): p.locator("button[data-a=ready-pick][data-v='']").click(); p.wait_for_timeout(300)
    kinds = p.evaluate("() => window.Repsmith.S.active.items[0].sets.map(x => x.kind).join(',')")
    pv = [x.strip() for x in p.locator(".ex-card .set .kind-btn .pv").all_inner_texts()]
    ok(kinds == "work,work" and pv == ["60×8 @10", "55×11 @9"], "after switching top + back-off to per-set ranges, each set still shows its previous result", f"{kinds} {pv}")
    p.context.close()
    ok(errs == [], "no page errors", " | ".join(errs))
    b.close()
finally:
    srv.terminate()
print(f"\n{P} pass, {F} fail")
sys.exit(1 if F else 0)
