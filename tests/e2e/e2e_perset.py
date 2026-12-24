"""0.20: plan exercise menu (settings + swap) and double progression with its own rep range and RPE per set.
Real UI: the plan screen, the exercise menu, the swap sheet with undo, the item sheet rows, a workout, the next suggestion,
simple mode, a plan file import, and the layout of the new rows at 360 and 412 px in both themes."""
import os as _os, subprocess, sys, time, json
from playwright.sync_api import sync_playwright
import _nosplash  # noqa: F401
from _nosplash import con_log, con_field
_APP = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", ".."))
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8797", "-d", _APP], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
SHOTS = _os.environ.get("SHOTS")
HERE = _os.path.dirname(_os.path.abspath(__file__)); planf = _os.path.join(HERE, "_perset_tmp.json")
P = F = 0; errs = []
def ok(c, m, extra=""):
    global P, F
    if c: P += 1; print("PASS", m)
    else: F += 1; print("FAIL", m, extra)

PLAN = """() => { const R = window.Repsmith, S = R.S;
  S.templates = [{ id: 'tp1', name: 'Test', perWeek: 3, createdAt: 1, updatedAt: 1, skips: [], adjust: {}, days: [{ id: 'd1', name: 'Upper', items: [
    { id: 'i1', exId: 'machine-chest-press', method: 'H1', scheme: 'topback', sets: 1, reps: '5-9', rpe: 10, rpeMax: 10, backoffSets: 1, backoffReps: '10-12', backoffPct: 90, rest: 120, warmups: 0, cue: ['Notatka klatka', 'Chest note'] },
    { id: 'i2', exId: 'cable-curl', method: 'H1', scheme: 'straight', sets: 2, reps: '10-12', rpe: 9, rpeMax: 9, backoffSets: 2, backoffReps: '', backoffPct: 90, rest: 90, warmups: 0 } ] }] }];
  S.settings.activeTemplateId = 'tp1'; S.settings.onboarded = true; R.persist('templates', 'settings'); }"""
item = lambda p, i: p.evaluate("(i) => JSON.parse(JSON.stringify(window.Repsmith.S.templates[0].days[0].items.find(x => x.id === i) || null))", i)
def menu(p, i):
    p.locator(f"button[data-a=plan-item-menu][data-i={i}]").click(); p.wait_for_timeout(200)
    return [b.inner_text().strip() for b in p.locator("#pop button[data-a=pop-pick]").all()]
def open_plan(p):
    p.evaluate("() => window.Repsmith.A['open-plan']({ dataset: { v: 'tp1' } })"); p.wait_for_timeout(250)

