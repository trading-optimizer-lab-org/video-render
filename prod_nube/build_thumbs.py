"""Builds ALL 9 faceless 1280x720 HTML thumbnails (3 per video: V3, V4, MRF) per packaging.md specs.
- Real clean frames from V3/V4 Flow banks & V3 3D cutaway + crisp dark-slate vector diagrams.
- ZERO AI finishing pass over text, ZERO AI labels on screen (dec-6040b57a35bf).
- Stroke >= 10px, hard drop shadow, >= 48px safe margins, bottom-right 260x110px completely clear.
"""
from __future__ import annotations
import argparse, pathlib

BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 1280px; height: 720px; overflow: hidden; background: #121821; font-family: 'Impact', 'DejaVu Sans', 'Liberation Sans', sans-serif; }
.bg-img { position: absolute; inset: 0; width: 1280px; height: 720px; object-fit: cover; filter: contrast(1.12) saturate(0.92); }
.vig-left { position: absolute; inset: 0; background: linear-gradient(90deg, rgba(10,14,20,0.88) 0%, rgba(10,14,20,0.45) 46%, rgba(10,14,20,0.08) 100%); }
.vig-right { position: absolute; inset: 0; background: linear-gradient(270deg, rgba(10,14,20,0.88) 0%, rgba(10,14,20,0.38) 48%, rgba(10,14,20,0.06) 100%); }
.headline {
  position: absolute;
  font-size: 112px; font-weight: 900; line-height: 0.90; letter-spacing: -0.015em;
  text-transform: uppercase; color: #F4F6F8;
  -webkit-text-stroke: 12px #0B0D10; paint-order: stroke fill;
  text-shadow: 7px 7px 0 #0B0D10, 0 10px 28px rgba(0,0,0,0.75);
}
.amber { color: #F5B700; }
.cyan { color: #38BDF8; }
"""


def html_wrap(body: str) -> str:
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{BASE_CSS}</style></head><body>{body}</body></html>"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    fd = pathlib.Path(args.frames_dir).resolve()
    od = pathlib.Path(args.out_dir)
    od.mkdir(parents=True, exist_ok=True)

    f_h26 = (fd / "H26.png").as_uri()
    f_h21 = (fd / "H21.png").as_uri()
    f_3d = (fd / "v3_eye_level.png").as_uri()
    f_b28 = (fd / "B28.png").as_uri()
    f_b23 = (fd / "B23.png").as_uri()

    thumbs = {
        # --- V3 CONCRETE MIXER ---
        "v3_A_20_tons_solid": html_wrap(f"""
          <img class="bg-img" src="{f_h26}" style="object-position:62% center;"/>
          <div class="vig-left"></div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <path d="M510 190 Q660 220 755 320" fill="none" stroke="#0B0D10" stroke-width="34" stroke-linecap="round"/>
            <path d="M510 190 Q660 220 755 320" fill="none" stroke="#F5B700" stroke-width="20" stroke-linecap="round"/>
            <polygon points="790,355 712,338 762,276" fill="#F5B700" stroke="#0B0D10" stroke-width="7" stroke-linejoin="round"/>
          </svg>
          <div class="headline" style="top:58px;left:54px;">20 TONS<br/><span class="amber">SOLID</span></div>
        """),
        "v3_B_90_min_limit": html_wrap(f"""
          <div style="position:absolute;inset:0;clip-path:polygon(0 0,53% 0,47% 100%,0 100%);">
            <img class="bg-img" src="{f_h21}" style="filter:contrast(1.14) saturate(0.95) brightness(0.92);"/>
          </div>
          <div style="position:absolute;inset:0;clip-path:polygon(53% 0,100% 0,100% 100%,47% 100%);">
            <img class="bg-img" src="{f_h26}" style="filter:contrast(1.18) saturate(0.85) brightness(0.86);"/>
          </div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <line x1="678" y1="0" x2="602" y2="720" stroke="#0B0D10" stroke-width="18"/>
            <line x1="678" y1="0" x2="602" y2="720" stroke="#F5B700" stroke-width="9"/>
          </svg>
          <div class="headline" style="top:52px;left:54px;font-size:104px;">90 MIN<br/><span class="amber">LIMIT</span></div>
        """),
        "v3_C_no_auger_shaft": html_wrap(f"""
          <img class="bg-img" src="{f_3d}" style="object-position:center 55%;filter:contrast(1.15) saturate(1.12);"/>
          <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,14,20,0.72) 0%,rgba(10,14,20,0.08) 45%,rgba(10,14,20,0.22) 100%);"></div>
          <div class="headline" style="top:46px;left:54px;font-size:96px;">NO AUGER <span class="amber">SHAFT</span></div>
        """),
        # --- V4 CONCRETE BOOM PUMP ---
        "v4_A_do_not_hit": html_wrap(f"""
          <img class="bg-img" src="{f_b28}" style="object-position:66% center;"/>
          <div class="vig-left"></div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <path d="M510 175 Q645 205 745 310" fill="none" stroke="#0B0D10" stroke-width="34" stroke-linecap="round"/>
            <path d="M510 175 Q645 205 745 310" fill="none" stroke="#F5B700" stroke-width="20" stroke-linecap="round"/>
            <polygon points="782,348 704,330 754,268" fill="#F5B700" stroke="#0B0D10" stroke-width="7" stroke-linejoin="round"/>
          </svg>
          <div class="headline" style="top:64px;left:54px;font-size:118px;">DO NOT<br/><span class="amber">HIT</span></div>
        """),
        "v4_B_trapped_air": html_wrap(f"""
          <div style="position:absolute;inset:0;background:radial-gradient(circle at 72% 62%,rgba(245,183,0,0.32) 0%,#10161E 62%);"></div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <rect x="40" y="340" width="540" height="230" rx="22" fill="#27313E" stroke="#94A3B8" stroke-width="12"/>
            <rect x="58" y="358" width="504" height="194" rx="14" fill="#6E757C"/>
            <line x1="660" y1="0" x2="620" y2="720" stroke="#F5B700" stroke-width="12"/>
            <rect x="698" y="340" width="542" height="230" rx="22" fill="#27313E" stroke="#F5B700" stroke-width="12"/>
            <rect x="716" y="358" width="335" height="194" rx="14" fill="rgba(245,183,0,0.34)"/>
            <polyline points="734,455 772,380 814,530 856,380 898,530 940,380 982,530 1024,455" fill="none" stroke="#FEF08A" stroke-width="18" stroke-linejoin="round"/>
            <rect x="1052" y="358" width="170" height="194" rx="12" fill="#4B5563" stroke="#EF4444" stroke-width="8"/>
          </svg>
          <div class="headline" style="top:54px;left:54px;font-size:116px;">TRAPPED <span class="amber">AIR</span></div>
        """),
        "v4_C_85_bar_push": html_wrap(f"""
          <img class="bg-img" src="{f_b23}" style="object-position:62% center;filter:contrast(1.16) brightness(0.86);"/>
          <div class="vig-left"></div>
          <div class="headline" style="top:64px;left:54px;font-size:112px;"><span class="amber">85 BAR</span><br/>PUSH</div>
        """),
        # --- MRF RECYCLING PLANT (high-contrast thermal glow + massive hero battery!) ---
        "mrf_A_448_fires": html_wrap("""
          <div style="position:absolute;inset:0;background:radial-gradient(circle at 32% 58%,rgba(239,68,68,0.48) 0%,rgba(245,183,0,0.22) 28%,#0C1118 68%);"></div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <!-- Tilted crushed silver pouch battery HUGE & unmistakable -->
            <g transform="translate(360,440) rotate(-14)">
              <rect x="-235" y="-120" width="470" height="240" rx="28" fill="#CBD5E1" stroke="#F5B700" stroke-width="16"/>
              <rect x="-195" y="-82" width="390" height="164" rx="16" fill="#0F172A"/>
              <circle cx="28" cy="4" r="76" fill="#EF4444" opacity="0.95"/>
              <circle cx="28" cy="4" r="44" fill="#F5B700"/>
              <circle cx="28" cy="4" r="20" fill="#FEF08A"/>
              <polygon points="-28,-48 16,-48 -14,2 30,2 -32,68 -10,16 -44,16" fill="#FEF08A"/>
            </g>
            <!-- Sparks & heat burst -->
            <g fill="#FEF08A"><circle cx="460" cy="240" r="18"/><circle cx="535" cy="295" r="13"/><circle cx="230" cy="260" r="14"/><circle cx="570" cy="195" r="10"/></g>
            <!-- Conveyor rollers silhouette -->
            <rect x="0" y="610" width="1280" height="90" fill="#1E293B" stroke="#475569" stroke-width="8"/>
            <circle cx="140" cy="655" r="26" fill="#334155"/><circle cx="460" cy="655" r="26" fill="#334155"/><circle cx="780" cy="655" r="26" fill="#334155"/>
          </svg>
          <div class="headline" style="top:54px;right:54px;text-align:right;font-size:126px;"><span class="amber">448</span><br/>FIRES</div>
        """),
        "mrf_B_966_reports": html_wrap("""
          <div style="position:absolute;inset:0;background:radial-gradient(circle at 75% 58%,rgba(239,68,68,0.52) 0%,#0E141C 62%);"></div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <!-- Left: cold crisp lithium pouch -->
            <rect x="60" y="255" width="480" height="280" rx="34" fill="#DCE3EC" stroke="#38BDF8" stroke-width="16"/>
            <polygon points="315,295 250,398 308,398 282,495 362,382 302,382" fill="#0F172A"/>
            <line x1="658" y1="0" x2="622" y2="720" stroke="#F5B700" stroke-width="12"/>
            <!-- Right: thermal cutaway bale with intense glowing flames -->
            <rect x="720" y="255" width="480" height="280" rx="26" fill="#5A3D24" stroke="#F59E0B" stroke-width="12"/>
            <path d="M960 220 Q1050 320 1030 430 Q960 510 890 430 Q870 320 960 220 Z" fill="#EF4444"/>
            <path d="M960 295 Q1010 365 995 430 Q960 468 925 430 Q910 365 960 295 Z" fill="#F5B700"/>
            <circle cx="960" cy="408" r="24" fill="#FEF08A"/>
          </svg>
          <div class="headline" style="top:46px;left:54px;font-size:112px;"><span class="amber">966</span> REPORTS</div>
        """),
        "mrf_C_6_machines": html_wrap("""
          <div style="position:absolute;inset:0;background:radial-gradient(circle at 60% 56%,rgba(56,189,248,0.28) 0%,#0E141C 66%);"></div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <rect x="40" y="455" width="660" height="84" rx="42" fill="#334155" stroke="#94A3B8" stroke-width="10"/>
            <circle cx="670" cy="497" r="108" fill="#0F172A" stroke="#F8FAFC" stroke-width="12"/>
            <path d="M670 389 A108 108 0 0 1 778 497 L670 497 Z" fill="#EF4444"/>
            <path d="M670 605 A108 108 0 0 1 562 497 L670 497 Z" fill="#38BDF8"/>
            <path d="M690 390 Q880 120 1110 430" fill="none" stroke="#F5B700" stroke-width="18" stroke-dasharray="28,18"/>
            <circle cx="930" cy="240" r="64" fill="#F5B700" stroke="#0B0D10" stroke-width="10"/>
            <polygon points="160,180 510,180 580,455 90,455" fill="rgba(56,189,248,0.28)"/>
          </svg>
          <div class="headline" style="top:46px;left:54px;font-size:112px;"><span class="cyan">6</span> MACHINES</div>
        """),
    }

    for name, html in thumbs.items():
        (od / f"{name}.html").write_text(html, encoding="utf-8")
    print(f"Generated {len(thumbs)} thumbnail HTML files -> {od}")


if __name__ == "__main__":
    main()