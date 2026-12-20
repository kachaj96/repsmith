import Icon from './Icon.jsx';
const TABS = [['today', 'Dziś'], ['plans', 'Plany'], ['journal', 'Dziennik'], ['library', 'Ćwiczenia']];
export default function TabBar({ active = 'today' }) {
  return (
    <nav className="tabbar" aria-label="Główne">
      {TABS.map(([id, label]) => (
        <button key={id} className="tab" aria-current={id === active ? 'page' : undefined}>
          <Icon name={id} size={20} /><span>{label}</span>
        </button>
      ))}
    </nav>
  );
}
