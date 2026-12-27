// Deterministic 1920x1080 24fps HTML/SVG/Canvas -> H.264 MP4 renderer via Playwright Chromium.
// Pipes lossless PNG frames directly into ffmpeg (zero temp-frame sprawl, crisp vector typography).
// Usage: node render_2d.mjs --html scene.html --out shot.mp4 --dur 12.5 [--fps 24] [--w 1920] [--h 1080]
import { chromium } from "playwright";
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

function parseArgs(argv) {
  const args = { fps: 24, w: 1920, h: 1080 };
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    if (k === "--html") args.html = argv[++i];
    else if (k === "--out") args.out = argv[++i];
    else if (k === "--dur") args.dur = parseFloat(argv[++i]);
    else if (k === "--fps") args.fps = parseInt(argv[++i], 10);
    else if (k === "--w") args.w = parseInt(argv[++i], 10);
    else if (k === "--h") args.h = parseInt(argv[++i], 10);
    else if (k === "--still") args.still = parseFloat(argv[++i]);
  }
  if (!args.html || !args.out || !(args.dur > 0 || args.still >= 0)) {
    throw new Error("Usage: node render_2d.mjs --html <file> --out <mp4|png> --dur <sec>");
  }
  return args;
}

const args = parseArgs(process.argv);
fs.mkdirSync(path.dirname(path.resolve(args.out)), { recursive: true });
const fileUrl = "file://" + path.resolve(args.html);

const browser = await chromium.launch({
  headless: true,
  args: [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-gpu-sandbox",
    "--enable-unsafe-swiftshader",
    "--font-render-hinting=none",
  ],
});

try {
  const context = await browser.newContext({
    viewport: { width: args.w, height: args.h },
    deviceScaleFactor: 1,
  });
  const page = await context.newPage();
  await page.goto(fileUrl, { waitUntil: "load" });
  await page.evaluate(async () => {
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
  });

  if (args.still !== undefined) {
    const dur = args.dur > 0 ? args.dur : 10;
    const t = Math.min(args.still, dur);
    await page.evaluate(([tt, dd]) => {
      if (typeof window.setFrame === "function") window.setFrame(tt, dd, dd > 0 ? tt / dd : 0);
    }, [t, dur]);
    await page.screenshot({ path: args.out, type: "png" });
    console.log(`STILL OK: ${args.out}`);
  } else {
    const totalFrames = Math.max(1, Math.round(args.dur * args.fps));
    const ff = spawn("ffmpeg", [
      "-y", "-v", "error",
      "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", String(args.fps),
      "-i", "-",
      "-vf", "scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p",
      "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
      "-profile:v", "high", "-level", "4.1",
      "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
      "-video_track_timescale", "12288", "-bf", "2", "-g", "48", "-sc_threshold", "0",
      "-pix_fmt", "yuv420p", "-movflags", "+faststart",
      args.out,
    ], { stdio: ["pipe", "inherit", "inherit"] });

    for (let f = 0; f < totalFrames; f++) {
      const t = f / args.fps;
      const p = totalFrames > 1 ? f / (totalFrames - 1) : 1;
      await page.evaluate(([tt, dd, pp]) => {
        if (typeof window.setFrame === "function") window.setFrame(tt, dd, pp);
      }, [t, args.dur, p]);
      const buf = await page.screenshot({ type: "jpeg", quality: 95 });
      if (!ff.stdin.write(buf)) {
        await new Promise((res) => ff.stdin.once("drain", res));
      }
    }
    ff.stdin.end();
    const code = await new Promise((res) => ff.on("close", res));
    if (code !== 0) throw new Error(`ffmpeg exited with code ${code}`);
    console.log(`VIDEO OK: ${args.out} (${totalFrames} frames, ${args.dur.toFixed(2)}s)`);
  }
} finally {
  await browser.close();
}
