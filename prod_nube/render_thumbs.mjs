// Render all *.html thumbnails in a directory to 1280x720 PNGs using Playwright.
import fs from "node:fs";
import path from "node:path";
import { chromium } from "playwright";

const inDir = path.resolve(process.argv[2]);
const outDir = path.resolve(process.argv[3]);
fs.mkdirSync(outDir, { recursive: true });

const files = fs.readdirSync(inDir).filter((x) => x.endsWith(".html")).sort();
const browser = await chromium.launch({
  headless: true,
  args: ["--no-sandbox", "--disable-dev-shm-usage", "--enable-unsafe-swiftshader"],
});
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  for (const f of files) {
    await page.goto("file://" + path.join(inDir, f), { waitUntil: "load" });
    await page.evaluate(async () => {
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
    });
    const out = path.join(outDir, f.replace(/\.html$/i, ".png"));
    await page.screenshot({ path: out, type: "png" });
    console.log("THUMB OK:", path.basename(out));
  }
} finally {
  await browser.close();
}
