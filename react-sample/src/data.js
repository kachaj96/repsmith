// Sample data shaped like Repsmith 0.23's HEAVY-3 plan, day 1 (same content as the "before" shots).
export const today = {
  date: 'Wtorek, 15 grudnia',
  title: 'Przysiad ciężko + wyciskanie średnio',
  dayNo: 1,
  minutes: 48,
  block: { week: 1, of: 5 },
  week: { done: 0, of: 3 },
  exercises: [
    { id: 'sq', name: 'Przysiad ze sztangą', sets: 3, reps: 3, kg: 100, rpe: 8.5, last: '97,5 × 3' },
    { id: 'bp', name: 'Wyciskanie sztangi na ławce płaskiej', sets: 5, reps: 5, kg: 72.5, rpe: 7.5, last: '70 × 5' },
    { id: 'row', name: 'Wiosłowanie sztangą w opadzie', sets: 3, reps: 8, kg: 60, rpe: 7, last: '57,5 × 8' },
  ],
};

export const workoutSets = [
  { id: 'w1', label: 'R1', warmup: true, kg: 60, reps: 5 },
  { id: 'w2', label: 'R2', warmup: true, kg: 80, reps: 3 },
  { id: 's1', label: '1', kg: 100, reps: 3, rpe: 8 },
  { id: 's2', label: '2', kg: 92.5, reps: 3 },
  { id: 's3', label: '3', kg: 92.5, reps: 3 },
];

export const REST_SECONDS = 210;

export const kg = v => String(v).replace('.', ',');
export const clock = s => `${Math.floor(s / 60)}:${String(Math.max(0, s) % 60).padStart(2, '0')}`;
