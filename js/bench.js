// Ukur kemampuan HP di tempat mobil berada: beberapa resolusi, dengan MSAA, detail hemat, dan sambil melaju 160 km/jam.
export const STAGES = [ // t = indeks TINGKAT di lapis.js
  { n: 'Resolusi 50%', t: 4 }, { n: 'Resolusi 74%', t: 2 }, { n: 'Resolusi 100%', t: 0 }, { n: 'Resolusi 74% + MSAA', t: 2, msaa: true }, { n: 'Detail hemat, 74%', t: 2, hemat: true }, { n: 'Ngebut 160 km/jam, 86%', t: 1, laju: true },
];
export const stats = a => { const s = [...a].sort((x, y) => x - y), q = p => s[Math.min(s.length - 1, Math.floor(s.length * p))] || 0; return { fps: 1000 / (a.reduce((x, y) => x + y, 0) / a.length), low: 1000 / q(.95) }; };
