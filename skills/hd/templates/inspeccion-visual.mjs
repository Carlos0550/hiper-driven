#!/usr/bin/env node
// Inspección visual de HD: capturas por vista y por ancho, más chequeos mecánicos.
// Uso: node inspeccion-visual.mjs <config.json>
// Requiere el paquete `playwright` y Chromium instalados FUERA del repo (ver hd, Paso 5).
// Salida: <salida>/visual-script.jsonl, <salida>/capturas/*.png y una línea de resumen.
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";

const cfgPath = process.argv[2];
if (!cfgPath) {
  console.error("uso: node inspeccion-visual.mjs <config.json>");
  process.exit(2);
}
const cfg = JSON.parse(fs.readFileSync(cfgPath, "utf8"));
const ANCHOS = cfg.anchos ?? [
  { nombre: "escritorio", width: 1920, height: 1080 },
  { nombre: "notebook", width: 1366, height: 768 },
  { nombre: "movil", width: 390, height: 844, isMobile: true },
];
const MARGEN = cfg.margenMinimo ?? 8;
const MAX_ALTO = cfg.altoMaximoCaptura ?? 3;
const IGNORAR = cfg.ignorar ?? [];
const SALIDA = cfg.salida ?? "reports/visual";
const CAPTURAS = path.join(SALIDA, "capturas");
fs.mkdirSync(CAPTURAS, { recursive: true });

const hallazgos = new Map();
function anotar(vista, ancho, regla, sev, hallazgo, elemento, ruta) {
  const clave = `${vista}|${regla}|${elemento}`;
  const h = hallazgos.get(clave);
  if (h) {
    if (!h.anchos.includes(ancho)) h.anchos.push(ancho);
    return;
  }
  hallazgos.set(clave, {
    sev, origen: "visual-script", regla: `visual: ${regla}`, vista, anchos: [ancho],
    hallazgo, elemento, verificar: `abrir ${ruta} en ${ancho}`,
  });
}

async function ejecutarPasos(page, pasos = []) {
  for (const p of pasos) {
    if (p.click) await page.locator(p.click).first().click();
    if (p.fill) await page.locator(p.fill).first().fill(String(p.valor ?? ""));
    if (p.select) await page.locator(p.select).first().selectOption(String(p.valor ?? ""));
    if (p.press) await page.keyboard.press(p.press);
    if (p.esperar) await page.locator(p.esperar).first().waitFor({ state: "visible", timeout: 10000 });
    if (p.pausa) await page.waitForTimeout(p.pausa);
  }
}

async function iniciarSesion(context) {
  if (!cfg.login) return;
  const page = await context.newPage();
  await page.goto(new URL(cfg.login.url, cfg.baseUrl).href, { waitUntil: "networkidle" });
  await ejecutarPasos(page, cfg.login.pasos);
  await page.close();
}

async function abrir(page, vista) {
  await page.goto(new URL(vista.ruta, cfg.baseUrl).href, { waitUntil: "networkidle" });
  await ejecutarPasos(page, vista.pasos);
  await page.waitForTimeout(vista.pausa ?? 300);
}

