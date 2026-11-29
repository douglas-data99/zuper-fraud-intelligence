// Reconhecimento das telas do site no ar para a gravação (prints em _build/explorar/).
import { chromium } from "../../tools/node_modules/playwright-core/index.mjs";
import { mkdirSync } from "node:fs";
const EXE = `${process.env.LOCALAPPDATA}/ms-playwright/chromium-1243/chrome-win64/chrome.exe`;
const BASE = "https://fraude-analytics.zuperdata.com.br";
const OUT = "_build/explorar";
mkdirSync(OUT, { recursive: true });
const b = await chromium.launch({ executablePath: EXE });
const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, colorScheme: "dark" });
const p = await ctx.newPage();
await p.goto(BASE + "/simulador", { waitUntil: "networkidle" });
await p.waitForTimeout(2500);
const cen = p.getByRole("group", { name: "Cenários reproduzíveis" }).getByRole("button");
console.log("cenarios:", await cen.allInnerTexts());
for (let i = 0; i < await cen.count(); i++) {
  await cen.nth(i).click(); await p.waitForTimeout(1500);
  await p.screenshot({ path: `${OUT}/sim-${i}-form.png` });
  await p.getByRole("button", { name: "Simular sem gravar (what-if)" }).click();
  await p.getByText(/nada foi gravado/i).first().waitFor({ timeout: 15000 });
  await p.waitForTimeout(4000);
  await p.screenshot({ path: `${OUT}/sim-${i}-res.png` });
  await p.screenshot({ path: `${OUT}/sim-${i}-res-full.png`, fullPage: true });
  console.log(i, (await p.locator("main").innerText()).slice(0, 900).replace(/\n+/g, " | "));
  await p.getByRole("button", { name: "Nova compra" }).click(); await p.waitForTimeout(800);
}
for (const r of ["/", "/operacoes", "/decisao", "/lab", "/monitoramento", "/mlops"]) {
  await p.goto(BASE + r, { waitUntil: "networkidle" }); await p.waitForTimeout(2500);
  await p.screenshot({ path: `${OUT}/${r === "/" ? "inicio" : r.slice(1)}.png`, fullPage: true });
}
await b.close();
