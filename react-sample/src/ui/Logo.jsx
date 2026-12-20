export default function Logo() {
  return (
    <div className="brand">
      <svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true">
        <rect width="26" height="26" rx="7" fill="var(--accent)" />
        <path d="M9 7 7.5 19M14.5 7 13 19M6.5 11h13M6 15h13" stroke="var(--accent-ink)" strokeWidth="2.2" strokeLinecap="round" />
      </svg>
      <span>Repsmith</span>
    </div>
  );
}