async function chequeosDeLaPagina(page, anchoPantalla) {
  return page.evaluate(({ MARGEN, IGNORAR, anchoPantalla }) => {
    const vw = anchoPantalla;
    const ignorado = (el) => IGNORAR.some((s) => { try { return el.closest(s); } catch { return false; } });
    const visible = (el) => {
      const r = el.getBoundingClientRect();
      const st = getComputedStyle(el);
      return r.width > 0 && r.height > 0 && st.visibility !== "hidden" && st.display !== "none" && Number(st.opacity) > 0;
    };
    const describir = (el) => {
      const id = el.id ? `#${el.id}` : "";
      const txt = (el.innerText || el.getAttribute("aria-label") || el.getAttribute("alt") || el.getAttribute("placeholder") || "").trim().replace(/\s+/g, " ").slice(0, 40);
      return `${el.tagName.toLowerCase()}${id}${txt ? ` "${txt}"` : ""}`;
    };
    const tieneTextoPropio = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
    const out = { desborde: null, bordes: [], links: [], imagenes: [], labels: [] };

    const sw = document.documentElement.scrollWidth;
    if (sw > vw + 1) {
      const culpables = [...document.body.querySelectorAll("*")]
        .filter((el) => visible(el) && !ignorado(el) && el.getBoundingClientRect().right > vw + 1)
        .filter((el) => ![...el.children].some((c) => c.getBoundingClientRect().right > vw + 1))
        .slice(0, 3).map(describir);
      out.desborde = { ancho: sw, viewport: vw, culpables };
    }

    const contenido = "a,button,input,select,textarea,label,img,svg,h1,h2,h3,h4,h5,h6,p,li,span,strong,em,small";
    for (const el of document.body.querySelectorAll(contenido)) {
      if (!visible(el) || ignorado(el)) continue;
      if (["span", "strong", "em", "small", "p", "li", "label"].includes(el.tagName.toLowerCase()) && !tieneTextoPropio(el)) continue;
      if (el.closest("a,button") && el.closest("a,button") !== el) continue;
      const r = el.getBoundingClientRect();
      const fullBleed = ["img", "svg"].includes(el.tagName.toLowerCase()) && r.width >= vw - 1;
      if (fullBleed) continue;
      const izq = r.left >= 0 && r.left < MARGEN;
      const der = r.right <= vw && r.right > vw - MARGEN;
      if (izq || der) out.bordes.push(`${describir(el)} a ${izq ? Math.round(r.left) : Math.round(vw - r.right)}px del borde ${izq ? "izquierdo" : "derecho"}`);
    }

    document.querySelectorAll("a").forEach((a, i) => {
      if (!visible(a) || ignorado(a)) return;
      const href = (a.getAttribute("href") ?? "").trim();
      if (href === "" || href === "#" || href.toLowerCase().startsWith("javascript:")) {
        a.setAttribute("data-hd-sospechoso", String(i));
        out.links.push({ indice: String(i), desc: describir(a), href: href || "(sin href)" });
      }
    });

    for (const img of document.querySelectorAll("img")) {
      if (visible(img) && img.complete && img.naturalWidth === 0) out.imagenes.push(describir(img) + ` src=${img.getAttribute("src")}`);
    }

    for (const el of document.querySelectorAll("input,select,textarea")) {
      const tipo = (el.getAttribute("type") || "").toLowerCase();
      if (!visible(el) || ignorado(el) || ["hidden", "submit", "button", "reset", "image"].includes(tipo)) continue;
      const conLabel = (el.id && document.querySelector(`label[for="${CSS.escape(el.id)}"]`)) || el.closest("label") ||
        el.getAttribute("aria-label") || el.getAttribute("aria-labelledby") || el.getAttribute("title");
      if (!conLabel) out.labels.push(describir(el));
    }
    return out;
  }, { MARGEN, IGNORAR, anchoPantalla });
}

async function linkHaceAlgo(page, vista, indice) {
  await abrir(page, vista);
  const sel = `[data-hd-sospechoso="${indice}"]`;
  await page.evaluate(() => {
    document.querySelectorAll("a").forEach((a, i) => {
      const href = (a.getAttribute("href") ?? "").trim();
      if (href === "" || href === "#" || href.toLowerCase().startsWith("javascript:")) a.setAttribute("data-hd-sospechoso", String(i));
    });
  });
  const antes = await page.evaluate(() => ({
    url: location.href.split("#")[0], html: document.body.innerHTML.length,
    dialogos: document.querySelectorAll('[role="dialog"],dialog[open]').length,
  }));
  const popup = page.context().waitForEvent("page", { timeout: 1500 }).then(() => true).catch(() => false);
  try { await page.locator(sel).first().click({ timeout: 3000 }); } catch { return true; }
  const abrioVentana = await popup;
  await page.waitForTimeout(500);
  const despues = await page.evaluate(() => ({
    url: location.href.split("#")[0], html: document.body.innerHTML.length,
    dialogos: document.querySelectorAll('[role="dialog"],dialog[open]').length,
  }));
  return abrioVentana || antes.url !== despues.url || antes.dialogos !== despues.dialogos || Math.abs(antes.html - despues.html) > 20;
}

