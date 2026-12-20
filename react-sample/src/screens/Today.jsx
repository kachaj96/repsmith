import Logo from '../ui/Logo.jsx';
import Icon from '../ui/Icon.jsx';
import Num from '../ui/Num.jsx';
import Button from '../ui/Button.jsx';
import TabBar from '../ui/TabBar.jsx';
import { today, kg } from '../data.js';

export default function Today({ onStart }) {
  const t = today;
  return (
    <div className="screen">
      <header className="topbar">
        <Logo />
        <button className="icon-btn" aria-label="Ustawienia"><Icon name="tune" /></button>
      </header>

      <main className="scroll">
        <p className="eyebrow">{t.date}</p>
        <h1 className="title">{t.title}</h1>
        <p className="meta">Dzień {t.dayNo} · ok. {t.minutes} min · tydzień {t.block.week} z {t.block.of}</p>

        <div className="week" aria-label={`Ten tydzień: ${t.week.done} z ${t.week.of}`}>
          <span>Ten tydzień</span>
          <div className="week-segs">
            {Array.from({ length: t.week.of }, (_, i) => <i key={i} className={i < t.week.done ? 'on' : ''} />)}
          </div>
          <Num size="sm">{t.week.done}/{t.week.of}</Num>
        </div>

        <ol className="plan">
          {t.exercises.map((e, i) => (
            <li key={e.id} className="plan-item" style={{ '--i': i }}>
              <div className="plan-main">
                <h2>{e.name}</h2>
                <p>ostatnio <span className="mono">{e.last}</span> · RPE {kg(e.rpe)}</p>
              </div>
              <div className="plan-load">
                <Num size="lg" unit="kg">{kg(e.kg)}</Num>
                <Num size="sm" dim>{e.sets}×{e.reps}</Num>
              </div>
            </li>
          ))}
        </ol>
      </main>

      <div className="dock">
        <Button variant="quiet" size="md">Inny dzień</Button>
        <Button className="grow" onClick={onStart}>Zacznij trening</Button>
      </div>
      <TabBar active="today" />
    </div>
  );
}
