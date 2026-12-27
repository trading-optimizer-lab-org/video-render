"""Generates ALL 48 bespoke animated dark-slate 1920x1080 HTML/SVG scenes for MRF (Recycling Plant).
Cohesive Mustard / DesignLimits8 / Animagraffs industrial world:
- ZERO Flow dependency, ZERO watermark/stock mismatch risk, ZERO AI labels on screen (dec-6040b57a35bf).
- Tracks the SAME glowing lithium pouch cell across all 6 sorting stations from tipping floor to thermal runaway.
"""
from __future__ import annotations
import pathlib, re

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 1920px; height: 1080px; overflow: hidden; background: #0D1117; color: #F1F5F9; font-family: 'Inter', 'DejaVu Sans', sans-serif; }
.bg { position: absolute; inset: 0; background-image: radial-gradient(circle at 50% 42%, rgba(56,189,248,0.075) 0%, rgba(13,17,23,0) 64%), linear-gradient(rgba(148,163,184,0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.05) 1px, transparent 1px); background-size: 100% 100%, 48px 48px, 48px 48px; }
.vig { position: absolute; inset: 0; box-shadow: inset 0 0 180px rgba(0,0,0,0.72); pointer-events: none; }
.hdr { position: absolute; top: 52px; left: 74px; right: 74px; display: flex; justify-content: space-between; align-items: center; }
.l { display: flex; align-items: center; gap: 18px; }
.bar { width: 8px; height: 54px; border-radius: 4px; background: var(--ac, #F59E0B); }
.eye { font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; font-size: 18px; letter-spacing: .16em; text-transform: uppercase; color: var(--ac, #F59E0B); margin-bottom: 4px; }
.ttl { font-size: 44px; font-weight: 800; letter-spacing: -0.02em; color: #F8FAFC; }
.bdg { font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; font-size: 20px; font-weight: 700; padding: 10px 20px; border-radius: 8px; background: rgba(15,23,42,0.88); border: 2px solid var(--ac, #F59E0B); }
.stage { position: absolute; top: 152px; left: 74px; right: 74px; bottom: 84px; display: flex; align-items: center; justify-content: center; }
.panel { background: rgba(15,23,42,0.86); border: 1.5px solid rgba(148,163,184,0.22); border-radius: 18px; padding: 34px; box-shadow: 0 24px 60px rgba(0,0,0,0.45); }
.ftr { position: absolute; bottom: 30px; left: 74px; right: 74px; display: flex; justify-content: space-between; align-items: center; font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; font-size: 20px; color: rgba(203,213,225,0.82); letter-spacing: .06em; }
.pg { width: 240px; height: 4px; background: rgba(148,163,184,0.18); border-radius: 2px; overflow: hidden; }
.pg > div { height: 100%; background: var(--ac, #F59E0B); width: 0%; }
"""


def page(eye: str, title: str, badge: str, accent: str, body: str, js: str, src: str) -> str:
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>:root{{--ac:{accent};}}{CSS}</style></head>
<body><div class="bg"></div>
<div class="hdr" id="hdr"><div class="l"><div class="bar"></div><div><div class="eye">{eye}</div><div class="ttl">{title}</div></div></div><div class="bdg">{badge}</div></div>
<div class="stage">{body}</div>
<div class="ftr"><span>{src}</span><div class="pg"><div id="pb"></div></div></div>
<div class="vig"></div>
<script>
function easeOut(x){{return 1-Math.pow(1-Math.min(1,Math.max(0,x)),3);}}
function clamp(x,a,b){{return Math.min(b,Math.max(a,x));}}
window.setFrame=function(t,dur,p){{
  document.getElementById('pb').style.width=(clamp(p,0,1)*100).toFixed(2)+'%';
  const h=easeOut(t/0.35); const hdr=document.getElementById('hdr');
  hdr.style.opacity=h.toFixed(3); hdr.style.transform='translateY('+((1-h)*10).toFixed(1)+'px)';
  const bg=document.querySelector('.bg');
  if(bg)bg.style.backgroundPosition='0px 0px, '+(t*14).toFixed(1)+'px '+(t*8).toFixed(1)+'px, '+(t*14).toFixed(1)+'px '+(t*8).toFixed(1)+'px';
  const stg=document.querySelector('.stage');
  if(stg){{const sc=1.0+clamp(p,0,1)*0.072;stg.style.transform='scale('+sc.toFixed(4)+')';stg.style.transformOrigin='50% 50%';}}
  {js}
}};
window.setFrame(0,10,0);
</script></body></html>"""


def svg_conveyor_cell(eye: str, title: str, badge: str, accent: str, sublabel: str, sparks: bool = True, crosshair: bool = False, src: str = "OPEN MACHINERY · MRF CUTAWAY") -> str:
    sp = """<g id="sparks" fill="#FEF08A">
      <circle cx="885" cy="330" r="6"/><circle cx="920" cy="312" r="5"/><circle cx="855" cy="306" r="4"/>
      <circle cx="940" cy="334" r="5"/><circle cx="870" cy="340" r="4"/>
    </g>""" if sparks else ""
    ch = """<g id="xhair" stroke="#EF4444" stroke-width="5" fill="none">
      <circle cx="860" cy="348" r="82" stroke-dasharray="14,10"/>
      <line x1="752" y1="348" x2="968" y2="348"/><line x1="860" y1="240" x2="860" y2="456"/>
      <rect x="655" y="168" width="410" height="48" rx="10" fill="#0D1117" fill-opacity="0.94" stroke="#EF4444" stroke-width="3"/>
      <text x="860" y="200" text-anchor="middle" fill="#FEE2E2" font-size="24" font-family="JetBrains Mono, monospace" font-weight="800" stroke="none">THERMAL SPIKE DETECTED</text>
    </g>""" if crosshair else ""
    return page(eye, title, badge, accent, f"""
    <svg viewBox="0 0 1720 720" width="1720" height="720">
      <!-- Belt frame -->
      <rect x="80" y="400" width="1560" height="72" rx="36" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/>
      <g id="rollers" fill="#334155" stroke="#64748B" stroke-width="3">
        <circle cx="130" cy="436" r="24"/><circle cx="430" cy="436" r="24"/><circle cx="730" cy="436" r="24"/>
        <circle cx="1030" cy="436" r="24"/><circle cx="1330" cy="436" r="24"/><circle cx="1590" cy="436" r="24"/>
      </g>
      <!-- Mixed waste + dry cardboard -->
      <g id="stream">
        <rect x="260" y="328" width="160" height="72" rx="6" fill="#92400E" stroke="#D97706" stroke-width="3"/>
        <rect x="520" y="344" width="96" height="56" rx="10" fill="#38BDF8" fill-opacity="0.45" stroke="#38BDF8" stroke-width="3"/>
        <rect x="650" y="316" width="130" height="84" rx="6" fill="#78350F" stroke="#D97706" stroke-width="3"/>
        <rect x="970" y="330" width="145" height="70" rx="6" fill="#92400E" stroke="#D97706" stroke-width="3"/>
        <rect x="1200" y="348" width="76" height="52" rx="8" fill="#64748B" stroke="#CBD5E1" stroke-width="3"/>
        <!-- Crushed silver lithium pouch cell -->
        <g id="cell">
          <rect x="820" y="326" width="84" height="44" rx="8" fill="#CBD5E1" stroke="#EF4444" stroke-width="5"/>
          <rect x="836" y="338" width="52" height="20" rx="4" fill="#EF4444"/>
        </g>
      </g>
      {sp}{ch}
      <text x="860" y="575" text-anchor="middle" fill="#E2E8F0" font-size="30" font-weight="800">{sublabel}</text>
    </svg>""", f"""
    const shift = {'0' if crosshair else 'Math.sin(t*1.2)*26'};
    document.getElementById('stream').setAttribute('transform', 'translate('+shift.toFixed(1)+',0)');
    {'const sc = 0.65+0.45*Math.sin(t*9); document.getElementById("sparks").setAttribute("opacity", sc.toFixed(2)); document.getElementById("sparks").setAttribute("transform","translate(0,"+((-Math.abs(Math.sin(t*6))*14).toFixed(1))+")");' if sparks else ''}
    {'const xr = 0.78+0.22*Math.sin(t*5); document.getElementById("xhair").setAttribute("opacity", xr.toFixed(2));' if crosshair else ''}
    """, src)


def svg_station_summary(idx: int, sec: int, title: str, bullets: list[str], accent: str = "#38BDF8") -> str:
    dots = []
    for k in range(1, 7):
        col = "#F59E0B" if k < idx else (accent if k == idx else "#334155")
        dots.append(f'<circle cx="{220 + (k-1)*240}" cy="110" r="28" fill="{col}" stroke="#F8FAFC" stroke-width="3"/>'
                    f'<text x="{220 + (k-1)*240}" y="119" text-anchor="middle" fill="#0D1117" font-size="24" font-weight="800">{k}</text>')
    blist = "".join(f"<li style='margin:24px 0;font-size:34px;line-height:1.35;color:#F1F5F9;font-weight:600;'>• {b}</li>" for b in bullets)
    return page(f"GAUNTLET PROGRESS · 00:{sec:02d}", title, f"STATION {idx} / 6", accent,
                f"""<div style="width:100%;max-width:1620px;">
                  <svg viewBox="0 0 1620 200" width="100%">
                    <line x1="220" y1="110" x2="1420" y2="110" stroke="#334155" stroke-width="10"/>
                    <line id="progline" x1="220" y1="110" x2="{220 + (idx-1)*240}" y2="110" stroke="{accent}" stroke-width="10"/>
                    {''.join(dots)}
                  </svg>
                  <div class="panel" style="margin-top:28px;border-left:10px solid {accent};">
                    <ul style="list-style:none;">{blist}</ul>
                  </div>
                </div>""",
                "document.querySelector('.panel').style.opacity = easeOut(t/0.45).toFixed(3);",
                f"60-SECOND SORTING GAUNTLET · ELAPSED 00:{sec:02d}")


def build_all_shots() -> dict[str, str]:
    S = {}
    # 01 Hook cell
    S["01"] = svg_conveyor_cell("THE STOWAWAY · 00:00", "One Hidden Lithium Cell on the Belt", "00:00", "#EF4444", "CRUSHED POUCH CELL · DRY CARDBOARD · ZERO ALARM YET", sparks=True)
    # 02 Tipping floor
    S["02"] = page("TIPPING FLOOR", "Every Curbside Bag Lands on One Concrete Floor", "MIXED LOAD", "#F59E0B",
        """<svg viewBox="0 0 1720 700" width="1720" height="700">
          <rect x="80" y="540" width="1560" height="80" fill="#1E293B" stroke="#475569" stroke-width="4"/>
          <path d="M180 220 L540 160 L580 420 L210 420 Z" fill="#1E293B" stroke="#38BDF8" stroke-width="5"/>
          <path d="M580 420 L840 310 L960 540 L520 540 Z" fill="#475569" fill-opacity="0.7" stroke="#94A3B8" stroke-width="3"/>
          <g id="bags">
            <circle cx="710" cy="470" r="36" fill="#38BDF8" fill-opacity="0.55"/>
            <rect x="780" y="468" width="90" height="68" rx="8" fill="#92400E" stroke="#F59E0B" stroke-width="3"/>
            <circle cx="880" cy="500" r="30" fill="#64748B"/>
            <rect x="742" y="492" width="54" height="30" rx="5" fill="#EF4444" stroke="#FEF08A" stroke-width="4"/>
          </g>
          <text x="1220" y="340" text-anchor="middle" fill="#F8FAFC" font-size="38" font-weight="800">100+ TONS / SHIFT</text>
          <text x="1220" y="395" text-anchor="middle" fill="#94A3B8" font-size="26">Bags, glass, cans, paper — and hidden batteries</text>
        </svg>""",
        "const dy = Math.sin(t*1.6)*14; document.getElementById('bags').setAttribute('transform', 'translate(0,'+dy.toFixed(1)+')');",
        "OPEN MACHINERY · TIPPING FLOOR SCHEMATIC")
    # 03 Vape / pouch cell
    S["03"] = page("SMALL OBJECT · HIGH ENERGY", "Disposable Vape & Flat Lithium Pouch Cell", "ENERGY DENSE", "#EF4444",
        """<div style="display:flex;gap:48px;width:100%;max-width:1580px;">
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;text-align:center;">
            <svg viewBox="0 0 500 320" width="100%"><rect x="205" y="40" width="90" height="240" rx="18" fill="#1E293B" stroke="#EF4444" stroke-width="5"/><rect x="220" y="75" width="60" height="170" rx="8" fill="#CBD5E1"/><rect x="230" y="100" width="40" height="120" rx="6" fill="#EF4444"/></svg>
            <div style="font-size:32px;font-weight:800;margin-top:12px;">DISPOSABLE VAPE</div>
            <div style="font-size:28px;font-weight:700;color:#FCA5A5;margin-top:12px;">&gt;1 BILLION tossed / year</div>
          </div>
          <div class="panel" style="flex:1;border-top:8px solid #F59E0B;text-align:center;">
            <svg viewBox="0 0 500 320" width="100%"><rect x="115" y="110" width="270" height="110" rx="14" fill="#CBD5E1" stroke="#F59E0B" stroke-width="6"/><rect x="145" y="135" width="210" height="60" rx="6" fill="#0F172A"/><text x="250" y="175" text-anchor="middle" fill="#F59E0B" font-size="26" font-family="JetBrains Mono, monospace" font-weight="800">Li-ion POUCH</text></svg>
            <div style="font-size:32px;font-weight:800;margin-top:12px;">FLAT POUCH CELL</div>
            <div style="font-size:22px;color:#FDE68A;margin-top:8px;">Mimics cardboard on every belt</div>
          </div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((el,i)=>{const q=easeOut((t-i*0.3)/0.5);el.style.opacity=q.toFixed(2);});",
        "SOURCE: FIRE ROVER / RESOURCE RECYCLING")
    # 04 Stopwatch 60s
    S["04"] = page("RACE OVERVIEW", "Six Machines in Roughly Sixty Seconds", "00:00 → 01:00", "#38BDF8",
        """<div style="display:flex;align-items:center;gap:80px;width:100%;max-width:1600px;">
          <div class="panel" style="width:420px;height:420px;display:flex;align-items:center;justify-content:center;border-radius:50%;border:10px solid #38BDF8;">
            <div id="sw" style="font-family:JetBrains Mono,monospace;font-size:108px;font-weight:800;color:#F8FAFC;">00:00</div>
          </div>
          <div class="panel" style="flex:1;font-size:28px;line-height:1.75;color:#E2E8F0;">
            <div><strong style="color:#F59E0B;">01</strong> · Metering Drum &amp; Bag Opener</div>
            <div><strong style="color:#F59E0B;">02</strong> · Rotating Trommel Screen</div>
            <div><strong style="color:#F59E0B;">03</strong> · Star Screen / Ballistic Separator</div>
            <div><strong style="color:#38BDF8;">04</strong> · Cross-Belt Magnet (Steel)</div>
            <div><strong style="color:#38BDF8;">05</strong> · Eddy Current Rotor (Aluminum)</div>
            <div><strong style="color:#EF4444;">06</strong> · NIR Optical Sorter &amp; Baler</div>
          </div>
        </div>""",
        "const sec=Math.min(60,Math.floor(easeOut(t/(dur*0.85))*60));document.getElementById('sw').textContent=sec>=60?'01:00':'00:'+String(sec).padStart(2,'0');",
        "OPEN MACHINERY · MRF 6-STATION GAUNTLET")
    # 05 Arlington Heights callback
    S["05"] = page("ARLINGTON HEIGHTS, IL · DEC 6, 2024", "Where One Suspected Cell Triggered a Blast", "NOT PROVEN", "#EF4444",
        """<div class="panel" style="width:1480px;border-left:10px solid #EF4444;">
          <div style="font-family:JetBrains Mono,monospace;color:#F59E0B;font-size:24px;font-weight:700;margin-bottom:18px;">FIRE CHIEF: "VERY HIGH SUSPICION" OF LITHIUM</div>
          <div style="font-size:48px;font-weight:800;margin-bottom:24px;">Refuse Truck CNG Blast After Cargo Fire</div>
          <div style="font-size:30px;color:#CBD5E1;line-height:1.5;">Cause was never conclusively proven. Now ask: what happens when a battery survives the truck and enters the recycling plant?</div>
        </div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.4).toFixed(3);",
        "SOURCE: ARS TECHNICA (FEB 20, 2025) · DAILY HERALD")
    # 06 EPA 966 / 228
    S["06"] = page("U.S. EPA REPORT 530-R-26-007", "Battery Fires Across Waste & Recycling (2013–2024)", "OFFICIAL DATA", "#F59E0B",
        """<div style="display:flex;gap:52px;width:100%;max-width:1620px;">
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;text-align:center;">
            <div id="n1" style="font-family:JetBrains Mono,monospace;font-size:132px;font-weight:800;color:#EF4444;">966</div>
            <div style="font-size:30px;color:#E2E8F0;">known or likely lithium fires</div>
          </div>
          <div class="panel" style="flex:1;border-top:8px solid #38BDF8;text-align:center;">
            <div id="n2" style="font-family:JetBrains Mono,monospace;font-size:132px;font-weight:800;color:#38BDF8;">228</div>
            <div style="font-size:30px;color:#E2E8F0;">facilities, trucks &amp; transfer stations</div>
          </div>
        </div>""",
        "const q=easeOut(t/(dur*0.6));document.getElementById('n1').textContent=Math.round(966*q);document.getElementById('n2').textContent=Math.round(228*q);",
        "SOURCE: U.S. EPA 530-R-26-007 (2026 UPDATE)")
    # 07 Survival path
    S["07"] = page("HYPOTHESIS", "If One Cell Survives the Truck Drop", "TRACKING CELL", "#F59E0B",
        """<svg viewBox="0 0 1720 660" width="1720" height="660">
          <path d="M120 330 L420 330 L640 200 L960 200 L1180 430 L1580 430" fill="none" stroke="#334155" stroke-width="18" stroke-linecap="round"/>
          <path id="trace" d="M120 330 L420 330 L640 200 L960 200 L1180 430 L1580 430" fill="none" stroke="#F59E0B" stroke-width="10" stroke-dasharray="1900" stroke-dashoffset="1900"/>
          <circle id="dot" cx="120" cy="330" r="24" fill="#EF4444" stroke="#FEF08A" stroke-width="6"/>
          <text x="860" y="575" text-anchor="middle" fill="#F8FAFC" font-size="30" font-weight="800">ONE PULSING DOT -> SIX HIGH-SPEED MACHINES</text>
        </svg>""",
        """const u=easeOut(t/(dur*0.85));document.getElementById('trace').setAttribute('stroke-dashoffset',(1900*(1-u)).toFixed(1));
        const pts=[[120,330],[420,330],[640,200],[960,200],[1180,430],[1580,430]];
        const s=u*(pts.length-1);const i=Math.min(pts.length-2,Math.floor(s));const f=s-i;
        document.getElementById('dot').setAttribute('cx',pts[i][0]+(pts[i+1][0]-pts[i][0])*f);
        document.getElementById('dot').setAttribute('cy',pts[i][1]+(pts[i+1][1]-pts[i][1])*f);""",
        "OPEN MACHINERY · PLANT FLOW TRACE")
    # 08 Fire Rover 430 -> 448
    S["08"] = page("NORTH AMERICA · FIRE ROVER", "Record 448 Reported Waste Fires in 2025", "430 -> 448", "#EF4444",
        """<div style="display:flex;gap:80px;align-items:flex-end;height:520px;width:100%;max-width:1280px;justify-content:center;">
          <div style="text-align:center;width:300px;">
            <div style="font-family:JetBrains Mono,monospace;font-size:64px;font-weight:800;color:#F59E0B;">430</div>
            <div id="b24" style="width:100%;height:0px;background:#F59E0B;border-radius:14px 14px 0 0;margin-top:16px;"></div>
            <div style="font-size:30px;font-weight:700;margin-top:18px;">2024</div>
          </div>
          <div style="text-align:center;width:300px;">
            <div style="font-family:JetBrains Mono,monospace;font-size:64px;font-weight:800;color:#EF4444;">448</div>
            <div id="b25" style="width:100%;height:0px;background:#EF4444;border-radius:14px 14px 0 0;margin-top:16px;"></div>
            <div style="font-size:30px;font-weight:700;margin-top:18px;">2025 RECORD</div>
          </div>
        </div>""",
        "const q=easeOut(t/(dur*0.65));document.getElementById('b24').style.height=(q*345).toFixed(1)+'px';document.getElementById('b25').style.height=(q*360).toFixed(1)+'px';",
        "SOURCE: FIRE ROVER / RESOURCE RECYCLING (US & CANADA)")
    # 09 Damages $2.5B+
    S["09"] = page("FINANCIAL IMPACT", "Over $2.5 Billion in Reported Damage", "~50% AT MRFs", "#EF4444",
        """<div class="panel" style="width:1460px;text-align:center;border-top:8px solid #EF4444;">
          <div style="font-family:JetBrains Mono,monospace;font-size:128px;font-weight:800;color:#F8FAFC;">$2.5B+</div>
          <div style="font-size:34px;color:#FCA5A5;margin-top:18px;">MRFs and transfer stations account for roughly half of all fires</div>
        </div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.45).toFixed(3);",
        "SOURCE: FIRE ROVER / RESOURCE RECYCLING")
    # 10 Full 6-station blueprint
    S["10"] = page("PLANT BLUEPRINT", "Six Stations. One Conveyor River.", "FULL MAP", "#38BDF8",
        """<svg viewBox="0 0 1720 620" width="1720" height="620">
          <line x1="120" y1="310" x2="1600" y2="310" stroke="#38BDF8" stroke-width="10"/>
          <g font-family="Inter, sans-serif" font-weight="800" text-anchor="middle">
            <rect x="100" y="210" width="210" height="200" rx="16" fill="#1E293B" stroke="#F59E0B" stroke-width="4"/><text x="205" y="295" fill="#F59E0B" font-size="24">1. FEEDER</text><text x="205" y="335" fill="#CBD5E1" font-size="20">Bag Opener</text>
            <rect x="360" y="210" width="210" height="200" rx="16" fill="#1E293B" stroke="#F59E0B" stroke-width="4"/><text x="465" y="295" fill="#F59E0B" font-size="24">2. TROMMEL</text><text x="465" y="335" fill="#CBD5E1" font-size="20">Size Split</text>
            <rect x="620" y="210" width="210" height="200" rx="16" fill="#1E293B" stroke="#F59E0B" stroke-width="4"/><text x="725" y="295" fill="#F59E0B" font-size="24">3. 2D / 3D</text><text x="725" y="335" fill="#CBD5E1" font-size="20">Star/Ballistic</text>
            <rect x="880" y="210" width="210" height="200" rx="16" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/><text x="985" y="295" fill="#38BDF8" font-size="24">4. MAGNET</text><text x="985" y="335" fill="#CBD5E1" font-size="20">Steel Cans</text>
            <rect x="1140" y="210" width="210" height="200" rx="16" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/><text x="1245" y="295" fill="#38BDF8" font-size="24">5. EDDY</text><text x="1245" y="335" fill="#CBD5E1" font-size="20">Aluminum</text>
            <rect x="1400" y="210" width="220" height="200" rx="16" fill="#1E293B" stroke="#EF4444" stroke-width="4"/><text x="1510" y="295" fill="#EF4444" font-size="24">6. NIR+BALER</text><text x="1510" y="335" fill="#CBD5E1" font-size="20">Optical + Ram</text>
          </g>
        </svg>""",
        "document.querySelector('svg').style.opacity=easeOut(t/0.45).toFixed(3);",
        "OPEN MACHINERY · DRY PAPER & PLASTIC NEXT TO STEEL BLADES")
    # 11 Beighton teaser
    S["11"] = page("SHEFFIELD, UK · JAN 2025", "One Battery Shut Beighton MRF for 10 Months", "VEOLIA MRF", "#EF4444",
        """<div class="panel" style="width:1460px;border-left:10px solid #EF4444;">
          <div style="font-family:JetBrains Mono,monospace;font-size:24px;color:#EF4444;font-weight:700;">JAN 2025 -> REOPENED NOV 2025</div>
          <div style="font-size:56px;font-weight:800;margin:20px 0;">Veolia Beighton Materials Recovery Facility</div>
          <div style="font-size:28px;color:#CBD5E1;">Paper and cardboard recycling diverted across Sheffield while the plant was rebuilt with remote thermal fire suppression.</div>
        </div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.4).toFixed(3);",
        "SOURCE: LETSRECYCLE.COM (2025)")
    # 12 Race start gate
    S["12"] = svg_conveyor_cell("START THE CLOCK · 00:00", "One Load Enters the Gauntlet", "00:00", "#F59E0B", "WATCH WHERE THE BATTERY HIDES", sparks=False)
    # 13 Tipping loader (bespoke distinct scene)
    S["13"] = page("SECOND 00:00 · TIPPING FLOOR", "Wheel Loader Feeds Tangled Bags Into the Pit", "TIPPING FLOOR", "#F59E0B",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="80" y="480" width="1560" height="24" fill="#334155"/>
          <rect x="1080" y="480" width="480" height="120" rx="8" fill="#0F172A" stroke="#38BDF8" stroke-width="5"/>
          <g id="loader">
            <rect x="280" y="340" width="240" height="110" rx="16" fill="#F59E0B"/>
            <rect x="310" y="260" width="110" height="80" rx="10" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/>
            <circle cx="330" cy="450" r="46" fill="#0F172A" stroke="#64748B" stroke-width="10"/>
            <circle cx="480" cy="450" r="46" fill="#0F172A" stroke="#64748B" stroke-width="10"/>
            <line x1="510" y1="360" x2="650" y2="395" stroke="#F59E0B" stroke-width="20" stroke-linecap="round"/>
            <path d="M640 340 L740 430 L620 440 Z" fill="#94A3B8"/>
          </g>
          <g id="pile">
            <circle cx="800" cy="445" r="34" fill="#78350F"/><rect x="830" y="405" width="76" height="65" rx="8" fill="#92400E"/>
            <circle cx="920" cy="440" r="30" fill="#38BDF8" fill-opacity="0.6"/><rect x="945" y="425" width="60" height="32" rx="6" fill="#EF4444" stroke="#FEF08A" stroke-width="4"/>
          </g>
          <text x="860" y="645" text-anchor="middle" fill="#E2E8F0" font-size="30" font-weight="800">STEADY FEED PREVENTS JAMS ON THE FIRST INCLINE BELT</text>
        </svg>""",
        "const push=easeOut(t/(dur*0.75))*170;document.getElementById('loader').setAttribute('transform','translate('+push.toFixed(1)+',0)');document.getElementById('pile').setAttribute('transform','translate('+push.toFixed(1)+',0)');",
        "STATION 0: CONCRETE TIPPING FLOOR &amp; RECEIVING PIT")
    # 14 Feeder drum cutaway
    S["14"] = page("STATION 1 · METERING DRUM", "Open Plastic Bags Without Shattering Glass", "NO SHREDDER", "#F59E0B",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="140" y="240" width="1440" height="220" rx="22" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/>
          <g id="drum" transform="translate(860,350)">
            <circle r="165" fill="#0F172A" stroke="#F59E0B" stroke-width="10" stroke-dasharray="48,20"/>
            <rect x="-18" y="-190" width="36" height="44" rx="8" fill="#F59E0B"/>
            <rect x="-18" y="146" width="36" height="44" rx="8" fill="#F59E0B"/>
            <rect x="-190" y="-18" width="44" height="36" rx="8" fill="#F59E0B"/>
            <rect x="146" y="-18" width="44" height="36" rx="8" fill="#F59E0B"/>
          </g>
          <text x="860" y="610" text-anchor="middle" fill="#E2E8F0" font-size="30" font-weight="800">SLOW BLUNT TEETH TEAR FILM · RIGID GLASS ROLLS CLEAR</text>
        </svg>""",
        "document.getElementById('drum').setAttribute('transform','translate(860,350) rotate('+(t*28).toFixed(1)+')');",
        "STATION 1: METERING DRUM & BAG OPENER")
    # 15 Bag opener teeth close-up (blunt hooks mounted on horizontal rotating shaft!)
    S["15"] = page("STATION 1 · CLOSE-UP", "Blunt Hooks Tear Plastic Bags — Glass Rolls Clear", "GENTLE TEETH", "#38BDF8",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="120" y="440" width="1480" height="46" rx="22" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/>
          <rect x="120" y="180" width="1480" height="58" rx="16" fill="#334155" stroke="#94A3B8" stroke-width="5"/>
          <rect x="90" y="160" width="54" height="98" rx="10" fill="#0F172A" stroke="#64748B" stroke-width="5"/>
          <rect x="1576" y="160" width="54" height="98" rx="10" fill="#0F172A" stroke="#64748B" stroke-width="5"/>
          <g id="hooks" fill="#F59E0B" stroke="#FEF08A" stroke-width="3">
            <path d="M405 236 L465 236 L472 360 Q435 390 398 360 Z"/>
            <path d="M830 236 L890 236 L897 360 Q860 390 823 360 Z"/>
            <path d="M1255 236 L1315 236 L1322 360 Q1285 390 1248 360 Z"/>
          </g>
          <g id="bag" transform="translate(0,0)">
            <ellipse cx="640" cy="382" rx="95" ry="52" fill="rgba(226,232,240,0.24)" stroke="#E2E8F0" stroke-width="4" stroke-dasharray="14,8"/>
            <circle cx="640" cy="386" r="32" fill="#38BDF8" fill-opacity="0.78" stroke="#E2E8F0" stroke-width="3"/>
          </g>
          <text x="860" y="595" text-anchor="middle" fill="#7DD3FC" font-size="30" font-weight="800">MOUNTED BLUNT HOOKS TEAR FILM · CONVEYOR BELTS STAY INTACT</text>
        </svg>""",
        "const dy=Math.sin(t*3.2)*18;document.getElementById('hooks').setAttribute('transform','translate(0,'+dy.toFixed(1)+')');document.getElementById('bag').setAttribute('transform','translate('+((t*130)%720).toFixed(1)+',0)');",
        "STATION 1: BLUNT HOOK BAG OPENER DETAIL")
    # 16 Cell inside cereal box
    S["16"] = page("THE HIDEAWAY · STATION 1", "A Flat Cell Wedged Inside a Cereal Box", "UNSEEN", "#EF4444",
        """<svg viewBox="0 0 1680 680" width="1680" height="680">
          <rect x="520" y="130" width="640" height="420" rx="18" fill="#78350F" stroke="#F59E0B" stroke-width="6"/>
          <rect id="boxlid" x="520" y="130" width="640" height="420" rx="18" fill="#92400E" fill-opacity="0.88" stroke="#F59E0B" stroke-width="4"/>
          <rect x="740" y="290" width="200" height="96" rx="12" fill="#CBD5E1" stroke="#EF4444" stroke-width="6"/>
          <text x="840" y="348" text-anchor="middle" fill="#0D1117" font-size="28" font-family="JetBrains Mono, monospace" font-weight="800">Li-ion CELL</text>
          <text x="840" y="620" text-anchor="middle" fill="#FCA5A5" font-size="30" font-weight="800">GENTLE ON GLASS = GENTLE ON THE STOWAWAY</text>
        </svg>""",
        "const o=0.18+0.68*(0.5+0.5*Math.sin(t*1.8));document.getElementById('boxlid').setAttribute('fill-opacity',o.toFixed(2));",
        "OVER 1 BILLION DISPOSABLE VAPES TOSSED PER YEAR")
    # 17 Summary S1
    S["17"] = svg_station_summary(1, 10, "Station 1 Complete — Bags Opened", ["Blunt metering teeth saved rigid glass bottles", "Flat battery stayed cushioned inside folded cardboard", "Next: sizing mixed waste inside a spinning barrel"])
    # 18..21 Trommel (4 distinct views: tilted drum, cross-section tumble, screen hole zoom, fork decision)
    S["18"] = page("STATION 2 · ROTATING TROMMEL", "The Giant Tilted Steel Sieve", "STATION 2 · TROMMEL", "#F59E0B",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <g transform="rotate(6 860 330)">
            <rect x="210" y="170" width="1300" height="290" rx="145" fill="#1E293B" stroke="#38BDF8" stroke-width="8"/>
            <g id="ribs" stroke="#475569" stroke-width="5">
              <line x1="450" y1="175" x2="450" y2="455"/><line x1="680" y1="175" x2="680" y2="455"/>
              <line x1="910" y1="175" x2="910" y2="455"/><line x1="1140" y1="175" x2="1140" y2="455"/>
            </g>
            <g id="flowitems">
              <rect x="330" y="340" width="110" height="58" rx="6" fill="#92400E" stroke="#F59E0B" stroke-width="3"/>
              <circle cx="560" cy="365" r="24" fill="#38BDF8"/>
              <rect x="760" y="352" width="76" height="40" rx="8" fill="#EF4444" stroke="#FEF08A" stroke-width="4"/>
            </g>
          </g>
          <text x="150" y="310" fill="#7DD3FC" font-size="24" font-family="JetBrains Mono, monospace" font-weight="800">IN →</text>
          <text x="1540" y="425" fill="#FDE68A" font-size="24" font-family="JetBrains Mono, monospace" font-weight="800">OUT →</text>
          <text x="860" y="615" text-anchor="middle" fill="#E2E8F0" font-size="30" font-weight="800">GENTLE 5°–8° TILT + SLOW SPIN = GRAVITY-FED SORTING</text>
        </svg>""",
        "document.getElementById('flowitems').setAttribute('transform','translate('+((t*140)%620).toFixed(1)+','+(Math.sin(t*5)*10).toFixed(1)+')');",
        "STATION 2: TILTED PERFORATED STEEL DRUM")
    S["19"] = page("STATION 2 · END CROSS-SECTION", "Tumbling Physics Inside the Trommel", "LIFT & DROP", "#F59E0B",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <g id="ring" transform="translate(860,330)">
            <circle r="215" fill="#0F172A" stroke="#38BDF8" stroke-width="10" stroke-dasharray="46,18"/>
            <rect x="-12" y="-210" width="24" height="42" rx="4" fill="#F59E0B"/>
            <rect x="-12" y="168" width="24" height="42" rx="4" fill="#F59E0B"/>
            <rect x="-210" y="-12" width="42" height="24" rx="4" fill="#F59E0B"/>
            <rect x="168" y="-12" width="42" height="24" rx="4" fill="#F59E0B"/>
          </g>
          <g id="tumble">
            <rect x="755" y="435" width="70" height="36" rx="8" fill="#EF4444" stroke="#FEF08A" stroke-width="4"/>
            <circle cx="870" cy="455" r="24" fill="#38BDF8"/>
            <circle cx="940" cy="472" r="14" fill="#CBD5E1"/>
            <rect x="810" y="395" width="90" height="42" rx="6" fill="#92400E" stroke="#F59E0B" stroke-width="3"/>
          </g>
          <text x="860" y="620" text-anchor="middle" fill="#FDE68A" font-size="30" font-weight="800">LIFTER FLIGHTS CARRY WASTE UP · GRAVITY CASCADES IT FREE</text>
        </svg>""",
        """document.getElementById('ring').setAttribute('transform','translate(860,330) rotate('+(t*52).toFixed(1)+')');
        const lift=Math.sin(t*3.2)*38;document.getElementById('tumble').setAttribute('transform','translate('+(-Math.abs(Math.sin(t*3.2))*45).toFixed(1)+','+(-Math.abs(lift)).toFixed(1)+')');""",
        "STATION 2: CROSS-SECTION LIFTER FLIGHT ACTION")
    S["20"] = page("STATION 2 · SCREEN WALL ZOOM", "Small Fines Drop — Big Cans Slide Forward", "SIZE SEPARATION", "#38BDF8",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="140" y="310" width="260" height="44" rx="8" fill="#334155" stroke="#38BDF8" stroke-width="4"/>
          <rect x="520" y="310" width="240" height="44" rx="8" fill="#334155" stroke="#38BDF8" stroke-width="4"/>
          <rect x="880" y="310" width="240" height="44" rx="8" fill="#334155" stroke="#38BDF8" stroke-width="4"/>
          <rect x="1240" y="310" width="340" height="44" rx="8" fill="#334155" stroke="#38BDF8" stroke-width="4"/>
          <text x="460" y="395" text-anchor="middle" fill="#7DD3FC" font-size="22" font-family="JetBrains Mono, monospace" font-weight="800">~2 IN</text>
          <text x="820" y="395" text-anchor="middle" fill="#7DD3FC" font-size="22" font-family="JetBrains Mono, monospace" font-weight="800">~2 IN</text>
          <text x="1180" y="395" text-anchor="middle" fill="#7DD3FC" font-size="22" font-family="JetBrains Mono, monospace" font-weight="800">~2 IN</text>
          <g id="fines" fill="#94A3B8">
            <circle cx="460" cy="430" r="16"/><circle cx="820" cy="465" r="14"/><circle cx="1180" cy="445" r="18"/>
          </g>
          <g id="bigcan">
            <rect x="240" y="210" width="160" height="96" rx="14" fill="#F59E0B" stroke="#FEF08A" stroke-width="5"/>
            <text x="320" y="268" text-anchor="middle" fill="#0D1117" font-size="24" font-weight="800">CAN</text>
          </g>
          <text x="860" y="610" text-anchor="middle" fill="#E2E8F0" font-size="30" font-weight="800">CAPS &amp; SHARDS FALL THROUGH · CONTAINERS BRIDGE THE HOLES</text>
        </svg>""",
        """const drop=(t*160)%190;document.getElementById('fines').setAttribute('transform','translate(0,'+drop.toFixed(1)+')');
        document.getElementById('bigcan').setAttribute('transform','translate('+((t*180)%1080).toFixed(1)+',0)');""",
        "STATION 2: 2-INCH PERFORATION SEPARATION")
    S["21"] = page("STATION 2 · THE FORK", "A Fork of Pure Luck for the Battery", "SLIP OR RIDE", "#EF4444",
        """<div style="display:flex;gap:46px;width:100%;max-width:1620px;align-items:stretch;">
          <div class="panel" style="flex:1;border-top:8px solid #38BDF8;">
            <div style="font-family:JetBrains Mono,monospace;font-size:24px;color:#38BDF8;font-weight:800;">PATH A · LOOSE CELL</div>
            <div style="font-size:38px;font-weight:800;margin:20px 0;">Falls into Glass Fines</div>
            <div style="font-size:26px;color:#CBD5E1;">Bare vape cell fits right through a 2-inch hole into the fines pile.</div>
          </div>
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;">
            <div style="font-family:JetBrains Mono,monospace;font-size:24px;color:#EF4444;font-weight:800;">PATH B · CUSHIONED IN BOX</div>
            <div style="font-size:38px;font-weight:800;margin:20px 0;">Rides Straight Ahead</div>
            <div style="font-size:26px;color:#FECACA;">Wedged inside cardboard, it bridges every perforation onto Station 3.</div>
          </div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.18)/0.35).toFixed(2));",
        "STATION 2: SIZE-ONLY BLIND SPOT")
    S["22"] = svg_station_summary(2, 22, "Station 2 Complete — Fines Knocked Out", ["Small caps and glass shards dropped through trommel holes", "Large bottles, steel cans, and cardboard move forward", "Next: splitting flat 2D paper from rolling 3D containers"])
    # 23..25 Star screen & Ballistic separator
    S["23"] = page("STATION 3 · STAR SCREENS", "Flat Paper Climbs Uphill — Round Bottles Roll Back", "2D vs 3D SPLIT", "#F59E0B",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <g transform="rotate(-14 860 350)">
            <line x1="200" y1="360" x2="1520" y2="360" stroke="#38BDF8" stroke-width="10"/>
            <g id="stars" fill="#F59E0B">
              <circle cx="320" cy="360" r="34"/><circle cx="520" cy="360" r="34"/><circle cx="720" cy="360" r="34"/>
              <circle cx="920" cy="360" r="34"/><circle cx="1120" cy="360" r="34"/><circle cx="1320" cy="360" r="34"/>
            </g>
            <rect id="paper" x="450" y="295" width="180" height="22" rx="4" fill="#E2E8F0"/>
            <circle id="bottle" cx="1060" cy="295" r="34" fill="#38BDF8"/>
          </g>
          <text x="860" y="610" text-anchor="middle" fill="#E2E8F0" font-size="30" font-weight="800">PURE GEOMETRY: 2D SHEETS UP ↑ · 3D CONTAINERS DOWN ↓</text>
        </svg>""",
        """const u=(t*0.35)%1;document.getElementById('paper').setAttribute('x',(320+u*980).toFixed(1));
        document.getElementById('bottle').setAttribute('cx',(1280-u*960).toFixed(1));""",
        "STATION 3: RUBBER STAR DISC SEPARATION")
    # 24 Ballistic separator (bespoke distinct scene)
    S["24"] = page("STATION 3 · BALLISTIC SEPARATOR", "Oscillating Steel Paddles Split 2D From 3D", "OSCILLATION", "#38BDF8",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <g transform="rotate(-11 860 360)">
            <g id="paddles" fill="#1E293B" stroke="#38BDF8" stroke-width="4">
              <rect x="200" y="340" width="220" height="44" rx="8"/><rect x="460" y="340" width="220" height="44" rx="8"/>
              <rect x="720" y="340" width="220" height="44" rx="8"/><rect x="980" y="340" width="220" height="44" rx="8"/>
              <rect x="1240" y="340" width="220" height="44" rx="8"/>
            </g>
            <rect id="flat" x="620" y="290" width="160" height="18" rx="4" fill="#F59E0B"/>
            <circle id="can3d" cx="980" cy="285" r="34" fill="#38BDF8"/>
          </g>
          <text x="860" y="610" text-anchor="middle" fill="#E2E8F0" font-size="30" font-weight="800">FLAT PAPER WALKS UP ↑ · RIGID CANS BOUNCE DOWN ↓</text>
        </svg>""",
        """const dy=Math.sin(t*7.5)*14;document.getElementById('paddles').setAttribute('transform','translate(0,'+dy.toFixed(1)+')');
        const u=(t*0.35)%1;document.getElementById('flat').setAttribute('x',(320+u*980).toFixed(1));
        document.getElementById('can3d').setAttribute('cx',(1260-u*960).toFixed(1));document.getElementById('can3d').setAttribute('cy',(280-Math.abs(Math.sin(t*5))*36).toFixed(1));""",
        "STATION 3: OSCILLATING BALLISTIC PADDLE DECK")
    S["25"] = page("THE 2D TRAP · STATION 3", "A Flat Pouch Cell Acts Just Like Cardboard", "MISCLASSIFIED", "#EF4444",
        """<div style="display:flex;gap:48px;width:100%;max-width:1620px;">
          <div class="panel" style="flex:1;border-top:8px solid #38BDF8;text-align:center;">
            <div style="font-size:32px;font-weight:800;color:#38BDF8;">ROUND ALUMINUM CAN</div>
            <div style="font-size:26px;color:#CBD5E1;margin-top:26px;">Rolls &amp; bounces DOWN → container lane</div>
          </div>
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;text-align:center;">
            <div style="font-size:32px;font-weight:800;color:#EF4444;">FLAT LITHIUM POUCH</div>
            <div style="font-size:26px;color:#FECACA;margin-top:26px;">Walks UP ↑ straight toward cardboard baler!</div>
          </div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.3)/0.5).toFixed(2));",
        "STATION 3: BALLISTIC SEPARATOR FAILURE MODE")
    S["26"] = svg_station_summary(3, 34, "Station 3 Complete — River Splits in Two", ["Dry flat paper & cardboard head toward hydraulic baler", "3D cans, jugs, and bottles drop onto the metal line", "Next: pulling steel cans straight up with zero contact"])
    # 27..29 Cross-belt magnet (3 distinct action views!)
    S["27"] = page("STATION 4 · CROSS-BELT MAGNET", "Cross-Belt Magnet Hangs Above the Stream", "OVERVIEW", "#38BDF8",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="580" y="80" width="560" height="105" rx="22" fill="#0F172A" stroke="#38BDF8" stroke-width="6"/>
          <rect x="610" y="102" width="500" height="62" rx="12" fill="#1E293B" stroke="#7DD3FC" stroke-width="3" stroke-dasharray="18,12"/>
          <text x="860" y="143" text-anchor="middle" fill="#38BDF8" font-size="28" font-weight="800">CROSS-BELT MAGNET</text>
          <path d="M860 185 L860 440" stroke="#38BDF8" stroke-width="4" stroke-dasharray="10,12" opacity="0.65"/>
          <rect x="120" y="450" width="1480" height="58" rx="28" fill="#1E293B" stroke="#64748B" stroke-width="4"/>
          <g id="parade">
            <rect x="300" y="370" width="62" height="80" rx="6" fill="#94A3B8" stroke="#38BDF8" stroke-width="5"/>
            <rect x="560" y="370" width="58" height="80" rx="10" fill="#F59E0B" stroke="#FEF08A" stroke-width="4"/>
            <rect x="820" y="398" width="84" height="46" rx="8" fill="#EF4444" stroke="#FEF08A" stroke-width="4"/>
          </g>
          <text x="860" y="595" text-anchor="middle" fill="#E2E8F0" font-size="30" font-weight="800">PERPENDICULAR BELT CARRIES CAPTURED STEEL SIDEWAYS</text>
        </svg>""",
        "document.getElementById('parade').setAttribute('transform','translate('+((t*145)%620).toFixed(1)+',0)');",
        "STATION 4: OVERHEAD MAGNET ARCHITECTURE")
    S["28"] = page("STATION 4 · FERROMAGNETIC LIFT", "Ferromagnetic Steel Snaps Straight Upward", "ZERO CONTACT", "#38BDF8",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="640" y="85" width="440" height="92" rx="16" fill="#1E293B" stroke="#38BDF8" stroke-width="7"/>
          <text x="860" y="142" text-anchor="middle" fill="#7DD3FC" font-size="28" font-weight="800">MAGNETIC POLE</text>
          <g id="mfield" fill="none" stroke="#38BDF8" stroke-width="4" opacity="0.6">
            <path d="M740 180 Q760 295 820 350"/><path d="M980 180 Q960 295 900 350"/>
            <path d="M860 180 L860 350"/>
          </g>
          <rect x="120" y="455" width="1480" height="58" rx="28" fill="#1E293B" stroke="#64748B" stroke-width="4"/>
          <g id="snapsteel">
            <rect x="815" y="365" width="90" height="90" rx="8" fill="#94A3B8" stroke="#38BDF8" stroke-width="6"/>
            <text x="860" y="420" text-anchor="middle" fill="#0D1117" font-size="22" font-weight="800">STEEL</text>
          </g>
          <text x="860" y="595" text-anchor="middle" fill="#7DD3FC" font-size="30" font-weight="800">IRON TIN CANS JUMP OFF THE BELT → SIDE CHUTE</text>
        </svg>""",
        """const u=easeOut((t%2.4)/0.95);const y=-u*186;
        document.getElementById('snapsteel').setAttribute('transform','translate(0,'+y.toFixed(1)+')');
        document.getElementById('mfield').setAttribute('opacity',(0.35+0.65*u).toFixed(2));""",
        "STATION 4: FERROMAGNETIC EXTRACTION")
    S["29"] = page("STATION 4 · NON-FERROUS MISS", "Aluminum Soda Cans Don't Budge a Millimeter", "IGNORED", "#F59E0B",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="640" y="85" width="440" height="92" rx="16" fill="#1E293B" stroke="#64748B" stroke-width="6"/>
          <text x="860" y="142" text-anchor="middle" fill="#94A3B8" font-size="28" font-weight="800">ZERO PULL ON ALUM</text>
          <rect x="120" y="450" width="1480" height="58" rx="28" fill="#1E293B" stroke="#64748B" stroke-width="4"/>
          <g id="passline">
            <rect x="300" y="365" width="84" height="85" rx="12" fill="#F59E0B" stroke="#FEF08A" stroke-width="5"/>
            <text x="342" y="418" text-anchor="middle" fill="#0D1117" font-size="22" font-weight="800">AL</text>
            <rect x="520" y="396" width="96" height="52" rx="8" fill="#EF4444" stroke="#FEF08A" stroke-width="5"/>
            <text x="568" y="430" text-anchor="middle" fill="#FEF08A" font-size="18" font-weight="800">Li-ion</text>
          </g>
          <text x="860" y="595" text-anchor="middle" fill="#FDE68A" font-size="30" font-weight="800">ALUMINUM &amp; LITHIUM CELLS ROLL RIGHT UNDER UNTOUCHED</text>
        </svg>""",
        "document.getElementById('passline').setAttribute('transform','translate('+((t*240)%1040).toFixed(1)+',0)');",
        "STATION 4: WHY ALUMINUM REQUIRES EDDY CURRENTS")
    S["30"] = page("PHYSICS WALL · 00:42", "How Do You Throw Aluminum With No Magnet?", "NON-FERROUS", "#F59E0B",
        """<div class="panel" style="width:1460px;text-align:center;border-top:8px solid #F59E0B;">
          <div style="font-size:58px;font-weight:800;margin-bottom:24px;">Aluminum + Plastic + Battery Still Mixed</div>
          <div style="font-size:30px;color:#CBD5E1;">Standard magnets won't touch aluminum. Engineers use electricity induced inside the can itself.</div>
        </div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.45).toFixed(3);",
        "STATION 5 PREVIEW: EDDY CURRENT PHYSICS")
    # 31..34 Eddy current separator (4 distinct views!)
    S["31"] = page("STATION 5 · INSIDE THE PULLEY", "High-Speed Alternating Magnet Rotor Inside Pulley", "3,000+ RPM", "#38BDF8",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <circle cx="860" cy="340" r="210" fill="#1E293B" stroke="#64748B" stroke-width="10"/>
          <g id="edrotor" transform="translate(860,340)">
            <path d="M0 -175 A175 175 0 0 1 175 0 L0 0 Z" fill="#EF4444"/>
            <path d="M175 0 A175 175 0 0 1 0 175 L0 0 Z" fill="#38BDF8"/>
            <path d="M0 175 A175 175 0 0 1 -175 0 L0 0 Z" fill="#EF4444"/>
            <path d="M-175 0 A175 175 0 0 1 0 -175 L0 0 Z" fill="#38BDF8"/>
            <circle r="44" fill="#0F172A" stroke="#F8FAFC" stroke-width="6"/>
            <text x="68" y="-56" text-anchor="middle" fill="#FEF08A" font-size="30" font-weight="800">N</text>
            <text x="68" y="80" text-anchor="middle" fill="#0D1117" font-size="30" font-weight="800">S</text>
            <text x="-68" y="80" text-anchor="middle" fill="#FEF08A" font-size="30" font-weight="800">N</text>
            <text x="-68" y="-56" text-anchor="middle" fill="#0D1117" font-size="30" font-weight="800">S</text>
          </g>
          <text x="860" y="625" text-anchor="middle" fill="#7DD3FC" font-size="30" font-weight="800">ALTERNATING N–S POLES SPIN FAR FASTER THAN THE BELT</text>
        </svg>""",
        "document.getElementById('edrotor').setAttribute('transform','translate(860,340) rotate('+(t*360).toFixed(1)+')');",
        "STATION 5: RARE-EARTH ROTOR CUTAWAY")
    S["32"] = page("STATION 5 · MAGNETIC REPULSION", "Eddy Currents Make Aluminum Physically Leap", "INDUCED FIELD", "#F59E0B",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="100" y="360" width="760" height="64" rx="32" fill="#1E293B" stroke="#64748B" stroke-width="4"/>
          <g id="rotor2" transform="translate(860,392)">
            <circle r="86" fill="#0F172A" stroke="#38BDF8" stroke-width="6"/>
            <path d="M0 -86 A86 86 0 0 1 86 0 L0 0 Z" fill="#EF4444"/><path d="M0 86 A86 86 0 0 1 -86 0 L0 0 Z" fill="#38BDF8"/>
          </g>
          <path d="M900 320 Q1160 80 1480 490" fill="none" stroke="#F59E0B" stroke-width="6" stroke-dasharray="14,10"/>
          <line x1="1150" y1="360" x2="1150" y2="610" stroke="#94A3B8" stroke-width="10"/>
          <circle id="acan2" cx="920" cy="300" r="34" fill="#F59E0B" stroke="#FEF08A" stroke-width="5"/>
          <text x="1390" y="595" text-anchor="middle" fill="#FDE68A" font-size="28" font-weight="800">ALUMINUM FLIES OVER →</text>
        </svg>""",
        """document.getElementById('rotor2').setAttribute('transform','translate(860,392) rotate('+(t*480).toFixed(1)+')');
        const u=(t*0.62)%1;const ax=900+u*580;const ay=(1-u)*(1-u)*320+2*(1-u)*u*80+u*u*490;
        document.getElementById('acan2').setAttribute('cx',ax.toFixed(1));document.getElementById('acan2').setAttribute('cy',ay.toFixed(1));""",
        "STATION 5: LORENTZ REPULSION ARC")
    S["33"] = page("STATION 5 · GRAVITY DROP", "No Hook. No Arm. Plastic Drops Straight Down.", "NON-CONDUCTIVE", "#38BDF8",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="140" y="320" width="700" height="60" rx="30" fill="#1E293B" stroke="#64748B" stroke-width="4"/>
          <circle cx="840" cy="350" r="76" fill="#0F172A" stroke="#64748B" stroke-width="5"/>
          <line x1="1170" y1="340" x2="1170" y2="600" stroke="#94A3B8" stroke-width="10"/>
          <path d="M900 320 Q985 330 1010 560" fill="none" stroke="#38BDF8" stroke-width="6" stroke-dasharray="12,10"/>
          <rect id="pdrop" x="880" y="290" width="66" height="44" rx="10" fill="#38BDF8" stroke="#F8FAFC" stroke-width="4"/>
          <text x="1000" y="618" text-anchor="middle" fill="#7DD3FC" font-size="28" font-weight="800">PLASTIC &amp; GLASS FALL SHORT</text>
        </svg>""",
        """const u=(t*0.62)%1;const px=900+u*110;const py=290+u*u*265;
        document.getElementById('pdrop').setAttribute('x',px.toFixed(1));document.getElementById('pdrop').setAttribute('y',py.toFixed(1));""",
        "STATION 5: SPLIT-CHUTE GRAVITY SEPARATION")
    S["34"] = page("STATION 5 · BLIND SPOT", "How a Wrapped Battery Dodges the Leap", "INSULATED", "#EF4444",
        """<div style="display:flex;gap:48px;width:100%;max-width:1620px;align-items:stretch;">
          <div class="panel" style="flex:1;border-top:8px solid #F59E0B;text-align:center;">
            <div style="font-family:JetBrains Mono,monospace;font-size:24px;color:#F59E0B;font-weight:800;">BARE ALUMINUM CAN</div>
            <div style="font-size:48px;font-weight:800;margin:24px 0;color:#FEF08A;">THICK CONDUCTOR</div>
            <div style="font-size:26px;color:#CBD5E1;">Strong eddy loop kicks the can over the divider chute.</div>
          </div>
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;text-align:center;">
            <div style="font-family:JetBrains Mono,monospace;font-size:24px;color:#EF4444;font-weight:800;">POUCH / PLASTIC VAPE</div>
            <div style="font-size:48px;font-weight:800;margin:24px 0;color:#FCA5A5;">TOO WEAK / TINY</div>
            <div style="font-size:26px;color:#FECACA;">Barely reacts to the rotor — drops straight into the plastic stream.</div>
          </div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.18)/0.35).toFixed(2));",
        "STATION 5: WHY SMALL LITHIUM CELLS DROP WITH PLASTIC")
    # 35..38 NIR optical sorter (4 distinct action views!)
    S["35"] = page("STATION 6 · HIGH-SPEED FEED", "Single-File Bottles Race Into the Optical Hood", "3 m/s BELT", "#38BDF8",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="100" y="420" width="1520" height="58" rx="28" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/>
          <rect x="1060" y="130" width="480" height="290" rx="20" fill="#0F172A" stroke="#38BDF8" stroke-width="6"/>
          <text x="1300" y="290" text-anchor="middle" fill="#7DD3FC" font-size="34" font-weight="800">NIR HOOD</text>
          <g id="race">
            <rect x="160" y="346" width="84" height="74" rx="12" fill="#38BDF8" stroke="#F8FAFC" stroke-width="4"/>
            <rect x="420" y="352" width="76" height="68" rx="10" fill="#F59E0B" stroke="#FEF08A" stroke-width="4"/>
            <rect x="690" y="368" width="90" height="52" rx="10" fill="#09090B" stroke="#EF4444" stroke-width="4"/>
          </g>
          <text x="860" y="595" text-anchor="middle" fill="#E2E8F0" font-size="30" font-weight="800">ACCELERATOR BELT SPACES BOTTLES FOR MILLISECOND SCANS</text>
        </svg>""",
        "document.getElementById('race').setAttribute('transform','translate('+((t*270)%720).toFixed(1)+',0)');",
        "STATION 6: ACCELERATOR BELT ALIGNMENT")
    S["36"] = page("STATION 6 · SPECTROSCOPY", "Near-Infrared Light Reads Each Plastic Fingerprint", "WAVELENGTH ID", "#38BDF8",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="580" y="55" width="560" height="90" rx="16" fill="#1E293B" stroke="#38BDF8" stroke-width="5"/>
          <text x="860" y="110" text-anchor="middle" fill="#7DD3FC" font-size="28" font-weight="800">NIR SENSOR ARRAY</text>
          <polygon points="700,145 1020,145 1130,350 590,350" fill="rgba(56,189,248,0.22)"/>
          <rect x="760" y="295" width="200" height="60" rx="12" fill="#38BDF8" stroke="#F8FAFC" stroke-width="4"/>
          <rect x="180" y="420" width="1360" height="170" rx="18" fill="#0F172A" stroke="#334155" stroke-width="4"/>
          <text x="230" y="468" fill="#94A3B8" font-size="22" font-family="JetBrains Mono, monospace" font-weight="800">REFLECTED SPECTRUM</text>
          <polyline id="spec" fill="none" stroke="#38BDF8" stroke-width="6" points="230,545 420,545 500,480 560,545 780,545 860,465 940,545 1200,545 1280,505 1480,545"/>
          <text x="1480" y="468" text-anchor="end" fill="#F59E0B" font-size="26" font-family="JetBrains Mono, monospace" font-weight="800">MATCH: PET</text>
        </svg>""",
        "const o=0.65+0.35*Math.sin(t*8);document.getElementById('spec').setAttribute('opacity',o.toFixed(2));",
        "STATION 6: NEAR-INFRARED SPECTRAL SIGNATURE")
    S["37"] = page("STATION 6 · AIR MANIFOLD", "Pinpoint Compressed-Air Jets Fire in Milliseconds", "BLAST EJECT", "#F59E0B",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="100" y="405" width="760" height="58" rx="28" fill="#1E293B" stroke="#64748B" stroke-width="4"/>
          <rect x="930" y="470" width="160" height="90" rx="12" fill="#0F172A" stroke="#F59E0B" stroke-width="5"/>
          <text x="1010" y="525" text-anchor="middle" fill="#F59E0B" font-size="24" font-weight="800">AIR JET</text>
          <g id="blast" stroke="#FEF08A" stroke-linecap="round">
            <line x1="1010" y1="470" x2="1080" y2="210" stroke-width="18"/>
            <line x1="985" y1="470" x2="1015" y2="240" stroke="#7DD3FC" stroke-width="10"/>
            <line x1="1035" y1="470" x2="1145" y2="250" stroke="#7DD3FC" stroke-width="10"/>
          </g>
          <rect id="petfly" x="920" y="340" width="90" height="66" rx="12" fill="#38BDF8" stroke="#F8FAFC" stroke-width="5"/>
          <rect x="1220" y="460" width="380" height="100" rx="16" fill="#0F172A" stroke="#38BDF8" stroke-width="5"/>
          <text x="1410" y="522" text-anchor="middle" fill="#7DD3FC" font-size="28" font-weight="800">PET BIN ↑</text>
          <text x="860" y="625" text-anchor="middle" fill="#FDE68A" font-size="30" font-weight="800">COMPRESSED AIR BLASTS TARGET BOTTLE OVER THE DIVIDER</text>
        </svg>""",
        """const u=(t*0.85)%1;const fire=u>0.22 && u<0.78;
        document.getElementById('blast').setAttribute('opacity',fire?'1':'0.12');
        const bx=fire?920+(u-0.22)*820:420+(u/0.22)*500;
        const by=fire?340-Math.sin(((u-0.22)/0.56)*Math.PI)*200:340;
        document.getElementById('petfly').setAttribute('x',bx.toFixed(1));
        document.getElementById('petfly').setAttribute('y',by.toFixed(1));""",
        "STATION 6: HIGH-SPEED PNEUMATIC EJECTION")
    S["38"] = page("STATION 6 · BLIND SPOT", "Blind Spot: Black Plastic Absorbs Infrared Light", "BLACK = BLIND", "#EF4444",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="620" y="65" width="480" height="96" rx="18" fill="#1E293B" stroke="#EF4444" stroke-width="6"/>
          <text x="860" y="124" text-anchor="middle" fill="#FCA5A5" font-size="28" font-weight="800">NO SIGNAL RETURNED</text>
          <polygon points="730,161 990,161 1080,410 640,410" fill="rgba(239,68,68,0.14)"/>
          <rect x="100" y="410" width="1520" height="58" rx="28" fill="#1E293B" stroke="#64748B" stroke-width="4"/>
          <g id="blackobj">
            <rect x="300" y="344" width="110" height="66" rx="10" fill="#09090B" stroke="#EF4444" stroke-width="5"/>
            <text x="355" y="386" text-anchor="middle" fill="#FCA5A5" font-size="20" font-family="JetBrains Mono, monospace" font-weight="800">VAPE</text>
          </g>
          <text x="860" y="595" text-anchor="middle" fill="#FCA5A5" font-size="30" font-weight="800">CARBON-BLACK PIGMENT ABSORBS NIR → PASSES STRAIGHT THROUGH</text>
        </svg>""",
        "document.getElementById('blackobj').setAttribute('transform','translate('+((t*240)%1100).toFixed(1)+',0)');",
        "STATION 6: CARBON-BLACK OPTICAL BLIND SPOT")
    # 39 Complete 00:58
    S["39"] = svg_station_summary(6, 58, "All Six Stations Complete — Four Clean Chutes", ["Paper/cardboard, steel, aluminum, and PET/HDPE split in seconds", "Flat pouch cells and dark plastic housings still slip through", "Final stop: the high-force hydraulic baler"], "#F59E0B")
    # 40 Baler
    S["40"] = page("END OF LINE · HYDRAULIC BALER", "Squeezing Loose Paper Into Dense Wired Bales", "HIGH FORCE", "#F59E0B",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="240" y="180" width="1240" height="320" rx="18" fill="#1E293B" stroke="#64748B" stroke-width="6"/>
          <rect id="ram" x="260" y="200" width="180" height="280" rx="10" fill="#F59E0B"/>
          <rect id="bale" x="980" y="200" width="480" height="280" rx="10" fill="#78350F" stroke="#D97706" stroke-width="4"/>
          <rect x="1150" y="320" width="76" height="40" rx="6" fill="#EF4444" stroke="#FEF08A" stroke-width="4"/>
          <text x="860" y="595" text-anchor="middle" fill="#FCA5A5" font-size="30" font-weight="800">ONE STAPLE OR RAM STROKE TEARS THE POUCH SEPARATOR</text>
        </svg>""",
        "const push=easeOut((t%4)/2.2)*520;document.getElementById('ram').setAttribute('x',(260+push).toFixed(1));",
        "HYDRAULIC BALER COMPACTION HAZARD")
    # 41 Thermal runaway
    S["41"] = page("MICRO CUTAWAY · THERMAL RUNAWAY", "Separator Tears → Internal Short Circuit", "SECONDS", "#EF4444",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="340" y="160" width="1040" height="110" rx="12" fill="#38BDF8"/>
          <text x="860" y="226" text-anchor="middle" fill="#0D1117" font-size="32" font-weight="800">CATHODE</text>
          <rect x="340" y="400" width="1040" height="110" rx="12" fill="#64748B"/>
          <text x="860" y="466" text-anchor="middle" fill="#F8FAFC" font-size="32" font-weight="800">ANODE</text>
          <rect x="340" y="290" width="1040" height="90" rx="8" fill="#FEF08A" fill-opacity="0.35"/>
          <circle id="short" cx="860" cy="335" r="24" fill="#EF4444"/>
          <text x="860" y="610" text-anchor="middle" fill="#FCA5A5" font-size="32" font-weight="800">STORED CHEMICAL ENERGY DUMPS INTO HEAT INSTANTLY</text>
        </svg>""",
        "const r=28+Math.sin(t*10)*18+easeOut(t/dur)*75;document.getElementById('short').setAttribute('r',r.toFixed(1));",
        "LITHIUM-ION THERMAL RUNAWAY MECHANISM")
    # 42 Self-oxygen bale (unclipped label + clear water spray layers!)
    S["42"] = page("SELF-FUELED FIRE", "Why Water Barely Reaches Inside a Tight Bale", "OWN OXYGEN", "#EF4444",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="490" y="130" width="740" height="410" rx="22" fill="#78350F" stroke="#D97706" stroke-width="6"/>
          <line x1="510" y1="220" x2="1210" y2="220" stroke="#92400E" stroke-width="4"/>
          <line x1="510" y1="450" x2="1210" y2="450" stroke="#92400E" stroke-width="4"/>
          <circle id="core" cx="860" cy="335" r="108" fill="#EF4444" fill-opacity="0.82" stroke="#FEF08A" stroke-width="8"/>
          <text x="860" y="344" text-anchor="middle" fill="#FEF08A" font-size="26" font-weight="800">HOT CORE</text>
          <path d="M180 200 Q340 230 480 285" fill="none" stroke="#38BDF8" stroke-width="18" stroke-linecap="round"/>
          <path d="M180 265 Q335 280 480 315" fill="none" stroke="#7DD3FC" stroke-width="12" stroke-linecap="round" stroke-dasharray="18,12"/>
          <text x="310" y="168" text-anchor="middle" fill="#7DD3FC" font-size="28" font-weight="800">WATER SPRAY</text>
          <text x="860" y="618" text-anchor="middle" fill="#FCA5A5" font-size="30" font-weight="800">RELEASES OWN OXYGEN · IGNITES HOURS AFTER CLOSING</text>
        </svg>""",
        "const r=102+Math.sin(t*5)*14;document.getElementById('core').setAttribute('r',r.toFixed(1));",
        "SELF-OXYGENATING LITHIUM OXIDE BREAKDOWN")
    # 43 Q1 2025 spike
    S["43"] = page("NORTH AMERICA · EARLY 2025 SPIKE", "104+ Major Fires in Q1 2025 Alone", "448 TOTAL 2025", "#EF4444",
        """<div class="panel" style="width:1460px;text-align:center;border-top:8px solid #EF4444;">
          <div style="font-family:JetBrains Mono,monospace;font-size:120px;font-weight:800;color:#EF4444;">&gt;104</div>
          <div style="font-size:38px;font-weight:800;margin-top:12px;">Major Reported Waste Fires in Q1 2025</div>
          <div style="font-size:28px;color:#CBD5E1;margin-top:18px;">Full year 2025 hit a record 448 publicly reported incidents (up from 430 in 2024).</div>
        </div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.45).toFixed(3);",
        "SOURCE: FIRE ROVER / RESOURCE RECYCLING")
    # 44 Beighton timeline
    S["44"] = page("CASE RECORD · SHEFFIELD, UK", "Veolia Beighton MRF: 10-Month Shutdown", "2025 TIMELINE", "#EF4444",
        """<div style="display:flex;gap:32px;width:100%;max-width:1620px;">
          <div class="panel" style="flex:1;border-top:6px solid #EF4444;"><div style="color:#EF4444;font-family:JetBrains Mono,monospace;font-size:22px;font-weight:700;">JAN 2025</div><div style="font-size:32px;font-weight:800;margin-top:12px;">Battery Ignites Plant</div></div>
          <div class="panel" style="flex:1;border-top:6px solid #F59E0B;"><div style="color:#F59E0B;font-family:JetBrains Mono,monospace;font-size:22px;font-weight:700;">SPRING–SUM</div><div style="font-size:32px;font-weight:800;margin-top:12px;">Paper &amp; Card Diverted</div></div>
          <div class="panel" style="flex:1;border-top:6px solid #38BDF8;"><div style="color:#38BDF8;font-family:JetBrains Mono,monospace;font-size:22px;font-weight:700;">NOV 2025</div><div style="font-size:32px;font-weight:800;margin-top:12px;">Reopened w/ Thermal</div></div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.4)/0.5).toFixed(2));",
        "SOURCE: LETSRECYCLE.COM (2025)")
    # 45 Rebuilt thermal cannons
    S["45"] = page("REBUILT DESIGN · NOV 2025", "Raised Equipment & Remote Thermal Sensors", "EARLY DETECTION", "#38BDF8",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <rect x="200" y="390" width="1320" height="64" rx="12" fill="#1E293B" stroke="#38BDF8" stroke-width="5"/>
          <rect x="300" y="454" width="60" height="100" fill="#475569"/><rect x="1360" y="454" width="60" height="100" fill="#475569"/>
          <rect x="760" y="90" width="200" height="72" rx="14" fill="#0F172A" stroke="#F59E0B" stroke-width="5"/>
          <polygon id="beam" points="860,162 560,390 1160,390" fill="rgba(245,158,11,0.18)"/>
          <circle cx="860" cy="378" r="24" fill="#EF4444"/>
          <text x="860" y="615" text-anchor="middle" fill="#7DD3FC" font-size="30" font-weight="800">REMOTE THERMAL CAMERAS CATCH HOT SPOTS BEFORE FLAME</text>
        </svg>""",
        "const a=Math.sin(t*1.6)*180;document.getElementById('beam').setAttribute('points',`860,162 ${(560+a).toFixed(0)},390 ${(1160+a).toFixed(0)},390`);",
        "VEOLIA BEIGHTON REDESIGN · NOV 2025")
    # 46 Clean rebuilt hall (bespoke distinct scene)
    S["46"] = page("LESSONS FROM SHEFFIELD · NOV 2025", "Cleaner Sorting Hall — Zero Ground-Level Traps", "DESIGN UPGRADE", "#38BDF8",
        """<div style="display:flex;gap:38px;width:100%;max-width:1620px;">
          <div class="panel" style="flex:1;border-top:8px solid #38BDF8;text-align:center;">
            <div style="font-family:JetBrains Mono,monospace;font-size:48px;font-weight:800;color:#38BDF8;">ABOVE GROUND</div>
            <div style="font-size:26px;color:#CBD5E1;margin-top:16px;">Raised machinery enables rapid fire-crew access</div>
          </div>
          <div class="panel" style="flex:1;border-top:8px solid #F59E0B;text-align:center;">
            <div style="font-family:JetBrains Mono,monospace;font-size:48px;font-weight:800;color:#F59E0B;">24/7 THERMAL</div>
            <div style="font-size:26px;color:#CBD5E1;margin-top:16px;">Automated heat mapping catches glowing cells early</div>
          </div>
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;text-align:center;">
            <div style="font-family:JetBrains Mono,monospace;font-size:48px;font-weight:800;color:#EF4444;">REMOTE CANNONS</div>
            <div style="font-size:26px;color:#CBD5E1;margin-top:16px;">Targeted suppression without entering smoke</div>
          </div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.12)/0.3).toFixed(2));",
        "VEOLIA BEIGHTON REBUILD · NOV 2025")
    # 47 Hook-Peak Rhyme!
    S["47"] = svg_conveyor_cell("THE UNSOLVED LOOP · 11:00", "Six Clever Machines — One Unseen Cell", "HOOK RHYME", "#EF4444", "STOPPING THE SPARK STARTS BEFORE THE TRUCK TIPS", sparks=False, crosshair=True)
    # 48 Binge loop -> Asphalt Paver
    S["48"] = page("NEXT INSIDE OPEN MACHINERY", "The Floating Steel Blade With No Wheels", "ASPHALT PAVER", "#F59E0B",
        """<svg viewBox="0 0 1720 680" width="1720" height="680">
          <path d="M100 470 Q340 410 580 470 T1060 470" fill="none" stroke="#64748B" stroke-width="10"/>
          <rect x="640" y="420" width="880" height="44" rx="6" fill="#1E293B" stroke="#F59E0B" stroke-width="5"/>
          <rect x="640" y="340" width="210" height="80" rx="10" fill="#334155" stroke="#38BDF8" stroke-width="5"/>
          <line x1="640" y1="365" x2="360" y2="335" stroke="#F59E0B" stroke-width="14" stroke-linecap="round"/>
          <circle cx="360" cy="335" r="22" fill="#EF4444"/>
          <text x="860" y="595" text-anchor="middle" fill="#FDE68A" font-size="30" font-weight="800">HOW DOES A FLOATING SCREED MAKE A BUMPY ROAD GLASS-FLAT?</text>
        </svg>""",
        "document.querySelector('svg').style.opacity=easeOut(t/0.5).toFixed(3);",
        "OPEN MACHINERY · NEXT EPISODE PREVIEW")
    return S


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    out = pathlib.Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    shots = build_all_shots()
    for sid, html in shots.items():
        (out / f"S{sid}.html").write_text(html, encoding="utf-8")
    print(f"MRF HTML generated: {len(shots)} shots -> {out}")


if __name__ == "__main__":
    main()