const browser = await chromium.launch();
let capturas = 0;
try {
  for (const ancho of ANCHOS) {
    const context = await browser.newContext({
      viewport: { width: ancho.width, height: ancho.height },
      isMobile: !!ancho.isMobile, hasTouch: !!ancho.isMobile, deviceScaleFactor: 1,
      storageState: cfg.storageState || undefined,
    });
    await iniciarSesion(context);
    for (const vista of cfg.vistas) {
      const page = await context.newPage();
      const errores = [];
      page.on("console", (m) => { if (m.type() === "error" && !m.text().startsWith("Failed to load resource")) errores.push(m.text().slice(0, 160)); });
      page.on("pageerror", (e) => errores.push(String(e.message).slice(0, 160)));
      page.on("response", (r) => {
        if (r.status() >= 400 && new URL(r.url()).origin === new URL(cfg.baseUrl).origin) errores.push(`${r.status()} ${new URL(r.url()).pathname}`);
      });
      try {
        await abrir(page, vista);
      } catch (e) {
        anotar(vista.nombre, ancho.nombre, "no-abre", "alta", `la vista no se pudo abrir: ${String(e.message).split("\n")[0].slice(0, 160)}`, vista.ruta, vista.ruta);
        await page.close();
        continue;
      }
      const alto = await page.evaluate(() => document.documentElement.scrollHeight);
      await page.screenshot({
        path: path.join(CAPTURAS, `${vista.nombre}-${ancho.nombre}.png`),
        fullPage: alto <= ancho.height * MAX_ALTO,
        clip: alto > ancho.height * MAX_ALTO ? { x: 0, y: 0, width: ancho.width, height: ancho.height * MAX_ALTO } : undefined,
      });
      capturas++;
      const r = await chequeosDeLaPagina(page, ancho.width);
      if (r.desborde) anotar(vista.nombre, ancho.nombre, "desborde", "media",
        `scroll horizontal: el contenido mide ${r.desborde.ancho}px en una pantalla de ${r.desborde.viewport}px`, r.desborde.culpables.join("; ") || "—", vista.ruta);
      for (const b of r.bordes.slice(0, 8)) anotar(vista.nombre, ancho.nombre, "borde", "media", "elemento pegado al borde de la pantalla, sin margen", b, vista.ruta);
      for (const im of r.imagenes) anotar(vista.nombre, ancho.nombre, "imagen-rota", "media", "imagen que no carga", im, vista.ruta);
      for (const l of r.labels) anotar(vista.nombre, ancho.nombre, "label", "baja", "campo sin label ni aria-label", l, vista.ruta);
      for (const e of [...new Set(errores)].slice(0, 5)) anotar(vista.nombre, ancho.nombre, "consola", "media", "error en la consola o pedido fallido al cargar la vista", e, vista.ruta);
      if (ancho === ANCHOS[0]) {
        for (const l of r.links) {
          const hace = await linkHaceAlgo(page, vista, l.indice).catch(() => true);
          if (!hace) anotar(vista.nombre, ancho.nombre, "link-muerto", "media", `link que no lleva a ningún lado (href ${l.href})`, l.desc, vista.ruta);
        }
      }
      await page.close();
    }
    await context.close();
  }
} finally {
  await browser.close();
}

const lista = [...hallazgos.values()];
fs.writeFileSync(path.join(SALIDA, "visual-script.jsonl"), lista.map((h) => JSON.stringify(h)).join("\n") + (lista.length ? "\n" : ""));
const porRegla = {};
for (const h of lista) porRegla[h.regla.replace("visual: ", "")] = (porRegla[h.regla.replace("visual: ", "")] ?? 0) + 1;
const detalle = Object.entries(porRegla).map(([k, v]) => `${k} ${v}`).join(", ") || "ninguno";
console.log(`VISUAL: ${cfg.vistas.length} vistas × ${ANCHOS.length} anchos, ${capturas} capturas, ${lista.length} hallazgos (${detalle}) — ${CAPTURAS}`);
