import { useEffect, useReducer } from 'react';
import Today from './screens/Today.jsx';
import Workout from './screens/Workout.jsx';
import { workoutSets, REST_SECONDS } from './data.js';

const q = new URLSearchParams(location.search);
if (q.get('theme')) document.documentElement.dataset.theme = q.get('theme');

function init() {
  const sets = workoutSets.map(s => ({ ...s, done: false }));
  const base = { screen: 'today', sets, elapsed: 0, rest: 0, restTotal: REST_SECONDS, frozen: q.has('still') };
  const at = q.get('screen');
  if (at === 'workout' || at === 'timer') {
    base.screen = 'workout'; base.elapsed = 754;
    sets.slice(0, 3).forEach(s => { s.done = true; });
    if (at === 'timer') { sets[2].pr = true; sets[2].justDone = true; base.rest = 192; }
  }
  return base;
}

function reducer(st, a) {
  switch (a.type) {
    case 'start': return { ...st, screen: 'workout' };
    case 'home': return { ...st, screen: 'today' };
    case 'tick': return { ...st, elapsed: st.elapsed + 1, rest: Math.max(0, st.rest - 1) };
    case 'kg': case 'reps': {
      const i = st.sets.findIndex(s => !s.done); if (i < 0) return st;
      const sets = st.sets.slice(); const s = { ...sets[i] };
      s[a.type] = Math.max(0, s[a.type] + a.d); sets[i] = s;
      return { ...st, sets };
    }
    case 'save': {
      const i = st.sets.findIndex(s => !s.done); if (i < 0) return st;
      const sets = st.sets.map(s => ({ ...s, justDone: false }));
      const best = Math.max(...st.sets.filter(s => s.done && !s.warmup).map(s => s.kg), 97.5);
      sets[i] = { ...sets[i], done: true, justDone: true, pr: !sets[i].warmup && sets[i].kg > best };
      return { ...st, sets, rest: REST_SECONDS, restTotal: REST_SECONDS };
    }
    case 'rest': return { ...st, rest: Math.max(0, st.rest + a.d), restTotal: Math.max(st.restTotal, st.rest + a.d) };
    case 'skip': return { ...st, rest: 0 };
    default: return st;
  }
}

export default function App() {
  const [st, dispatch] = useReducer(reducer, null, init);
  useEffect(() => {
    if (st.screen !== 'workout' || st.frozen) return;
    const id = setInterval(() => dispatch({ type: 'tick' }), 1000);
    return () => clearInterval(id);
  }, [st.screen, st.frozen]);

  return st.screen === 'today'
    ? <Today onStart={() => dispatch({ type: 'start' })} />
    : <Workout st={st} dispatch={dispatch} />;
}
