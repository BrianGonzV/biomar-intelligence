// Uso: node verificar_mapa_offline.cjs archivo.html ruta-del-navegador
// Requiere Playwright disponible en NODE_PATH; no modifica la red del sistema.
const { chromium } = require("playwright");
const { pathToFileURL } = require("node:url");
const { resolve } = require("node:path");
const { readFileSync } = require("node:fs");

async function main() {
  const [, , archivo, navegador] = process.argv;
  if (!archivo || !navegador) throw new Error("Indica el HTML y el ejecutable del navegador.");
  const browser = await chromium.launch({ executablePath: navegador, headless: true });
  try {
    const context = await browser.newContext({ offline: true, acceptDownloads: true });
    const page = await context.newPage();
    const errores = [];
    page.on("pageerror", (error) => errores.push(error.message));
    page.on("request", (request) => {
      if (/^https?:/i.test(request.url())) errores.push(`Solicitud externa: ${request.url()}`);
    });
    await page.goto(pathToFileURL(resolve(archivo)).href);
    await page.waitForFunction(() => {
      const mapa = document.querySelector(".plotly-graph-div");
      return mapa && mapa._fullLayout && mapa._transitionData?._frames.length >= 2;
    });
    const resultado = await page.evaluate(async () => {
      const mapa = document.querySelector(".plotly-graph-div");
      const cuadros = mapa._transitionData._frames.map((frame) => frame.name);
      const antes = mapa._fullLayout.annotations[0].text;
      await Plotly.animate(mapa, [cuadros[1]], {
        mode: "immediate", frame: { duration: 0, redraw: true }, transition: { duration: 0 },
      });
      return {
        cuadros,
        antes,
        despues: mapa._fullLayout.annotations[0].text,
        puntos: mapa.querySelectorAll(".point").length,
        compartir: !!document.querySelector('[data-title="Share chart..."]'),
      };
    });
    const descarga = page.waitForEvent("download", { timeout: 15000 });
    await page.locator('[data-title="Download plot as a PNG"]').click();
    resultado.png = readFileSync(await (await descarga).path()).subarray(0, 8).toString("hex");
    if (
      errores.length || !resultado.antes.includes(resultado.cuadros[0]) ||
      !resultado.despues.includes(resultado.cuadros[1]) || !resultado.puntos ||
      resultado.compartir || resultado.png !== "89504e470d0a1a0a"
    ) throw new Error(JSON.stringify({ resultado, errores }));
    console.log(JSON.stringify({ resultado, errores }));
  } finally {
    await browser.close();
  }
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
