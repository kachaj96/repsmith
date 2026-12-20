// Numbers are the content of a training log, so they get their own face: monospaced, tabular, dense.
export default function Num({ children, unit, size = 'md', dim = false }) {
  return (
    <span className={`num num-${size}${dim ? ' num-dim' : ''}`}>
      {children}{unit && <small>{unit}</small>}
    </span>
  );
}
