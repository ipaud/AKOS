// Láminas del sistema: el juego del tablero y las opciones de color. Ejecutar: node laminas.mjs
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const { shoot } = await import('./lamina.mjs');
const here = dirname(fileURLToPath(import.meta.url));
const svg = (name, h, style = '') => readFileSync(join(here, 'svg', `${name}.svg`), 'utf8').replace('<svg ', `<svg style="height:${h}px;flex:none;display:block;${style}" `);
const maps = JSON.parse(readFileSync(join(here, 'mapas.json'), 'utf8'));
const grid = (rows, h, x = 0) => rows.flatMap((r, j) => [...r].map((c, i) => c === 'X' ? `<rect x="${x + i * 12 + 0.8}" y="${j * 12 + 0.8}" width="10.4" height="10.4"/>` : '')).join('');
const word = (text, h) => { let x = 0, s = ''; for (const c of text) { if (c === ' ') { x += 48; continue; } s += grid(maps.letters[c], h, x); x += (maps.letters[c][0].length + 1) * 12; } return `<svg viewBox="0 0 ${x - 12} 96" style="height:${h}px;display:block" fill="currentColor">${s}</svg>`; };

// Familias en el orden del tablero. Los packs salen del repositorio.
const FAMILIES = { personas: ['product', 'ux', 'content', 'mobile'], construir: ['frontend', 'backend', 'embedded', 'games'], estructura: ['architecture', 'ai-engineering'], proteger: ['security', 'testing'], operar: ['devops', 'performance'] };
const dir = join(here, '../../packs');
const ls = (d) => readdirSync(d, { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name).sort();
const packs = Object.entries(FAMILIES).flatMap(([family, areas]) => areas.flatMap((area) => ls(join(dir, area)).map((p) => ({ id: `${area}/${p}`, family }))));
if (packs.length !== 64) throw new Error(`El tablero es de 64 y hay ${packs.length} packs`);
writeFileSync(join(here, 'packs.json'), JSON.stringify(packs, null, 1));
const board = (lit, size, color = () => 'currentColor') => {
  for (const id of lit) if (!packs.some((p) => p.id === id)) throw new Error(`No existe ${id}`);
  return `<svg viewBox="0 0 96 96" style="height:${size}px;flex:none;display:block" fill="currentColor">${packs.map((p, n) => { const on = lit.includes(p.id) || lit.length === 0, s = on ? 10.4 : 3.2, o = (12 - s) / 2; return `<rect x="${(n % 8) * 12 + o}" y="${(n >> 3) * 12 + o}" width="${s}" height="${s}"${on ? ` fill="${color(p)}"` : ' opacity=".55"'}/>`; }).join('')}</svg>`;
};
const TASKS = [
  ['Un formulario de pago', ['ux/steve-krug', 'ux/wcag', 'content/ux-writing', 'security/owasp-top-10']],
  ['Una API con Supabase', ['backend/supabase', 'backend/postgres', 'backend/rest', 'security/owasp-api-top-10']],
  ['Una web que va lenta', ['performance/core-web-vitals', 'performance/web-dev', 'frontend/react']],
  ['Un juego para ESP32', ['embedded/esp-idf', 'games/qa', 'games/accessibility', 'ux/don-norman', 'testing/qa-checklists']],
];
const LENS = { product: 'Producto', ux: 'UX', accessibility: 'Accesibilidad', mobile: 'Móvil', copy: 'Textos', frontend: 'Frontend', architecture: 'Arquitectura', security: 'Seguridad', performance: 'Rendimiento', testing: 'Pruebas', personal: 'Tus reglas', release: 'Publicación' };
const VER = { pass: 'PASS', fixes: 'PASS WITH FIXES', blocked: 'BLOCKED', incomplete: 'INCOMPLETE' };
const base = `<style>*{box-sizing:border-box}main{font:500 24px/1.45 'JetBrains Mono';width:1920px;color:#111}h2{font:800 40px/1.2 Inter;margin:0 0 8px}p{margin:0;font:500 24px/1.45 Inter}section{padding:64px 72px}.d{background:#111;color:#fff}.g{display:grid;gap:48px;margin-top:44px}</style>`;

const juego = `${base}<main>
<section class="d"><h2>Cada tarea enciende su dibujo</h2><p>Un tablero, 64 packs. AKOS carga solo los que hacen falta. Ejemplos.</p><div class="g" style="grid-template-columns:repeat(4,1fr)">${TASKS.map(([t, l]) => `<div>${board(l, 380)}<div style="margin-top:28px"><b style="font:700 26px Inter">${t}</b><br><span style="opacity:.75;font-size:21px">${l.map((x) => x.split('/')[1]).join('<br>')}</span></div></div>`).join('')}</div></section>
<section><h2>El veredicto también es un dibujo</h2><div class="g" style="grid-template-columns:repeat(4,1fr)">${Object.entries(VER).map(([k, v]) => `<div>${svg(`veredicto-${k}`, 300)}<div style="margin-top:24px;font-size:28px">${v}</div></div>`).join('')}</div></section>
<section class="d"><h2>Doce lentes, doce iconos</h2><div class="g" style="grid-template-columns:repeat(6,1fr)">${Object.entries(LENS).map(([k, v]) => `<div>${svg(`lente-${k}`, 190)}<div style="display:flex;gap:14px;align-items:center;margin-top:18px;font-size:22px">${svg(`lente-${k}-pequeno`, 24)}${v}</div></div>`).join('')}</div></section>
<section><h2>Un alfabeto propio</h2><p>Para palabras cortas y números grandes. El texto de verdad va en letra normal.</p><div class="g" style="gap:44px">${['ABCDEFGHIJKLM', 'NOPQRSTUVWXYZ', '0123456789'].map((t) => word(t, 104)).join('')}</div></section>
<section class="d" style="display:flex;gap:120px;align-items:center"><div><h2>En la terminal, sin imágenes</h2><p>Son caracteres normales. El logo funciona donde vive AKOS.</p></div><pre style="font:400 30px/1.0 Menlo;margin:0">$ akos review\n\n${readFileSync(join(here, 'terminal.txt'), 'utf8')}\n4 packs de 64\nPASS WITH FIXES</pre></section>
</main>`;

const PALETTES = [
  { name: 'Azul de siempre', origin: 'El azul que ya usas, solo y más grande.', bg: '#0A46FF', on: '#FFFFFF', paper: '#F2F4F7', ink: '#0B1220', main: '#0A46FF', onMain: '#FFFFFF' },
  { name: 'Tablero de torneo', origin: 'El verde y crema de los tableros de ajedrez de competición: también son 64 casillas.', bg: '#1F5C40', on: '#F3E8C8', paper: '#F7F0DA', ink: '#14281E', main: '#1F5C40', onMain: '#F3E8C8' },
  { name: 'Por familias', origin: 'Logo en negro; el color dice de qué va cada pack.', bg: '#141414', on: '#FFFFFF', paper: '#FAF8F3', ink: '#141414', main: '#141414', onMain: '#FFFFFF', fam: { personas: '#FF5A36', construir: '#3D7BFF', estructura: '#FFC21A', proteger: '#19A869', operar: '#F58BC0' } },
];
const NAMES = { personas: 'Personas', construir: 'Construir', estructura: 'Estructura', proteger: 'Proteger', operar: 'Operar' };
const option = (c, i) => {
  const color = c.fam ? (p) => c.fam[p.family] : undefined;
  return `<section style="padding:56px 72px 24px"><h2>${i + 1}. ${c.name}</h2><p>${c.origin}</p><div style="display:grid;grid-template-columns:1160px 1fr;gap:24px;margin-top:28px">
<div style="background:${c.bg};color:${c.on};height:420px;padding:56px;display:flex;justify-content:space-between;align-items:stretch"><div style="display:flex;flex-direction:column;justify-content:space-between">${svg('nombre', 130)}<p style="font:500 30px/1.35 Inter">Tu agente ya programa.<br>AKOS le dice qué mirar.</p></div>${c.fam ? board([], 308, color) : svg('veredicto-pass', 308)}</div>
<div style="background:${c.paper};color:${c.ink};height:420px;padding:44px;display:flex;flex-direction:column;justify-content:space-between"><div style="display:flex;gap:28px;align-items:center"><span style="background:${c.main};color:${c.onMain};padding:22px;border-radius:0">${svg('simbolo', 112)}</span><span style="background:${c.main};color:${c.onMain};padding:8px">${svg('simbolo-pequeno', 32)}</span><span style="color:${c.main}">${svg('simbolo-pequeno', 16)}</span></div><div><span style="display:inline-block;background:${c.main};color:${c.onMain};padding:18px 26px;font-size:24px">Instalar AKOS</span><div style="margin-top:20px;font-size:20px">github.com/ipaud/AKOS</div></div></div>
<div style="background:${c.ink};color:#fff;padding:44px;display:flex;gap:56px;align-items:center;height:400px">${board(TASKS[0][1], 300, color ?? (() => (i === 0 ? '#7FA0FF' : c.on)))}<div><b style="font:700 30px Inter">${TASKS[0][0]}</b><div style="margin-top:18px;line-height:1.7">${TASKS[0][1].map((id) => { const p = packs.find((q) => q.id === id); return `<span style="display:inline-block;width:16px;height:16px;margin-right:16px;background:${color ? color(p) : i === 0 ? '#7FA0FF' : c.on}"></span>${id.split('/')[1]}`; }).join('<br>')}</div></div></div>
<div style="background:${c.paper};color:${c.ink};padding:44px;height:400px;display:flex;flex-direction:column;justify-content:space-between">${c.fam ? `<div style="line-height:1.9">${Object.entries(c.fam).map(([k, v]) => `<div style="display:flex;gap:16px;align-items:center"><span style="width:28px;height:28px;background:${v}"></span>${NAMES[k]}<span style="margin-left:auto">${packs.filter((p) => p.family === k).length}</span></div>`).join('')}</div>` : `<div style="display:flex;gap:28px;color:${c.main}">${['security', 'copy', 'performance'].map((k) => svg(`lente-${k}`, 112)).join('')}</div>`}<div style="display:flex;gap:22px;align-items:center">${svg('veredicto-fixes-pequeno', 52, `color:${c.main}`)}<div>PASS WITH FIXES</div></div></div>
</div></section>`;
};
const colores = `${base}<main style="background:#fff;padding-bottom:40px">${PALETTES.map(option).join('')}</main>`;
await Promise.all([shoot(juego, join(here, 'juego.png'), 1920, 3272), shoot(colores, join(here, 'colores.png'), 1920, 3180)]);
