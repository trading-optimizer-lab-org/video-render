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
          <div style="position:absolute;inset:0;background:#141A22;"></div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <!-- Left: solid wet concrete pipe -->
            <rect x="60" y="340" width="520" height="190" rx="22" fill="#2B3440" stroke="#64748B" stroke-width="10"/>
            <rect x="76" y="356" width="488" height="158" rx="14" fill="#6E757C"/>
            <text x="320" y="452" text-anchor="middle" fill="#121821" font-size="38" font-weight="900" font-family="DejaVu Sans,sans-serif">SOLID SLURRY</text>
            <!-- Divider -->
            <line x1="658" y1="0" x2="622" y2="720" stroke="#F5B700" stroke-width="10"/>
            <!-- Right: compressed air coil + plug -->
            <rect x="700" y="340" width="520" height="190" rx="22" fill="#2B3440" stroke="#F5B700" stroke-width="10"/>
            <rect x="716" y="356" width="330" height="158" rx="14" fill="rgba(245,183,0,0.22)"/>
            <polyline points="736,435 768,376 804,494 840,376 876,494 912,376 948,494 984,376 1018,435" fill="none" stroke="#F5B700" stroke-width="14" stroke-linejoin="round"/>
            <rect x="1046" y="356" width="158" height="158" rx="10" fill="#5B6168"/>
          </svg>
          <div class="headline" style="top:56px;left:54px;font-size:108px;">TRAPPED <span class="amber">AIR</span></div>
        """),
        "v4_C_85_bar_push": html_wrap(f"""
          <img class="bg-img" src="{f_b23}" style="object-position:62% center;filter:contrast(1.16) brightness(0.86);"/>
          <div class="vig-left"></div>
          <div class="headline" style="top:64px;left:54px;font-size:112px;"><span class="amber">85 BAR</span><br/>PUSH</div>
        """),
        # --- MRF RECYCLING PLANT ---
        "mrf_A_448_fires": html_wrap("""
          <div style="position:absolute;inset:0;background:radial-gradient(circle at 30% 62%,rgba(245,183,0,0.22) 0%,#121821 62%);"></div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <!-- Conveyor belt & drums -->
            <rect x="-20" y="470" width="1320" height="110" rx="50" fill="#1E293B" stroke="#4B5B6B" stroke-width="12"/>
            <circle cx="140" cy="525" r="34" fill="#334155"/><circle cx="480" cy="525" r="34" fill="#334155"/><circle cx="820" cy="525" r="34" fill="#334155"/><circle cx="1120" cy="525" r="34" fill="#334155"/>
            <!-- Cardboard stack -->
            <rect x="60" y="340" width="190" height="130" rx="10" fill="#6D4C2F" stroke="#A17042" stroke-width="6"/>
            <rect x="520" y="355" width="210" height="115" rx="10" fill="#5A3D24" stroke="#A17042" stroke-width="6"/>
            <!-- Hero lithium pouch cell sparking -->
            <rect x="295" y="395" width="175" height="82" rx="14" fill="#CBD5E1" stroke="#F5B700" stroke-width="10"/>
            <rect x="330" y="416" width="105" height="40" rx="6" fill="#D9480F"/>
            <g fill="#FEF08A">
              <circle cx="382" cy="340" r="14"/><circle cx="445" cy="312" r="11"/><circle cx="322" cy="318" r="10"/><circle cx="415" cy="268" r="9"/>
            </g>
            <!-- Amber arrow pointing at cell -->
            <path d="M220 140 Q310 190 355 295" fill="none" stroke="#0B0D10" stroke-width="32" stroke-linecap="round"/>
            <path d="M220 140 Q310 190 355 295" fill="none" stroke="#F5B700" stroke-width="18" stroke-linecap="round"/>
            <polygon points="376,342 308,300 374,264" fill="#F5B700" stroke="#0B0D10" stroke-width="7" stroke-linejoin="round"/>
          </svg>
          <div class="headline" style="top:54px;right:54px;text-align:right;font-size:118px;"><span class="amber">448</span><br/>FIRES</div>
        """),
        "mrf_B_966_reports": html_wrap("""
          <div style="position:absolute;inset:0;background:#121821;"></div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <!-- Left: lithium cell -->
            <rect x="90" y="300" width="420" height="220" rx="34" fill="#CBD5E1" stroke="#38BDF8" stroke-width="14"/>
            <rect x="160" y="355" width="280" height="110" rx="14" fill="#1E293B"/>
            <text x="300" y="428" text-anchor="middle" fill="#38BDF8" font-size="54" font-weight="900" font-family="DejaVu Sans,sans-serif">Li-ion</text>
            <!-- Split diagonal -->
            <line x1="658" y1="0" x2="622" y2="720" stroke="#F5B700" stroke-width="10"/>
            <!-- Right: thermal core inside cardboard bale -->
            <rect x="740" y="250" width="440" height="290" rx="22" fill="#5A3D24" stroke="#A17042" stroke-width="10"/>
            <circle cx="960" cy="395" r="108" fill="#D9480F" opacity="0.88"/>
            <circle cx="960" cy="395" r="64" fill="#F5B700"/>
            <circle cx="960" cy="395" r="28" fill="#FEF08A"/>
          </svg>
          <div class="headline" style="top:46px;left:54px;font-size:108px;"><span class="amber">966</span> REPORTS</div>
        """),
        "mrf_C_6_machines": html_wrap("""
          <div style="position:absolute;inset:0;background:#121821;"></div>
          <svg style="position:absolute;inset:0;" viewBox="0 0 1280 720">
            <!-- Eddy current rotor + leaping aluminum can + optical NIR cone -->
            <rect x="60" y="440" width="600" height="72" rx="36" fill="#1E293B" stroke="#4B5B6B" stroke-width="10"/>
            <circle cx="660" cy="476" r="88" fill="#0F172A" stroke="#38BDF8" stroke-width="12"/>
            <path d="M660 388 A88 88 0 0 1 748 476 L660 476 Z" fill="#D9480F"/>
            <path d="M660 564 A88 88 0 0 1 572 476 L660 476 Z" fill="#38BDF8"/>
            <path d="M680 390 Q860 150 1070 430" fill="none" stroke="#F5B700" stroke-width="14" stroke-dasharray="22,16"/>
            <circle cx="910" cy="260" r="46" fill="#F5B700" stroke="#0B0D10" stroke-width="8"/>
            <polygon points="220,160 480,160 550,440 150,440" fill="rgba(56,189,248,0.18)"/>
          </svg>
          <div class="headline" style="top:48px;left:54px;font-size:106px;"><span class="cyan">6</span> MACHINES</div>
        """),
    }

    for name, html in thumbs.items():
        (od / f"{name}.html").write_text(html, encoding="utf-8")
    print(f"Generated {len(thumbs)} thumbnail HTML files -> {od}")


if __name__ == "__main__":
    main()