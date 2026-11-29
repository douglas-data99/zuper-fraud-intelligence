// Render quadro a quadro (30 fps) do video.html, servido por http local. Uso: node render.mjs [amostra|tudo]
// Grava _build/roteiro.json e _build/eventos.json (para o montar.py) e os quadros em _build/quadros/.
import { chromium } from "../../tools/node_modules/playwright-core/index.mjs";
import { readFileSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join } from "node:path";
const EXE = `${process.env.LOCALAPPDATA}/ms-playwright/chromium-1243/chrome-win64/chrome.exe`;
const RAIZ = join(process.cwd(), "..", "..");   // raiz do projeto: serve video/v2 e frontend/public/logos
const TIPOS = { ".html": "text/html; charset=utf-8", ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".json": "application/json" };
const srv = createServer((q, r) => {
  try { const f = join(RAIZ, decodeURIComponent(q.url.split("?")[0])); const dado = readFileSync(f); r.writeHead(200, { "Content-Type": TIPOS[extname(f)] || "application/octet-stream" }); r.end(dado); }
  catch { r.writeHead(404); r.end(); }
}).listen(8771, "127.0.0.1");
const ler = (f) => JSON.parse(readFileSync(f, "utf8"));
const dados = { duracoes: ler("_build/audio/duracoes.json"), palavras: ler("_build/audio/palavras.json"), legendas: ler("_build/audio/legendas.json"), clips: ler("_build/clips/clips.json") };
const modo = process.argv[2] || "amostra";
const b = await chromium.launch({ executablePath: EXE, args: ["--force-color-profile=srgb"] });
const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
p.on("pageerror", (e) => console.log("ERRO", e.message));
await p.addInitScript((d) => { window.__DADOS__ = d; }, dados);
await p.goto("http://127.0.0.1:8771/video/v2/video.html");
await p.waitForFunction(() => window.pronto === true || window.erro, null, { timeout: 60000 });
const erro = await p.evaluate(() => window.erro); if (erro) { console.log(erro); process.exit(1); }
const rot = await p.evaluate(() => ({ cenas: window.ROTEIRO.cenas, total: window.ROTEIRO.total, falas: window.ROTEIRO.falas }));
writeFileSync("_build/roteiro.json", JSON.stringify(rot, null, 1));
writeFileSync("_build/eventos.json", JSON.stringify(await p.evaluate(() => window.EVENTOS), null, 1));
if (modo === "amostra") {
  rmSync("_build/amostra", { recursive: true, force: true }); mkdirSync("_build/amostra", { recursive: true });
  const ts = process.argv[3] ? process.argv[3].split(",").map(Number) : rot.cenas.flatMap((c) => [c.ini + .6, (c.ini + c.fim) / 2, c.fim - .5]);
  for (const t of ts) { await p.evaluate((x) => window.irPara(x), t); await p.screenshot({ path: `_build/amostra/${t.toFixed(2).padStart(6, "0")}.jpg`, type: "jpeg", quality: 80 }); }
  console.log("amostra ok", ts.length, "quadros, duração", rot.total.toFixed(1));
} else {
  rmSync("_build/quadros", { recursive: true, force: true }); mkdirSync("_build/quadros", { recursive: true });
  const n = Math.ceil(rot.total * 30);
  for (let i = 0; i < n; i++) {
    await p.evaluate((x) => window.irPara(x), i / 30);
    await p.screenshot({ path: `_build/quadros/${String(i).padStart(5, "0")}.jpg`, type: "jpeg", quality: 90 });
    if (i % 600 === 0) console.log("quadro", i, "de", n);
  }
  console.log("render ok", n, "quadros");
}
await b.close(); srv.close();
