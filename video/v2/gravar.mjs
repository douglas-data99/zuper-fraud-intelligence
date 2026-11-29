// Grava as telas reais do site no ar (screencast do Chrome pelo CDP), com cursor visível.
// Uso: node gravar.mjs [nome...]  → _build/clips/<nome>/bruto/*.jpg + quadros.json (tempo de cada quadro).
// O simulador usa só "Simular sem gravar (what-if)": nenhuma transação é registrada.
import { chromium } from "../../tools/node_modules/playwright-core/index.mjs";
import { mkdirSync, rmSync, writeFileSync } from "node:fs";

const EXE = `${process.env.LOCALAPPDATA}/ms-playwright/chromium-1243/chrome-win64/chrome.exe`;
const BASE = "https://fraude-analytics.zuperdata.com.br";
const W = 1280, H = 800, DSF = 1.5;
const so = process.argv.slice(2);
const espera = (ms) => new Promise((r) => setTimeout(r, ms));

const CURSOR = () => {
  const montar = () => {
    if (document.getElementById("__cursor")) return;
    const st = document.createElement("style");
    st.textContent = `#__cursor{position:fixed;left:0;top:0;width:26px;height:26px;z-index:2147483647;pointer-events:none;transition:none}
      #__cursor svg{width:26px;height:26px;filter:drop-shadow(0 2px 4px rgba(0,0,0,.6))}
      .__ripple{position:fixed;z-index:2147483646;pointer-events:none;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;
        border:3px solid #3DDC97;background:rgba(61,220,151,.30);animation:__r .6s ease-out forwards}
      @keyframes __r{to{transform:scale(3.6);opacity:0}}`;
    document.head.appendChild(st);
    const c = document.createElement("div"); c.id = "__cursor";
    c.innerHTML = '<svg viewBox="0 0 24 24"><path d="M3 2l7.5 19 2.6-7.6L21 10.8z" fill="#fff" stroke="#0A0F16" stroke-width="1.6" stroke-linejoin="round"/></svg>';
    c.style.left = "900px"; c.style.top = "500px";
    document.body.appendChild(c);
    document.addEventListener("mousemove", (e) => { c.style.left = e.clientX + "px"; c.style.top = e.clientY + "px"; }, true);
    document.addEventListener("mousedown", (e) => {
      const r = document.createElement("div"); r.className = "__ripple"; r.style.left = e.clientX + "px"; r.style.top = e.clientY + "px";
      document.body.appendChild(r); setTimeout(() => r.remove(), 700);
    }, true);
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", montar); else montar();
};

const b = await chromium.launch({ executablePath: EXE, args: ["--force-color-profile=srgb"] });

async function gravar(nome, preparar, acoes) {
  if (so.length && !so.includes(nome)) return;
  const dir = `_build/clips/${nome}/bruto`;
  rmSync(`_build/clips/${nome}`, { recursive: true, force: true }); mkdirSync(dir, { recursive: true });
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DSF, colorScheme: "dark" });
  await ctx.addInitScript(CURSOR);
  const p = await ctx.newPage();
  await preparar(p);
  await p.mouse.move(900, 500);
  await espera(400);
  const cdp = await ctx.newCDPSession(p);
  // captura em sequência (o screencast do modo headless ignora o deviceScaleFactor e sai em 1280x800)
  const quadros = []; let n = 0, gravando = true;
  const marcas = {}; const ini = Date.now();
  const marca = (k) => { marcas[k] = +((Date.now() - ini) / 1000).toFixed(3); };
  const laco = (async () => {
    while (gravando) {
      const t = (Date.now() - ini) / 1000;
      const sc = await cdp.send("Runtime.evaluate", { expression: "[scrollX, scrollY]", returnByValue: true }).catch(() => null);
      const [sx, sy] = sc?.result?.value ?? [0, 0];
      const r = await cdp.send("Page.captureScreenshot", { format: "jpeg", quality: 90, optimizeForSpeed: true, clip: { x: sx, y: sy, width: W, height: H, scale: DSF } }).catch(() => null);
      if (!r) continue;
      const arq = `${String(n++).padStart(5, "0")}.jpg`;
      writeFileSync(`${dir}/${arq}`, Buffer.from(r.data, "base64"));
      quadros.push([+t.toFixed(3), arq]);
    }
  })();
  await acoes(p, marca);
  gravando = false; await laco;
  writeFileSync(`_build/clips/${nome}/quadros.json`, JSON.stringify({ quadros, marcas, dur: +((Date.now() - ini) / 1000).toFixed(3) }));
  console.log(nome, quadros.length, "quadros", ((Date.now() - ini) / 1000).toFixed(1), "s", JSON.stringify(marcas));
  await ctx.close();
}

