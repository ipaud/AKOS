// Una página de normas y la prueba en el README. Ejecutar: node normas.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const { shoot, run, CHROME } = await import('../03-sistema/lamina.mjs');
const here = dirname(fileURLToPath(import.meta.url));
const svg = (f, h, style = '') => readFileSync(join(here, f), 'utf8').replace('<svg ', `<svg style="height:${h}px;display:block;flex:none;${style}" `);
const C = [['Personas', '#FF5A36', 'producto, UX, textos, móvil'], ['Construir', '#3D7BFF', 'frontend, backend, embebidos, juegos'], ['Estructura', '#FFC21A', 'arquitectura, agentes'], ['Proteger', '#19A869', 'seguridad, pruebas'], ['Operar', '#F58BC0', 'devops, rendimiento']];
const html = `<style>*{box-sizing:border-box}@page{size:1600px 1130px;margin:0}main{width:1600px;height:1130px;padding:56px;font:500 19px/1.45 Inter;color:#141414;background:#FAF8F3;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:330px 1fr 1fr;gap:28px;-webkit-print-color-adjust:exact}
h2{font:700 24px/1.2 Inter;margin:0 0 10px}p{margin:0}.k{background:#141414;color:#fff;padding:36px}.b{border:2px solid #141414;padding:24px}.r{display:flex;align-items:center}small{font:500 15px/1.4 'JetBrains Mono'}</style><main>
<div class="k r" style="grid-column:span 2;justify-content:space-between;padding:56px">${svg('svg/akos-blanco.svg', 128)}${svg('svg/tablero.svg', 230)}</div>
<div class="k"><h2>La idea</h2><p>Todo el saber de AKOS cabe en un tablero de 64 casillas, una por pack. Cada tarea enciende solo las suyas.</p><p style="margin-top:14px">Escribe siempre «64 casillas», nunca «8x8»: es otra empresa.</p></div>
<div class="b"><h2>Logo y tamaño</h2><div class="r" style="gap:22px;align-items:end;margin:16px 0">${svg('svg/akos.svg', 64)}</div><div class="r" style="gap:28px;align-items:end;margin:0 0 16px">${svg('svg/akos-pequeno.svg', 32)}${svg('svg/akos-pequeno.svg', 24)}${svg('svg/a-pequena.svg', 16)}</div><p>Desde 64 px de alto, con huecos. Por debajo, macizo. El mínimo es 16 px, en múltiplos de 8. Deja alrededor dos casillas libres.</p></div>
<div class="k"><h2>Color</h2>${C.map(([n, c, t]) => `<div class="r" style="gap:14px;margin-top:9px"><i style="width:26px;height:26px;background:${c}"></i><b style="width:100px;font-weight:600">${n}</b><small>${c}</small><small style="opacity:.8;font-size:12px;flex:1">${t}</small></div>`).join('')}<p style="margin-top:14px;font-size:17px">Solo en los packs y siempre sobre negro. El logo y los veredictos van en negro o blanco.</p></div>
<div class="b"><h2>Letra</h2><p style="font:700 34px/1.2 Inter">Inter para leer</p><p style="font:400 26px/1.6 'JetBrains Mono'">JetBrains Mono: código</p><div style="margin:12px 0">${svg('svg/akos-pequeno.svg', 24)}</div><p>El alfabeto de casillas, solo para palabras cortas y números grandes.</p></div>
<div class="b"><h2>Iconos</h2><div class="r" style="gap:20px;margin:16px 0">${['lente-security', 'lente-copy', 'lente-performance', 'web-Search', 'web-Copy', 'web-Bot'].map((n) => svg(`iconos/${n}.svg`, 48)).join('')}</div><p>Cada uno cabe en 64 casillas, macizo. Se usan a 16, 24, 32 o 48 px para que no queden borrosos.</p></div>
<div class="b"><h2>Veredictos</h2>${[['pass', 'PASS'], ['fixes', 'PASS WITH FIXES'], ['blocked', 'BLOCKED'], ['incomplete', 'INCOMPLETE']].map(([k, t]) => `<div class="r" style="gap:18px;margin-top:10px">${svg(`iconos/veredicto-${k}.svg`, 32)}<small style="font-size:18px">${t}</small></div>`).join('')}<p style="margin-top:14px">El signo va siempre con su palabra.</p></div>
<div class="b"><h2>No hagas esto</h2><p>No redondees ni inclines las casillas.</p><p>No pintes el logo con los cinco colores.</p><p>No pongas los colores sobre fondo claro.</p><p>Rojo, amarillo y verde no quieren decir error, aviso y correcto.</p></div>
</main>`;
const page = join(here, 'normas.html');
writeFileSync(page, `<!doctype html><html lang="es"><meta charset="utf-8"><title>AKOS: normas de marca</title><style>body{margin:0}</style>${html}</html>`);
const readme = (dark) => `<div style="width:900px;padding:32px;background:${dark ? '#0d1117' : '#fff'};color:${dark ? '#f0f6fc' : '#1f2328'};font:400 16px/1.5 system-ui"><div>${svg('svg/cabecera-readme.svg', 261)}</div><h1 style="font-size:32px;border-bottom:1px solid #8884;padding-bottom:10px;margin:24px 0 16px">AKOS — AI Knowledge Operating System</h1><p>AKOS helps a solo developer using Claude Code or Codex turn a plausible code change into an evidence-backed build or review.</p></div>`;
const term = `<div style="width:1800px;background:#1e1e1e;color:#eee;padding:44px;display:flex;gap:120px"><pre style="font:400 24px/1 Menlo;margin:0">${readFileSync(join(here, 'terminal-logo.txt'), 'utf8')}</pre><pre style="font:400 24px/1 Menlo;margin:0">${readFileSync(join(here, 'terminal-tablero.txt'), 'utf8').replace(/\x1b\[38;2;(\d+);(\d+);(\d+)m(.*?)\x1b\[0m/g, '<span style="color:rgb($1,$2,$3)">$4</span>')}</pre></div>`;
await Promise.all([
  shoot(html, join(here, 'normas.png'), 1600, 1130),
  run(CHROME, ['--headless', '--no-pdf-header-footer', `--print-to-pdf=${join(here, 'normas.pdf')}`, `file://${page}`], { timeout: 50000 }),
  shoot(`<div style="display:flex">${readme(false)}${readme(true)}</div>${term}`, join(here, 'prueba-readme-terminal.png'), 1800, 800)]);
