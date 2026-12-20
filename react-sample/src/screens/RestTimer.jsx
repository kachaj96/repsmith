import Icon from '../ui/Icon.jsx';
import Num from '../ui/Num.jsx';
import Button from '../ui/Button.jsx';
import { kg, clock } from '../data.js';

export default function RestTimer({ st, dispatch, next }) {
  const open = st.rest > 0;
  const pr = st.sets.find(s => s.pr && s.justDone);
  return (<>
    <div className={`scrim${open ? ' open' : ''}`} onClick={() => dispatch({ type: 'skip' })} />
    <div className={`rest${open ? ' open' : ''}`} aria-hidden={!open} role="dialog" aria-label="Przerwa">
      {pr && (
        <div className="pr">
          <span className="pr-icon"><Icon name="flame" size={20} /></span>
          <div>
            <strong>Nowy rekord</strong>
            <p><span className="mono">{kg(pr.kg)} kg × {pr.reps}</span> · e1RM <span className="mono">110 kg</span> (+2,5)</p>
          </div>
        </div>
      )}
      <div className="rest-body">
        <p className="eyebrow">Przerwa</p>
        <div className="rest-clock"><Num size="xxl">{Math.floor(st.rest / 60)}<span className="colon">:</span>{clock(st.rest).split(':')[1]}</Num></div>
        <div className="rest-bar"><i style={{ '--p': st.rest / st.restTotal }} /></div>
        {next && <p className="rest-next">Następnie: seria {next.label} · <span className="mono">{kg(next.kg)} kg × {next.reps}</span></p>}
        <div className="rest-actions">
          <Button variant="quiet" size="md" onClick={() => dispatch({ type: 'rest', d: -15 })}>−15 s</Button>
          <Button variant="quiet" size="md" onClick={() => dispatch({ type: 'rest', d: 15 })}>+15 s</Button>
          <Button variant="secondary" size="md" className="grow" onClick={() => dispatch({ type: 'skip' })}>Pomiń przerwę</Button>
        </div>
      </div>
    </div>
  </>);
}
