// Convierte HTML en un PNG con el Chrome instalado. En otro sistema: CHROME=/ruta/a/chrome node laminas.mjs
import { execFile } from 'node:child_process';
import { copyFileSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { promisify } from 'node:util';

export const CHROME = process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
export const run = promisify(execFile);

/** Saves the HTML as a PNG of exactly width x height, or that times scale. */
export async function shoot(html, png, width, height, scale = 1) {
  const work = mkdtempSync(join(tmpdir(), 'lamina-'));
  try {
    const page = join(work, 'page.html'), shot = join(work, 'shot.png');
    writeFileSync(page, `<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box;margin:0}body{width:${width}px;height:${height}px;overflow:hidden;background:#fff;color:#111;font:500 20px/1.35 system-ui}</style>${html}`);
    await run(CHROME, ['--headless', '--hide-scrollbars', `--force-device-scale-factor=${scale}`, '--force-color-profile=srgb', '--allow-file-access-from-files',
      `--user-data-dir=${join(work, 'profile')}`, `--window-size=${width},${height}`, `--screenshot=${shot}`, `file://${page}`], { timeout: 60_000 });
    copyFileSync(shot, png);
  } finally { rmSync(work, { recursive: true, force: true, maxRetries: 5 }); }
}
