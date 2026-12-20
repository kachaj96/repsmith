import Icon from '../ui/Icon.jsx';
import Num from '../ui/Num.jsx';
import Button from '../ui/Button.jsx';
import RestTimer from './RestTimer.jsx';
import { today, kg, clock } from '../data.js';

function Stepper({ label, value, unit, onDec, onInc }) {
  return (
    <div className="stepper">
      <button className="step-btn" aria-label={`${label} mniej`} onClick={onDec}><Icon name="minus" /></button>
      <div className="step-val"><Num size="xl" unit={unit}>{value}</Num><span>{label}</span></div>
      <button className="step-btn" aria-label={`${label} więcej`} onClick={onInc}><Icon name="plus" /></button>
    </div>
  );
}

export default function Workout({ st, dispatch }) {
  const ex = today.exercises[0];
  const total = st.sets.length + 8; // 2 more exercises in the plan
  const doneCount = st.sets.filter(s => s.done).length;
  const active = st.sets.find(s => !s.done);

  return (
    <div className="screen workout">
      <header className="wk-head">
        <button className="icon-btn" aria-label="Zwiń trening" onClick={() => dispatch({ type: 'home' })}><Icon name="chevron" /></button>
        <div className="wk-clock">
          <Num size="md">{clock(st.elapsed)}</Num>
          <span>{doneCount} z {total} serii</span>
        </div>
        <Button variant="quiet" size="sm">Zakończ</Button>
      </header>
      <div className="wk-progress"><i style={{ '--p': doneCount / total }} /></div>

      <main className="scroll">
        <section className="ex">
          <div className="ex-head">
            <h1>{ex.name}</h1>
            <button className="icon-btn" aria-label="Opis"><Icon name="info" size={20} /></button>
            <button className="icon-btn" aria-label="Więcej"><Icon name="more" size={20} /></button>
          </div>
          <p className="meta">cel {ex.sets} × {ex.reps} · RPE {kg(ex.rpe)} · przerwa 3:30</p>

          <ol className="sets">
            {st.sets.map(s => {
              const isActive = s === active;
              if (isActive) return (
                <li key={s.id} className="set set-active">
                  <div className="set-active-head">
                    <span className="set-tag">{s.warmup ? 'Rozgrzewka' : `Seria ${s.label}`}</span>
                    <span className="set-hint">poprzednio <span className="mono">92,5 × 3</span></span>
                  </div>
                  <div className="steppers">
                    <Stepper label="kg" value={kg(s.kg)} onDec={() => dispatch({ type: 'kg', d: -2.5 })} onInc={() => dispatch({ type: 'kg', d: 2.5 })} />
                    <Stepper label="powt." value={s.reps} onDec={() => dispatch({ type: 'reps', d: -1 })} onInc={() => dispatch({ type: 'reps', d: 1 })} />
                  </div>
                </li>
              );
              return (
                <li key={s.id} className={`set${s.done ? ' set-done' : ''}${s.warmup ? ' set-warm' : ''}${s.pr ? ' set-pr' : ''}`}>
                  <span className="set-label">{s.label}</span>
                  <Num size="md">{kg(s.kg)}<small>kg</small></Num>
                  <span className="set-x">×</span>
                  <Num size="md">{s.reps}</Num>
                  <span className="set-rpe">{s.rpe ? `RPE ${s.rpe}` : ''}</span>
                  <span className={`set-check${s.done ? ' on' : ''}`}>{s.done && <Icon name="check" size={18} stroke={2.6} />}</span>
                </li>
              );
            })}
          </ol>
        </section>

        <section className="next">
          <p className="eyebrow">Dalej</p>
          {today.exercises.slice(1).map(e => (
            <div key={e.id} className="next-row">
              <span>{e.name}</span>
              <Num size="sm" dim>{e.sets}×{e.reps} · {kg(e.kg)}</Num>
            </div>
          ))}
        </section>
      </main>

      <div className="dock">
        {active && (
          <Button className="grow" onClick={() => dispatch({ type: 'save' })}>
            <Icon name="check" size={20} stroke={2.6} />
            Zapisz serię {active.label}<span className="btn-num">{kg(active.kg)} × {active.reps}</span>
          </Button>
        )}
      </div>

      <RestTimer st={st} dispatch={dispatch} next={active} />
    </div>
  );
}