try:
  with sync_playwright() as pw:
    b = pw.chromium.launch()
    p = b.new_context(viewport={"width": 360, "height": 800}, locale="pl-PL", has_touch=True).new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.goto("http://localhost:8797/index.html"); p.wait_for_selector("text=Dziś trening"); p.evaluate("() => { window.Repsmith.S.settings.focus = false; }")  # 0.21: focus mode is the default; this test reads every card
    p.evaluate(PLAN); open_plan(p)

    # --- 1. the plan exercise menu has settings and swap first
    labels = menu(p, "i1")
    ok(labels[:2] == ["Ustawienia ćwiczenia", "Zamień ćwiczenie"] and "Usuń" in labels, "menu: settings and swap first, move/link/remove kept", str(labels))
    p.locator("#pop button[data-a=pop-pick][data-v=set]").click(); p.wait_for_timeout(250)
    ok(p.locator("#sheet #it-rest").count() == 1 and "Wyciskanie na maszynie" in p.locator("#sheet").inner_text(), "Ustawienia opens the exercise settings sheet")
    p.locator("#sheet button[data-a=sheet-close]").first.click(); p.wait_for_timeout(200)

    # --- 2. swap from suggestions keeps the settings, drops the plan note, undo restores
    menu(p, "i1"); p.locator("#pop button[data-a=pop-pick][data-v=swap]").click(); p.wait_for_timeout(250)
    txt = p.locator("#sheet").inner_text()
    ok("Zamień ćwiczenie" in txt and "Zmienia tylko plan" in txt and p.locator("#sheet button[data-a=do-sub]").count() >= 1, "swap sheet: suggestions and what the swap keeps")
    new_id = p.locator("#sheet button[data-a=do-sub]").first.get_attribute("data-v")
    p.locator("#sheet button[data-a=do-sub]").first.click(); p.wait_for_timeout(300)
    it = item(p, "i1")
    ok(it["exId"] == new_id and it["scheme"] == "topback" and it["reps"] == "5-9" and it["backoffReps"] == "10-12" and it["rest"] == 120 and it["method"] == "H1" and "cue" not in it,
       f"swapped to {new_id}: top set 5-9 + back-off 10-12, rest 120, H1 kept, plan note gone", json.dumps(it))
    ok("Wymieniono" in (p.locator("#toast").inner_text() or ""), "toast says what was swapped")
    p.locator("#toast button[data-a=toast-undo]").click(); p.wait_for_timeout(250)
    it = item(p, "i1"); ok(it["exId"] == "machine-chest-press" and it["cue"] == ["Notatka klatka", "Chest note"], "undo puts the old exercise and its note back")
    # swap from the full list
    menu(p, "i1"); p.locator("#pop button[data-a=pop-pick][data-v=swap]").click(); p.wait_for_timeout(200)
    p.locator("#sheet button[data-a=sub-pick]").click(); p.wait_for_timeout(250)
    ok(p.locator("#sheet button[data-a=pick][data-v=machine-shoulder-press]").count() == 0, "the list opens filtered to the old movement pattern")
    p.locator("#sheet button[data-a=pick-clear]").first.click(); p.wait_for_timeout(200)
    p.fill("#pickq", "nad głowę na maszynie"); p.wait_for_timeout(250)
    p.locator("#sheet button[data-a=pick][data-v=machine-shoulder-press]").click(); p.wait_for_timeout(300)
    it = item(p, "i1"); ok(it["exId"] == "machine-shoulder-press" and it["reps"] == "5-9" and it["scheme"] == "topback", "swap from the list: machine shoulder press, settings kept")
    ok("Wyciskanie nad głowę na maszynie" in p.locator("main").inner_text(), "the plan screen shows the new exercise")

    # --- 3. different rep range and RPE per set (double progression)
    menu(p, "i2"); p.locator("#pop button[data-a=pop-pick][data-v=set]").click(); p.wait_for_timeout(250)
    p.locator("#sheet button[data-a=ps-mode][data-v=diff]").click(); p.wait_for_timeout(200)
    ok(p.locator("#sheet .ps-row").count() == 2 and p.input_value("#ps-lo-0") == "10" and p.input_value("#ps-hi-1") == "12", "Różne: two rows from 2 x 10-12")
    ok(p.locator("#sheet #it-sets").count() == 0, "the sets field gives way to the rows")
    p.fill("#ps-lo-0", "6"); p.fill("#ps-hi-0", "9")
    p.locator("#sheet button[data-a=ps-rpe][data-v='0']").click(); p.wait_for_timeout(200)
    p.locator("#sheet button[data-a=rpe-set][data-v='10']").click(); p.wait_for_timeout(200)
    ok(p.input_value("#ps-lo-0") == "6" and p.input_value("#ps-hi-0") == "9", "typed values survive the RPE picker")
    p.locator("#sheet button[data-a=ps-add]").click(); p.wait_for_timeout(200)
    p.fill("#ps-lo-2", "15"); p.fill("#ps-hi-2", "20")
    p.locator("#sheet button[data-a=ps-rpe][data-v='2']").click(); p.wait_for_timeout(200)
    p.locator("#sheet button[data-a=rpe-set][data-v='8']").click(); p.wait_for_timeout(200)
    # a wrong row is refused with a reason
    p.fill("#ps-lo-1", "12"); p.fill("#ps-hi-1", "10")
    p.locator("#sheet button[data-a=item-save]").click(); p.wait_for_timeout(200)
    ok(p.locator("#sheet .err").count() == 1 and item(p, "i2").get("perSet") is None, "12-10 is refused, nothing saved", p.locator("#sheet").inner_text()[:200])
    if SHOTS: p.screenshot(path=_os.path.join(SHOTS, "perset_sheet_360_light.png"))
    p.fill("#ps-lo-1", "10"); p.fill("#ps-hi-1", "12")
    ok(p.evaluate("() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('#sheet .ps-row')].every(r => r.scrollWidth <= r.clientWidth + 1)"), "rows fit at 360 px, no sideways scroll")
    small = p.evaluate("() => [...document.querySelectorAll('#sheet .ps-row input, #sheet .ps-row button')].map(e => e.getBoundingClientRect()).filter(r => r.height < 47.5 || r.width < 40).length")
    ok(small == 0, "row controls are at least 48 px high", str(small))
    p.locator("#sheet button[data-a=item-save]").click(); p.wait_for_timeout(250)
    it = item(p, "i2")
    ok(it["perSet"] == [{"reps": "6-9", "rpe": 10, "rpeMax": 10}, {"reps": "10-12", "rpe": 9, "rpeMax": 9}, {"reps": "15-20", "rpe": 8, "rpeMax": 8}] and it["sets"] == 3 and it["method"] == "H1" and it["scheme"] == "straight",
       "saved: 6-9 @10, 10-12 @9, 15-20 @8, 3 sets, H1", json.dumps(it))
    ok("3 serie: 6-9, 10-12, 15-20" in p.locator("main").inner_text(), "the plan row shows every set range")
    # top set + back-off turns into per-set rows
    menu(p, "i1"); p.locator("#pop button[data-a=pop-pick][data-v=set]").click(); p.wait_for_timeout(250)
    p.locator("#sheet button[data-a=ps-mode][data-v=diff]").click(); p.wait_for_timeout(200)
    ok([p.input_value("#ps-lo-0"), p.input_value("#ps-hi-0"), p.input_value("#ps-lo-1"), p.input_value("#ps-hi-1")] == ["5", "9", "10", "12"], "top set + back-off becomes rows 5-9 and 10-12")
    p.locator("#sheet button[data-a=ps-mode][data-v=same]").click(); p.wait_for_timeout(200)
    ok(p.locator("#sheet .ps-row").count() == 0 and p.locator("#sheet #it-sets").count() == 1 and p.input_value("#tg-lo") == "5", "back to Takie same: one target, 2 sets")
    p.locator("#sheet button[data-a=sheet-close]").first.click(); p.wait_for_timeout(200)
    ok(item(p, "i1")["scheme"] == "topback", "closing without saving changes nothing")

    # --- 4. a workout: every set its own target; next time every set its own load
    p.evaluate("() => { window.Repsmith.S.view = 'today'; window.Repsmith.render(); }"); p.wait_for_timeout(200)
    p.locator("button[data-a=start-day]").first.click(); p.wait_for_timeout(500)
    sets = p.evaluate("() => window.Repsmith.S.active.items.find(i => i.exId === 'cable-curl').sets.map(s => [s.kind, s.target.reps, s.target.rpe])")
    ok(sets == [["work", "6-9", 10], ["work", "10-12", 9], ["work", "15-20", 8]], "workout: three sets with their own range and RPE", str(sets))
    ok("cel 6-9 · RPE 10, potem 10-12 · RPE 9, 15-20 · RPE 8" in p.locator("main").inner_text(), "the goal line shows the targets per set")
    p.evaluate("""() => { const a = window.Repsmith.S.active; const W = { 'cable-curl': [[40, 9, 10], [35, 11, 9], [25, 20, 8]] };
      a.items.forEach(it => it.sets.forEach((s, k) => { const v = (W[it.exId] || [])[k] || [50, 7, 10]; s.weight = String(v[0]); s.reps = String(v[1]); s.rpe = String(v[2]); s.done = true; }));
      window.Repsmith.persist('active'); window.Repsmith.render(); }""")
    p.locator("button[data-a=finish]").first.click(); p.wait_for_timeout(300); p.locator("button[data-a=summary-save]").click(); p.wait_for_timeout(500)
    p.evaluate("() => { window.Repsmith.S.view = 'today'; window.Repsmith.render(); }"); p.wait_for_timeout(200)
    p.locator("button[data-a=start-day]").first.click(); p.wait_for_timeout(500)
    sug = p.evaluate("() => { const it = window.Repsmith.S.active.items.find(i => i.exId === 'cable-curl'); return { loads: it.sug.loads, reps: it.sug.reps, why: it.sug.why, id: it.id } }")
    # 40 x 9 = top of 6-9 -> 42.5 (step 2.5), 35 x 11 -> hold, 25 x 20 = top of 15-20 at RPE 8 -> 27.5
    ok(sug["loads"] == [42.5, 35, 27.5] and sug["reps"] == [6, 12, 15] and sug["why"] == "psUp", "next workout: 42.5 / 35 / 27.5 kg, targets 6 / 12 / 15", json.dumps(sug))
    ph = [x.strip() for x in p.locator(f"button.fv[data-k=weight][data-i='{sug['id']}']").all_inner_texts()]
    ok(ph[:3] == ["42,5", "35", "27,5"], "each set row shows its own suggested load", str(ph))
    ok("Dziś 42,5 / 35 / 27,5 kg × 6/12/15" in p.locator("main").inner_text(), "the goal line lists every set")
    p.locator(f"button.icon-btn[data-a=ex-info]").nth(1).click(); p.wait_for_timeout(200)
    ok("więcej kg w 2 z 3" in p.locator("#sheet").inner_text(), "the reason is under (i)")
    p.locator("#sheet button[data-a=sheet-close]").first.click(); p.wait_for_timeout(200)
    p.locator(f"button.fv[data-k=weight][data-i='{sug['id']}']").first.click(); p.wait_for_timeout(200)
    con_log(p); p.wait_for_timeout(300)
    s0 = p.evaluate("() => { const s = window.Repsmith.S.active.items.find(i => i.exId === 'cable-curl').sets[0]; return [s.weight, s.reps, s.done] }")
    ok(s0 == ["42.5", "6", True], "Zapisz serię without typing logs the suggestion of that set", str(s0))
    if SHOTS: p.screenshot(path=_os.path.join(SHOTS, "perset_workout_360_light.png"))
    p.evaluate("() => { const R = window.Repsmith; R.S.active = null; R.persist('active'); }")

    # --- 5. simple mode keeps the per-set setup
    p.evaluate("() => { const R = window.Repsmith; R.S.templates[0].mode = 'simple'; R.persist('templates'); }"); open_plan(p)
    menu(p, "i2"); p.locator("#pop button[data-a=pop-pick][data-v=set]").click(); p.wait_for_timeout(250)
    ok("trybie zaawansowanym" in p.locator("#sheet").inner_text() and p.locator("#sheet .ps-row").count() == 0, "simple mode: says where to change the sets")
    p.fill("#it-rest", "100"); p.locator("#sheet button[data-a=item-save]").click(); p.wait_for_timeout(250)
    it = item(p, "i2"); ok(it["rest"] == 100 and len(it["perSet"]) == 3, "simple mode save keeps the three sets", json.dumps(it))

    # --- 6. a plan file with perSet survives import (normalisation)
    f = {"app": "repsmith", "kind": "plan", "version": 1, "plan": {"name": "Import PS", "perWeek": 3, "days": [{"name": "A", "items": [
        {"exId": "preacher-curl", "method": "H1", "scheme": "straight", "sets": 9, "reps": "6-9", "rest": 120, "perSet": [{"reps": "6-9", "rpe": 10}, {"reps": "10-12", "rpe": 9.3}, {"reps": "15-20+"}]},
        {"exId": "pec-deck", "method": "P2", "scheme": "straight", "sets": 2, "reps": "10", "rest": 90, "perSet": [{"reps": "8"}]}]}]}, "customExercises": [], "media": {}}
    json.dump(f, open(planf, "w"))
    p.evaluate("() => { window.Repsmith.S.view = 'today'; window.Repsmith.render(); }"); p.wait_for_timeout(200)
    p.locator("button[data-a=settings]").first.click(); p.wait_for_timeout(200)
    p.evaluate("() => document.querySelectorAll('.sheet details').forEach(d => { d.open = true; })")
    p.set_input_files("#importfile", planf); p.wait_for_timeout(400); p.locator("button[data-a=confirm-yes]").click(); p.wait_for_timeout(500)
    r = p.evaluate("() => { const tp = window.Repsmith.S.templates.find(t => t.name === 'Import PS'); return tp.days[0].items.map(i => ({ sets: i.sets, ps: i.perSet || null, rpe: i.rpe })) }")
    ok(r[0]["sets"] == 3 and r[0]["ps"] == [{"reps": "6-9", "rpe": 10, "rpeMax": 10}, {"reps": "10-12", "rpe": 9.5, "rpeMax": 9.5}, {"reps": "15-20", "rpe": None, "rpeMax": None}],
       "import: perSet cleaned (RPE 9.3 -> 9.5, 15-20+ -> 15-20, sets from rows)", json.dumps(r[0]))
    ok(r[1]["ps"] is None, "import: perSet on a non double-progression item is dropped")

    # --- 7. the rows at 412 px and in dark mode
    for w, scheme in [(412, "dark"), (360, "dark")]:
        q = b.new_context(viewport={"width": w, "height": 860}, locale="pl-PL", color_scheme=scheme, has_touch=True).new_page()
        q.on("pageerror", lambda e: errs.append(str(e)))
        q.goto("http://localhost:8797/index.html"); q.wait_for_selector("text=Dziś trening"); q.evaluate(PLAN); open_plan(q)
        menu(q, "i2"); q.locator("#pop button[data-a=pop-pick][data-v=set]").click(); q.wait_for_timeout(250)
        q.locator("#sheet button[data-a=ps-mode][data-v=diff]").click(); q.wait_for_timeout(150); q.locator("#sheet button[data-a=ps-add]").click(); q.wait_for_timeout(150)
        ok(q.evaluate("() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('#sheet .ps-row')].every(r => r.scrollWidth <= r.clientWidth + 1)"), f"rows fit at {w} px ({scheme})")
        if SHOTS: q.screenshot(path=_os.path.join(SHOTS, f"perset_sheet_{w}_{scheme}.png"))
        q.context.close()
    ok(errs == [], "no page errors", " | ".join(errs))
    b.close()
finally:
    srv.terminate()
    try: _os.remove(planf)
    except OSError: pass
print(f"\n{P} pass, {F} fail")
sys.exit(1 if F else 0)