async function mover(p, alvo, passos = 28) {
  const bx = await alvo.boundingBox();
  await p.mouse.move(bx.x + bx.width / 2, bx.y + bx.height / 2, { steps: passos });
  return bx;
}
async function clicar(p, alvo) {
  await mover(p, alvo); await espera(250);
  await p.mouse.down(); await espera(90); await p.mouse.up();
}
async function rolar(p, y, ms = 1400) {
  await p.evaluate(([y, ms]) => new Promise((r) => {
    const y0 = scrollY, t0 = performance.now();
    const f = (t) => { const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      scrollTo(0, y0 + (y - y0) * e); k < 1 ? requestAnimationFrame(f) : r(); };
    requestAnimationFrame(f);
  }), [y, ms]);
}

// 1) Como funciona: a apresentação começa no clique e corre as etapas (1,5 s cada)
await gravar("inicio", async (p) => {
  await p.goto(BASE + "/", { waitUntil: "networkidle" }); await espera(1500);
}, async (p, marca) => {
  await espera(500);
  await clicar(p, p.getByRole("button", { name: "Iniciar apresentação" })); marca("iniciar");
  await p.mouse.move(1150, 760, { steps: 30 });
  await espera(14000);
});

// 2 e 3) simulador: cenário pronto + what-if; o resultado aparece na hora e os bastidores se revelam um a um
async function simulador(nome, cenario, rolarShap) {
  await gravar(nome, async (p) => {
    await p.goto(BASE + "/simulador", { waitUntil: "networkidle" }); await espera(2500);
    await p.getByRole("group", { name: "Cenários reproduzíveis" }).getByRole("button").nth(cenario).click();
    await espera(1500);
    const btn = p.getByRole("button", { name: "Simular sem gravar (what-if)" });
    const y = await btn.evaluate((e) => e.getBoundingClientRect().top + scrollY);
    await p.evaluate((y) => scrollTo(0, y), Math.max(380, y - 700));
    await espera(800);
  }, async (p, marca) => {
    await espera(400);
    await clicar(p, p.getByRole("button", { name: "Simular sem gravar (what-if)" })); marca("clique");
    await p.getByText(/nada foi gravado/i).first().waitFor({ timeout: 15000 }); marca("resposta");
    await p.mouse.move(1180, 120, { steps: 30 });
    await espera(3200);
    if (rolarShap) {
      const sh = p.getByText("Por que esta decisão").first();
      const y = await sh.evaluate((e) => e.getBoundingClientRect().top + scrollY);
      marca("rolar"); await rolar(p, y - 60, 1500); marca("shap");
      await espera(4500);
    } else await espera(1500);
  });
}
await simulador("sim_ok", 0, false);
await simulador("sim_atip", 2, true);

// 4) motor de decisão: arrasta o corte de investigação e o benefício recalcula; depois volta à política congelada
await gravar("decisao", async (p) => {
  await p.goto(BASE + "/decisao", { waitUntil: "networkidle" }); await espera(2500);
  await p.evaluate(() => scrollTo(0, 230)); await espera(600);
}, async (p, marca) => {
  const sl = p.locator('input[type="range"]').nth(1);
  const bx = await sl.boundingBox();
  const cx = await sl.evaluate((e) => { const r = e.getBoundingClientRect(); const k = (e.value - e.min) / (e.max - e.min); return r.left + 8 + k * (r.width - 16); });
  const cy = bx.y + bx.height / 2;
  await p.mouse.move(cx, cy, { steps: 30 }); await espera(300);
  await p.mouse.down(); marca("arrasta");
  await p.mouse.move(bx.x + bx.width - 6, cy, { steps: 60 }); await espera(900);
  await p.mouse.move(bx.x + 20, cy, { steps: 80 }); await espera(900);
  await p.mouse.move(cx, cy, { steps: 40 });
  await p.mouse.up(); marca("solta");
  await espera(600);
  await clicar(p, p.getByRole("button", { name: "Voltar à política congelada" })); marca("volta");
  await espera(1500);
});

// 5) monitoramento: aviso de alarmes, indicadores e o gráfico mês a mês (dezembro em destaque)
await gravar("monitor", async (p) => {
  await p.goto(BASE + "/monitoramento", { waitUntil: "networkidle" }); await espera(3000);
  await p.evaluate(() => scrollTo(0, 280)); await espera(500);
}, async (p, marca) => {
  await espera(2500); marca("rolar");
  const g = p.getByText("Ele continua acertando?").first();
  const y = await g.evaluate((e) => e.getBoundingClientRect().top + scrollY);
  await rolar(p, y - 40, 1800); marca("grafico");
  await p.mouse.move(1180, 560, { steps: 40 });
  await espera(4500);
});

await b.close();
