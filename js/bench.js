// Ukur kemampuan HP di peta yang sedang dibuka, beberapa resolusi dan tingkat detail.
export const STAGES = [
  { n: 'Peta ini, resolusi 40%', s: .4 }, { n: 'Peta ini, 55%', s: .55 }, { n: 'Peta ini, 70%', s: .7 }, { n: 'Peta ini, 85%', s: .85 }, { n: 'Peta ini, 100%', s: 1 }, { n: 'Detail hemat, 55%', s: .55, hemat: true },
];
export const stats = a => { const s = [...a].sort((x, y) => x - y), q = p => s[Math.min(s.length - 1, Math.floor(s.length * p))] || 0; return { fps: 1000 / (a.reduce((x, y) => x + y, 0) / a.length), low: 1000 / q(.95) }; };
