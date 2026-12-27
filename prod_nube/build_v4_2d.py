"""Generates bespoke animated dark-slate 1920x1080 HTML/SVG scenes for V4 (Concrete Boom Pump).
Every single one of the 22 2D-CARD shots gets a dedicated animated visual state synced to Adrian's narration.
Zero AI labels on screen (dec-6040b57a35bf). Style: Mustard / DesignLimits8 / Animagraffs.
"""
from __future__ import annotations
import json, pathlib

BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1920px; height: 1080px; overflow: hidden;
  background: #0D1117; color: #F1F5F9;
  font-family: 'Inter', 'DejaVu Sans', system-ui, -apple-system, sans-serif;
}
.bg-grid {
  position: absolute; inset: 0;
  background-image:
    radial-gradient(circle at 50% 42%, rgba(56,189,248,0.08) 0%, rgba(13,17,23,0) 62%),
    linear-gradient(rgba(148,163,184,0.055) 1px, transparent 1px),
    linear-gradient(90deg, rgba(148,163,184,0.055) 1px, transparent 1px);
  background-size: 100% 100%, 48px 48px, 48px 48px;
}
.vignette {
  position: absolute; inset: 0;
  box-shadow: inset 0 0 180px rgba(0,0,0,0.72);
  pointer-events: none;
}
.header {
  position: absolute; top: 56px; left: 76px; right: 76px;
  display: flex; align-items: center; justify-content: space-between;
}
.tag-wrap { display: flex; align-items: center; gap: 18px; }
.accent-bar { width: 8px; height: 54px; border-radius: 4px; background: var(--accent, #F59E0B); }
.eyebrow {
  font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace;
  font-size: 18px; letter-spacing: 0.16em; text-transform: uppercase;
  color: var(--accent, #F59E0B); margin-bottom: 4px;
}
.title { font-size: 46px; font-weight: 800; letter-spacing: -0.02em; color: #F8FAFC; }
.badge {
  font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace;
  font-size: 20px; font-weight: 700; padding: 10px 20px;
  border-radius: 8px; background: rgba(15,23,42,0.86);
  border: 2px solid var(--accent, #F59E0B); color: #F8FAFC;
}
.stage {
  position: absolute; top: 156px; left: 76px; right: 76px; bottom: 88px;
  display: flex; align-items: center; justify-content: center;
}
.panel {
  background: rgba(15,23,42,0.84);
  border: 1.5px solid rgba(148,163,184,0.22);
  border-radius: 18px; padding: 34px;
  box-shadow: 0 24px 60px rgba(0,0,0,0.45);
}
.kpi-num {
  font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace;
  font-size: 64px; font-weight: 800; line-height: 1.05;
}
.kpi-lbl { font-size: 20px; color: #94A3B8; margin-top: 8px; }
.footer {
  position: absolute; bottom: 32px; left: 76px; right: 76px;
  display: flex; justify-content: space-between; align-items: center;
  font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace;
  font-size: 20px; color: rgba(203,213,225,0.82); letter-spacing: 0.06em;
}
.prog { width: 220px; height: 4px; background: rgba(148,163,184,0.18); border-radius: 2px; overflow: hidden; }
.prog > div { height: 100%; background: var(--accent, #F59E0B); width: 0%; }
"""

def wrap_html(eyebrow: str, title: str, badge: str, accent: str, body_html: str, js: str, source_note: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><style>:root {{ --accent: {accent}; }} {BASE_CSS}</style></head>
<body>
  <div class="bg-grid"></div>
  <div class="header" id="hdr">
    <div class="tag-wrap">
      <div class="accent-bar"></div>
      <div>
        <div class="eyebrow">{eyebrow}</div>
        <div class="title">{title}</div>
      </div>
    </div>
    <div class="badge">{badge}</div>
  </div>
  <div class="stage">{body_html}</div>
  <div class="footer">
    <span>{source_note}</span>
    <div class="prog"><div id="pbar"></div></div>
  </div>
  <div class="vignette"></div>
  <script>
    function easeOut(x){{ return 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3); }}
    function clamp(x,a,b){{ return Math.min(b, Math.max(a, x)); }}
    window.setFrame = function(t, dur, p) {{
      const pbar = document.getElementById('pbar');
      if (pbar) pbar.style.width = (clamp(p,0,1)*100).toFixed(2) + '%';
      const hdr = document.getElementById('hdr');
      if (hdr) {{
        const hi = easeOut(t / 0.35);
        hdr.style.opacity = hi.toFixed(3);
        hdr.style.transform = 'translateY(' + ((1-hi)*12).toFixed(1) + 'px)';
      }}
      const bg = document.querySelector('.bg-grid');
      if (bg) {{
        const bx = (50 + Math.sin(t * 0.45) * 22).toFixed(1);
        const by = (42 + Math.cos(t * 0.35) * 16).toFixed(1);
        bg.style.backgroundImage = 'radial-gradient(circle at ' + bx + '% ' + by + '%, rgba(56,189,248,0.11) 0%, rgba(13,17,23,0) 64%), linear-gradient(rgba(148,163,184,0.065) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.065) 1px, transparent 1px)';
        bg.style.backgroundPosition = '0px 0px, ' + (t*16).toFixed(1) + 'px ' + (t*10).toFixed(1) + 'px, ' + (t*16).toFixed(1) + 'px ' + (t*10).toFixed(1) + 'px';
      }}
      const stg = document.querySelector('.stage');
      if (stg) {{
        const sc = 1.0 + clamp(p, 0, 1) * 0.072;
        stg.style.transform = 'scale(' + sc.toFixed(4) + ')';
        stg.style.transformOrigin = '50% 50%';
      }}
      {js}
    }};
    window.setFrame(0, 10, 0);
  </script>
</body></html>"""


def svg_pump_boom(highlight: str = "pipe", show_38: bool = False) -> str:
    return f"""
<svg viewBox="0 0 1720 760" width="1720" height="760">
  <defs>
    <linearGradient id="pipeGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#F59E0B"/><stop offset="100%" stop-color="#EF4444"/>
    </linearGradient>
    <filter id="glow"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>
  <!-- Ground line -->
  <line x1="60" y1="670" x2="1660" y2="670" stroke="#334155" stroke-width="4"/>
  <!-- Chassis & cab -->
  <rect x="180" y="545" width="470" height="76" rx="10" fill="#1E293B" stroke="#38BDF8" stroke-width="3"/>
  <path d="M560 545 L560 470 L660 470 L690 520 L690 621 L560 621 Z" fill="#1E293B" stroke="#38BDF8" stroke-width="3"/>
  <rect x="612" y="485" width="46" height="36" rx="4" fill="#0F172A" stroke="#38BDF8" stroke-width="2"/>
  <!-- Wheels -->
  <circle cx="265" cy="635" r="35" fill="#0F172A" stroke="#64748B" stroke-width="8"/>
  <circle cx="350" cy="635" r="35" fill="#0F172A" stroke="#64748B" stroke-width="8"/>
  <circle cx="610" cy="635" r="35" fill="#0F172A" stroke="#64748B" stroke-width="8"/>
  <!-- Hopper & cylinders -->
  <rect x="120" y="510" width="90" height="86" rx="8" fill="#0F172A" stroke="#94A3B8" stroke-width="3"/>
  <rect x="210" y="545" width="120" height="34" rx="5" fill="#334155" stroke="#F59E0B" stroke-width="3"/>
  <!-- Turret -->
  <rect x="440" y="458" width="70" height="90" rx="6" fill="#1E293B" stroke="#38BDF8" stroke-width="3"/>
  <!-- Z-Boom 4 segments -->
  <g id="boom-arms" stroke="#64748B" stroke-width="24" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M475 462 L660 190 L1080 120 L1380 260 L1470 420"/>
  </g>
  <!-- 125mm Steel Pipe -->
  <path id="steel-pipe" d="M165 552 L330 552 L475 510 L475 462 L660 190 L1080 120 L1380 260 L1470 420 L1470 545"
        stroke="url(#pipeGrad)" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" fill="none" filter="url(#glow)"
        stroke-dasharray="2200" stroke-dashoffset="0"/>
  <!-- Pulse dots -->
  <circle id="slug1" r="10" fill="#FEF08A"/>
  <circle id="slug2" r="10" fill="#FEF08A"/>
  <circle id="slug3" r="10" fill="#FEF08A"/>
  <!-- KPI panel right -->
  <rect x="1160" y="425" width="490" height="215" rx="18" fill="rgba(15,23,42,0.92)" stroke="#F59E0B" stroke-width="2.5"/>
  <text x="1200" y="480" fill="#F59E0B" font-size="22" font-family="JetBrains Mono, monospace" font-weight="700">{'38 M BOOM REACH' if show_38 else '32 M BOOM REACH'}</text>
  <text id="kg-val" x="1200" y="555" fill="#F8FAFC" font-size="68" font-family="JetBrains Mono, monospace" font-weight="800">{'1,118 kg' if show_38 else '942 kg'}</text>
  <text id="lb-val" x="1200" y="605" fill="#94A3B8" font-size="26" font-family="Inter, sans-serif">{'2,465 lb wet concrete inside pipe' if show_38 else '2,077 lb wet concrete inside pipe'}</text>
  <!-- Left bore spec -->
  <rect x="85" y="135" width="380" height="190" rx="16" fill="rgba(15,23,42,0.9)" stroke="#38BDF8" stroke-width="2"/>
  <text x="120" y="190" fill="#38BDF8" font-size="22" font-family="JetBrains Mono, monospace" font-weight="700">DN 125 STEEL PIPE</text>
  <text x="120" y="250" fill="#F8FAFC" font-size="48" font-family="JetBrains Mono, monospace" font-weight="800">5 IN / 125 MM</text>
  <text x="120" y="294" fill="#94A3B8" font-size="22">~29.4 kg per meter (2,400 kg/m³)</text>
</svg>
"""


def build_shots() -> dict[str, str]:
    shots = {}

    # SHOT 06: Pattern interrupt — Air vs Concrete
    shots["06"] = wrap_html(
        "KEY PHYSICS INTERRUPT",
        "Wet Concrete vs Trapped Air",
        "KEY DIFFERENCE",
        "#F59E0B",
        """<div style="display:flex;gap:48px;width:100%;max-width:1680px;">
          <div class="panel" style="flex:1;border-color:#38BDF8;">
            <div style="font-size:22px;color:#38BDF8;font-family:JetBrains Mono,monospace;font-weight:700;margin-bottom:18px;">WET CONCRETE SLURRY</div>
            <svg viewBox="0 0 680 340" width="100%">
              <rect x="40" y="90" width="600" height="140" rx="14" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/>
              <rect id="slurry" x="150" y="102" width="470" height="116" rx="8" fill="#64748B"/>
              <rect id="p-conc" x="95" y="100" width="56" height="120" rx="6" fill="#38BDF8"/>
              <text x="340" y="295" text-anchor="middle" fill="#CBD5E1" font-size="28" font-weight="700">ALMOST ZERO COMPRESSION</text>
            </svg>
          </div>
          <div class="panel" style="flex:1;border-color:#EF4444;">
            <div style="font-size:22px;color:#EF4444;font-family:JetBrains Mono,monospace;font-weight:700;margin-bottom:18px;">TRAPPED AIR POCKET</div>
            <svg viewBox="0 0 680 340" width="100%">
              <rect x="40" y="90" width="600" height="140" rx="14" fill="#1E293B" stroke="#EF4444" stroke-width="4"/>
              <rect x="490" y="102" width="130" height="116" rx="8" fill="#64748B"/>
              <path id="spring" d="" stroke="#F59E0B" stroke-width="10" fill="none" stroke-linecap="round"/>
              <rect id="p-air" x="95" y="100" width="56" height="120" rx="6" fill="#EF4444"/>
              <text x="340" y="295" text-anchor="middle" fill="#FCA5A5" font-size="28" font-weight="700">STORES SPRING ENERGY</text>
            </svg>
          </div>
        </div>""",
        """
        const comp = 0.5 + 0.5 * Math.sin(t * 2.6 - 1.2);
        const px = 95 + comp * 185;
        document.getElementById('p-air').setAttribute('x', px);
        const startX = px + 60, endX = 485;
        const coils = 8; let d = `M ${startX} 160`;
        for (let i=1; i<=coils; i++) {
          const x = startX + ((endX-startX)*i)/coils - (endX-startX)/(coils*2);
          const y = i%2===0 ? 118 : 202;
          d += ` L ${x.toFixed(1)} ${y}`;
        }
        d += ` L ${endX} 160`;
        document.getElementById('spring').setAttribute('d', d);
        document.getElementById('p-conc').setAttribute('x', 95 + comp * 8);
        document.getElementById('slurry').setAttribute('x', 150 + comp * 8);
        """,
        "OPEN MACHINERY · TECHNICAL SCHEMATIC"
    )

    # SHOT 16: 32m overview
    shots["16"] = wrap_html(
        "LOAD CALCULATION · PIPE MASS",
        "942 kg of Wet Stone Hanging Overhead",
        "32 M BOOM",
        "#F59E0B",
        svg_pump_boom(show_38=False),
        """
        const prog = easeOut(t / 1.8);
        const off = 2200 * (1 - prog);
        document.getElementById('steel-pipe').setAttribute('stroke-dashoffset', off.toFixed(1));
        const kg = Math.round(942 * prog);
        const lb = Math.round(2077 * prog);
        document.getElementById('kg-val').textContent = kg.toLocaleString('en-US') + ' kg';
        document.getElementById('lb-val').textContent = lb.toLocaleString('en-US') + ' lb wet concrete inside pipe';
        const pts = [[165,552],[330,552],[475,510],[475,462],[660,190],[1080,120],[1380,260],[1470,420],[1470,545]];
        function sample(u){
          const seg = u*(pts.length-1); const i = Math.min(pts.length-2, Math.floor(seg)); const f = seg-i;
          return [pts[i][0]+(pts[i+1][0]-pts[i][0])*f, pts[i][1]+(pts[i+1][1]-pts[i][1])*f];
        }
        ['slug1','slug2','slug3'].forEach((id,k)=>{
          const u = ((t*0.24) + k*0.33) % 1;
          const [x,y] = sample(u);
          const el = document.getElementById(id); el.setAttribute('cx',x); el.setAttribute('cy',y);
        });
        """,
        "CONCRETE DENSITY: ~2,400 kg/m³ · DN 125 (5-IN) PIPE"
    )

    # SHOT 17: 38m overview
    shots["17"] = wrap_html(
        "LOAD CALCULATION · FULL REACH",
        "Over 1,100 kg Before You Count the Steel",
        "38 M BOOM",
        "#F59E0B",
        svg_pump_boom(show_38=True),
        """
        const prog = easeOut(t / (dur * 0.6));
        const kg = Math.round(942 + (1118 - 942) * prog);
        const lb = Math.round(2077 + (2465 - 2077) * prog);
        document.getElementById('kg-val').textContent = kg.toLocaleString('en-US') + ' kg';
        document.getElementById('lb-val').textContent = lb.toLocaleString('en-US') + ' lb wet concrete inside pipe';
        const pts = [[165,552],[330,552],[475,510],[475,462],[660,190],[1080,120],[1380,260],[1470,420],[1470,545]];
        function sample(u){
          const seg = u*(pts.length-1); const i = Math.min(pts.length-2, Math.floor(seg)); const f = seg-i;
          return [pts[i][0]+(pts[i+1][0]-pts[i][0])*f, pts[i][1]+(pts[i+1][1]-pts[i][1])*f];
        }
        ['slug1','slug2','slug3'].forEach((id,k)=>{
          const u = ((t*0.28) + k*0.33) % 1;
          const [x,y] = sample(u);
          const el = document.getElementById(id); el.setAttribute('cx',x); el.setAttribute('cy',y);
        });
        """,
        "DEAD LOAD: CONCRETE + STEEL PIPE + CLAMPS + TRUSSES"
    )

    # SHOT 21: Three battles at once
    shots["21"] = wrap_html(
        "ENGINEERING SUMMARY",
        "Three Battles Fighting One Machine",
        "3 CONSTRAINTS",
        "#38BDF8",
        """<div style="display:flex;gap:36px;width:100%;max-width:1680px;">
          <div class="panel" id="b1" style="flex:1;border-top:6px solid #F59E0B;">
            <div class="kpi-num" style="color:#F59E0B;">01</div>
            <div style="font-size:34px;font-weight:800;margin:18px 0 12px;">Lift Heavy Stone</div>
            <div class="kpi-lbl" style="font-size:24px;line-height:1.4;">Shove wet aggregate straight up 30–38 m through abrasive steel pipe.</div>
          </div>
          <div class="panel" id="b2" style="flex:1;border-top:6px solid #38BDF8;">
            <div class="kpi-num" style="color:#38BDF8;">02</div>
            <div style="font-size:34px;font-weight:800;margin:18px 0 12px;">Hold the Lever</div>
            <div class="kpi-lbl" style="font-size:24px;line-height:1.4;">Keep a massive folding arm upright on four pads resting on soft dirt.</div>
          </div>
          <div class="panel" id="b3" style="flex:1;border-top:6px solid #EF4444;">
            <div class="kpi-num" style="color:#EF4444;">03</div>
            <div style="font-size:34px;font-weight:800;margin:18px 0 12px;">Block Trapped Air</div>
            <div class="kpi-lbl" style="font-size:24px;line-height:1.4;">Keep compressible gas out of a pipe built strictly for liquid pressure.</div>
          </div>
        </div>""",
        """
        ['b1','b2','b3'].forEach((id,i)=>{
          const p = easeOut((t - i*dur*0.22)/0.55);
          const el = document.getElementById(id);
          el.style.opacity = p.toFixed(3);
          el.style.transform = 'translateY(' + ((1-p)*28).toFixed(1) + 'px)';
        });
        """,
        "OPEN MACHINERY · SYSTEM OVERVIEW"
    )

    # SHOT 23 & 26: distinct views — S23 side-view twin cylinders + hopper feed; S26 top-down swinging S-tube cycle
    def stube_side_html() -> str:
        return wrap_html(
            "HEART OF THE PUMP · SIDE CUTAWAY",
            "Twin Hydraulic Cylinders Drive Every Stroke",
            "OPPOSING PISTONS",
            "#38BDF8",
            """<svg viewBox="0 0 1680 720" width="1680" height="720">
              <rect x="130" y="90" width="460" height="390" rx="22" fill="#1E293B" stroke="#94A3B8" stroke-width="5"/>
              <text x="360" y="150" text-anchor="middle" fill="#CBD5E1" font-size="26" font-weight="800">WET CONCRETE HOPPER</text>
              <rect x="155" y="210" width="410" height="245" rx="12" fill="#475569" fill-opacity="0.72"/>
              <rect x="590" y="250" width="600" height="170" rx="16" fill="#0F172A" stroke="#38BDF8" stroke-width="6"/>
              <rect id="spist" x="620" y="272" width="140" height="126" rx="10" fill="#F59E0B"/>
              <rect x="1190" y="275" width="360" height="120" rx="12" fill="#0F172A" stroke="#F59E0B" stroke-width="5"/>
              <text x="1370" y="346" text-anchor="middle" fill="#FDE68A" font-size="26" font-weight="800">TO BOOM PIPE →</text>
              <path id="sflow" d="M770 335 L1182 335" stroke="#F59E0B" stroke-width="10" stroke-dasharray="22,16"/>
              <text x="840" y="590" text-anchor="middle" fill="#7DD3FC" font-size="30" font-weight="800">ONE CYLINDER PULLS CONCRETE IN · THE OTHER DRIVES IT UP</text>
            </svg>""",
            """
            const u = (t * 0.65) % 2;
            const px = u < 1 ? (620 + u * 360) : (980 - (u - 1) * 360);
            document.getElementById('spist').setAttribute('x', px.toFixed(1));
            document.getElementById('sflow').setAttribute('stroke-dashoffset', (-t * 110).toFixed(1));
            """,
            "SIDE CUTAWAY: LOW-SPEED, HIGH-FORCE CONCRETE CYLINDERS"
        )

    def stube_html(animated_cycle: bool) -> str:
        return wrap_html(
            "HEART OF THE PUMP · REAR HOPPER",
            "How the S-Tube Swings Under Abrasive Concrete" if animated_cycle else "Twin Cylinders and the S-Tube Valve",
            "S-VALVE CYCLE",
            "#F59E0B",
            """<svg viewBox="0 0 1680 740" width="1680" height="740">
              <rect x="120" y="90" width="1440" height="560" rx="22" fill="rgba(15,23,42,0.88)" stroke="#334155" stroke-width="3"/>
              <!-- Hopper tank -->
              <rect x="200" y="160" width="600" height="420" rx="18" fill="#1E293B" stroke="#94A3B8" stroke-width="4"/>
              <text x="500" y="215" text-anchor="middle" fill="#94A3B8" font-size="22" font-family="JetBrains Mono, monospace">REAR HOPPER (SPECTACLE PLATE)</text>
              <!-- Two bores -->
              <circle cx="380" cy="370" r="78" fill="#0F172A" stroke="#38BDF8" stroke-width="6"/>
              <circle cx="620" cy="370" r="78" fill="#0F172A" stroke="#38BDF8" stroke-width="6"/>
              <text x="380" y="495" text-anchor="middle" fill="#38BDF8" font-size="22" font-weight="700">CYLINDER A</text>
              <text x="620" y="495" text-anchor="middle" fill="#38BDF8" font-size="22" font-weight="700">CYLINDER B</text>
              <!-- Swinging S-tube -->
              <g id="stube-grp" transform="translate(500,370)">
                <line id="stube-arm" x1="-120" y1="0" x2="0" y2="0" stroke="#F59E0B" stroke-width="64" stroke-linecap="round"/>
                <circle id="stube-mouth" cx="-120" cy="0" r="56" fill="#F59E0B" fill-opacity="0.28" stroke="#F59E0B" stroke-width="8"/>
              </g>
              <!-- Right side piston cylinders -->
              <rect x="920" y="215" width="540" height="110" rx="12" fill="#0F172A" stroke="#38BDF8" stroke-width="3"/>
              <rect x="920" y="405" width="540" height="110" rx="12" fill="#0F172A" stroke="#38BDF8" stroke-width="3"/>
              <rect id="pistA" x="980" y="227" width="120" height="86" rx="8" fill="#F59E0B"/>
              <rect id="pistB" x="1280" y="417" width="120" height="86" rx="8" fill="#38BDF8"/>
              <text id="lblA" x="1190" y="195" text-anchor="middle" fill="#F59E0B" font-size="24" font-family="JetBrains Mono, monospace" font-weight="700">A: PUSHING TO BOOM</text>
              <text id="lblB" x="1190" y="560" text-anchor="middle" fill="#38BDF8" font-size="24" font-family="JetBrains Mono, monospace" font-weight="700">B: SUCTION FROM HOPPER</text>
              <text id="phase" x="840" y="618" text-anchor="middle" fill="#F8FAFC" font-size="26" font-weight="700">CONTINUOUS ALTERNATING FLOW</text>
            </svg>""",
            f"""
            const speed = {1.35 if animated_cycle else 0.7};
            const cyc = (t * speed) % 2;
            const pushA = cyc < 1;
            const f = pushA ? cyc : (cyc - 1);
            const snap = easeOut(Math.min(1, f / 0.14));
            const swingX = pushA ? (120 - 240 * snap) : (-120 + 240 * snap);
            document.getElementById('stube-arm').setAttribute('x1', swingX.toFixed(1));
            document.getElementById('stube-mouth').setAttribute('cx', swingX.toFixed(1));
            const pAx = pushA ? (960 + f*340) : (1300 - f*340);
            const pBx = pushA ? (1300 - f*340) : (960 + f*340);
            document.getElementById('pistA').setAttribute('x', pAx.toFixed(1));
            document.getElementById('pistB').setAttribute('x', pBx.toFixed(1));
            document.getElementById('pistA').setAttribute('fill', pushA ? '#F59E0B' : '#38BDF8');
            document.getElementById('pistB').setAttribute('fill', pushA ? '#38BDF8' : '#F59E0B');
            document.getElementById('lblA').textContent = pushA ? 'A: DISCHARGE -> BOOM' : 'A: SUCTION <- HOPPER';
            document.getElementById('lblB').textContent = pushA ? 'B: SUCTION <- HOPPER' : 'B: DISCHARGE -> BOOM';
            document.getElementById('lblA').setAttribute('fill', pushA ? '#F59E0B' : '#38BDF8');
            document.getElementById('lblB').setAttribute('fill', pushA ? '#38BDF8' : '#F59E0B');
            """,
            "S-TUBE SEALS AGAINST HARDENED SPECTACLE PLATE EVERY STROKE"
        )

    shots["23"] = stube_side_html()
    shots["26"] = stube_html(True)

    # SHOT 28: Rod side vs Piston side pressure
    shots["28"] = wrap_html(
        "HYDRAULIC TRADE-OFF",
        "Speed vs Raw Pressure in Dual Cylinders",
        "70–130 BAR",
        "#F59E0B",
        """<div style="display:flex;gap:48px;width:100%;max-width:1680px;">
          <div class="panel" style="flex:1;border-top:6px solid #38BDF8;">
            <div style="font-family:JetBrains Mono,monospace;color:#38BDF8;font-size:22px;font-weight:700;">ROD SIDE · HIGH OUTPUT</div>
            <div class="kpi-num" id="bar1" style="margin-top:20px;color:#F8FAFC;">70–85 bar</div>
            <div style="height:44px;background:#1E293B;border-radius:10px;margin:28px 0;overflow:hidden;">
              <div id="fill1" style="height:100%;background:#38BDF8;width:0%;"></div>
            </div>
            <div class="kpi-lbl" style="font-size:24px;">Smaller piston area = faster cycle, lower maximum concrete pressure.</div>
          </div>
          <div class="panel" style="flex:1;border-top:6px solid #EF4444;">
            <div style="font-family:JetBrains Mono,monospace;color:#EF4444;font-size:22px;font-weight:700;">PISTON SIDE · HIGH PRESSURE</div>
            <div class="kpi-num" id="bar2" style="margin-top:20px;color:#F8FAFC;">85–130 bar</div>
            <div style="height:44px;background:#1E293B;border-radius:10px;margin:28px 0;overflow:hidden;">
              <div id="fill2" style="height:100%;background:#EF4444;width:0%;"></div>
            </div>
            <div class="kpi-lbl" style="font-size:24px;">Full piston face = slower cycle, massive shove for long high rises.</div>
          </div>
        </div>""",
        """
        const p1 = easeOut(t / 1.4);
        const p2 = easeOut((t - 1.0) / 1.6);
        document.getElementById('fill1').style.width = (p1 * 62).toFixed(1) + '%';
        document.getElementById('fill2').style.width = (p2 * 96).toFixed(1) + '%';
        """,
        "TYPICAL HYDRAULIC PUMP MODES · MANUFACTURER RANGES"
    )

    # SHOT 29: 85 bar force against a plug
    shots["29"] = wrap_html(
        "AXIAL FORCE · BLOCKED BORE",
        "23,400 lb Pushing Against One Plug",
        "85 BAR · 1,233 PSI",
        "#EF4444",
        """<svg viewBox="0 0 1680 720" width="1680" height="720">
          <rect x="140" y="210" width="980" height="240" rx="18" fill="#1E293B" stroke="#94A3B8" stroke-width="6"/>
          <rect x="160" y="232" width="760" height="196" fill="#475569"/>
          <!-- Hardened plug -->
          <rect x="920" y="232" width="180" height="196" rx="10" fill="#0F172A" stroke="#EF4444" stroke-width="6"/>
          <text x="1010" y="340" text-anchor="middle" fill="#FCA5A5" font-size="30" font-weight="800">PLUG</text>
          <!-- Force arrows -->
          <g id="arrows" fill="#F59E0B">
            <path d="M260 290 L760 290 L760 265 L865 300 L760 335 L760 310 L260 310 Z"/>
            <path d="M260 360 L760 360 L760 335 L865 370 L760 405 L760 380 L260 380 Z"/>
          </g>
          <text x="540" y="165" text-anchor="middle" fill="#F59E0B" font-size="30" font-family="JetBrains Mono, monospace" font-weight="700">DN 125 (5-IN) BORE · AREA = 0.01227 m²</text>
          <rect x="1190" y="205" width="380" height="250" rx="18" fill="rgba(15,23,42,0.92)" stroke="#EF4444" stroke-width="3"/>
          <text x="1225" y="265" fill="#EF4444" font-size="22" font-family="JetBrains Mono, monospace" font-weight="700">FORCE ON PLUG</text>
          <text id="kn" x="1225" y="345" fill="#F8FAFC" font-size="68" font-family="JetBrains Mono, monospace" font-weight="800">104 kN</text>
          <text id="lbf" x="1225" y="405" fill="#FCA5A5" font-size="28" font-weight="700">23,400+ lbf axial load</text>
          <text x="840" y="575" text-anchor="middle" fill="#94A3B8" font-size="26">Standard DN 125 boom pipe cap: ~85 bar (1,233 psi)</text>
        </svg>""",
        """
        const p = easeOut(t / (dur * 0.45));
        document.getElementById('kn').textContent = Math.round(104 * p) + ' kN';
        document.getElementById('lbf').textContent = Math.round(23400 * p).toLocaleString('en-US') + '+ lbf axial load';
        const j = Math.sin(t * 22) * (p > 0.8 ? 4 : 0);
        document.getElementById('arrows').setAttribute('transform', `translate(${j.toFixed(1)},0)`);
        """,
        "F = P × A = 8.5 MPa × 0.01227 m² ≈ 104.3 kN"
    )

    # SHOT 36: Boom bending moment / lever arm
    shots["36"] = wrap_html(
        "BOOM KINEMATICS · LEVER EFFECT",
        "Horizontal Reach Multiplies Bending Force",
        "TORQUE AT BASE",
        "#F59E0B",
        """<svg viewBox="0 0 1680 720" width="1680" height="720">
          <line x1="80" y1="610" x2="1600" y2="610" stroke="#334155" stroke-width="4"/>
          <rect x="210" y="430" width="90" height="180" rx="8" fill="#1E293B" stroke="#38BDF8" stroke-width="5"/>
          <circle id="turret-glow" cx="255" cy="440" r="36" fill="#EF4444" fill-opacity="0.25" stroke="#EF4444" stroke-width="4"/>
          <line id="arm" x1="255" y1="440" x2="1280" y2="440" stroke="#F59E0B" stroke-width="26" stroke-linecap="round"/>
          <circle id="tip" cx="1280" cy="440" r="24" fill="#EF4444"/>
          <line id="lever" x1="255" y1="530" x2="1280" y2="530" stroke="#38BDF8" stroke-width="4" stroke-dasharray="10,8"/>
          <text id="reach-lbl" x="760" y="575" text-anchor="middle" fill="#38BDF8" font-size="28" font-family="JetBrains Mono, monospace" font-weight="700">LEVER ARM EXTENDING →</text>
          <text id="mom-lbl" x="255" y="340" text-anchor="middle" fill="#EF4444" font-size="32" font-family="JetBrains Mono, monospace" font-weight="800">MOMENT: 100%</text>
        </svg>""",
        """
        const p = easeOut(t / (dur * 0.7));
        const ang = (-1.18 + 1.15 * p);
        const L = 1040;
        const tx = 255 + Math.cos(ang)*L, ty = 440 + Math.sin(ang)*L;
        document.getElementById('arm').setAttribute('x2', tx.toFixed(1));
        document.getElementById('arm').setAttribute('y2', ty.toFixed(1));
        document.getElementById('tip').setAttribute('cx', tx.toFixed(1));
        document.getElementById('tip').setAttribute('cy', ty.toFixed(1));
        document.getElementById('lever').setAttribute('x2', tx.toFixed(1));
        const pct = Math.round(Math.max(0.15, Math.cos(ang)) * 100);
        document.getElementById('mom-lbl').textContent = 'TURRET MOMENT: ' + pct + '%';
        document.getElementById('turret-glow').setAttribute('r', (28 + pct * 0.35).toFixed(1));
        """,
        "MOMENT = FORCE × HORIZONTAL DISTANCE FROM TURRET"
    )

    # SHOT 39 & 40: Turret fatigue (WorkSafeBC + WorkSafe Victoria)
    def fatigue_html(case_tag: str, title: str, badge: str, facts: list[str], source: str) -> str:
        items = "".join(f"<li style='margin:18px 0;font-size:26px;color:#E2E8F0;line-height:1.4;'>{f}</li>" for f in facts)
        return wrap_html(
            case_tag, title, badge, "#EF4444",
            f"""<div style="display:flex;gap:46px;width:100%;max-width:1680px;align-items:center;">
              <div class="panel" style="width:650px;border-color:#EF4444;">
                <svg viewBox="0 0 580 500" width="100%">
                  <rect x="190" y="60" width="200" height="380" rx="14" fill="#1E293B" stroke="#38BDF8" stroke-width="5"/>
                  <rect x="115" y="180" width="350" height="140" rx="12" fill="none" stroke="#94A3B8" stroke-width="6" stroke-dasharray="12,8"/>
                  <text x="290" y="120" text-anchor="middle" fill="#94A3B8" font-size="22" font-family="JetBrains Mono, monospace">HIDDEN KING POST</text>
                  <path id="crack" d="M190 250 L240 258 L275 244 L330 260" stroke="#EF4444" stroke-width="9" fill="none" stroke-linecap="round" stroke-dasharray="220" stroke-dashoffset="220"/>
                  <circle id="hot" cx="190" cy="250" r="18" fill="#EF4444" fill-opacity="0.4"/>
                  <text x="290" y="405" text-anchor="middle" fill="#FCA5A5" font-size="24" font-weight="800">OUTSIDE VIEW: LOOKS INTACT</text>
                </svg>
              </div>
              <div class="panel" style="flex:1;">
                <ul style="list-style:none;padding-left:6px;">{items}</ul>
              </div>
            </div>""",
            """
            const p = easeOut(t / (dur * 0.72));
            document.getElementById('crack').setAttribute('stroke-dashoffset', (220 * (1 - p)).toFixed(1));
            document.getElementById('hot').setAttribute('r', (14 + 18 * (0.5+0.5*Math.sin(t*6))).toFixed(1));
            """,
            source
        )

    shots["39"] = wrap_html(
        "STRUCTURAL RECORD · CANADA",
        "WorkSafeBC: 38 m Turning Column Snap",
        "MARCH 2021 · 2 FATAL",
        "#EF4444",
        """<div style="display:flex;gap:46px;width:100%;max-width:1680px;align-items:center;">
          <div class="panel" style="width:680px;border-color:#EF4444;">
            <svg viewBox="0 0 620 480" width="100%">
              <rect x="60" y="390" width="500" height="40" rx="8" fill="#334155"/>
              <rect x="190" y="180" width="120" height="210" rx="10" fill="#1E293B" stroke="#38BDF8" stroke-width="5"/>
              <g id="snapboom" transform="translate(250,180) rotate(-18)">
                <rect x="0" y="-26" width="320" height="44" rx="8" fill="#475569" stroke="#F59E0B" stroke-width="5"/>
              </g>
              <path id="weld" d="M185 215 L315 215" stroke="#EF4444" stroke-width="10" stroke-dasharray="16,8"/>
              <text x="310" y="140" text-anchor="middle" fill="#FEE2E2" font-size="26" font-weight="800">BRITTLE WELD FRACTURE</text>
            </svg>
          </div>
          <div class="panel" style="flex:1;">
            <ul style="list-style:none;padding-left:6px;">
              <li style='margin:18px 0;font-size:28px;color:#E2E8F0;'>• 38-meter boom pump at full horizontal reach</li>
              <li style='margin:18px 0;font-size:28px;color:#E2E8F0;'>• Complete brittle weld snap on turning column</li>
              <li style='margin:18px 0;font-size:28px;color:#E2E8F0;'>• Prior boom damage 4 months earlier uncaught</li>
              <li style='margin:18px 0;font-size:28px;color:#E2E8F0;'>• Official Notice: 2021182170010</li>
            </ul>
          </div>
        </div>""",
        "const tilt = -18 + easeOut(t/(dur*0.75))*14; document.getElementById('snapboom').setAttribute('transform','translate(250,180) rotate('+tilt.toFixed(1)+')');",
        "SOURCE: WORKSAFEBC NOTICE OF INCIDENT 2021182170010"
    )
    shots["40"] = fatigue_html(
        "STRUCTURAL RECORD · AUSTRALIA",
        "St Albans: Hidden King-Post Crack",
        "MAY 2021 · 50K AUD FINE",
        [
            "• 32-meter boom collapsed onto its operator",
            "• Hidden fatigue crack inside turret king post",
            "• Covered by steel guards and slew bearing",
            "• Routine yearly checks never stripped the turret",
            "• June 2024: fined 50,000 AUD plus costs",
        ],
        "SOURCE: WORKSAFE VICTORIA PROSECUTION (JUNE 2024)"
    )

    # SHOT 43: Outrigger load cone onto soil
    shots["43"] = wrap_html(
        "STABILITY PIVOT · 06:00",
        "Tires Leave the Ground. Four Pads Take All.",
        "GROUND BEARING",
        "#38BDF8",
        """<svg viewBox="0 0 1680 720" width="1680" height="720">
          <rect x="60" y="420" width="1560" height="250" fill="#1C1917" stroke="#57534E" stroke-width="3"/>
          <text x="1580" y="640" text-anchor="end" fill="#A8A29E" font-size="22" font-family="JetBrains Mono, monospace">SOIL LAYER</text>
          <!-- Force cone -->
          <polygon id="cone" points="780,380 900,380 1120,620 560,620" fill="#F59E0B" fill-opacity="0.22" stroke="#F59E0B" stroke-width="3" stroke-dasharray="10,8"/>
          <!-- Timber cribbing -->
          <rect x="660" y="388" width="360" height="32" rx="4" fill="#92400E" stroke="#F59E0B" stroke-width="3"/>
          <!-- Steel pad + hydraulic jack -->
          <rect x="780" y="352" width="120" height="36" rx="4" fill="#38BDF8"/>
          <rect x="815" y="130" width="50" height="222" rx="4" fill="#64748B" stroke="#38BDF8" stroke-width="4"/>
          <path d="M840 70 L840 120" stroke="#EF4444" stroke-width="14" stroke-linecap="round"/>
          <text x="840" y="55" text-anchor="middle" fill="#EF4444" font-size="26" font-weight="800">BOOM TORQUE ↓</text>
          <text x="840" y="520" text-anchor="middle" fill="#FDE68A" font-size="30" font-weight="800">PRESSURE SPREADS THROUGH SOIL</text>
        </svg>""",
        """
        const p = easeOut(t / 1.4);
        document.getElementById('cone').setAttribute('fill-opacity', (0.1 + 0.25*p).toFixed(2));
        """,
        "CRIBBING WIDENS FOOTPRINT — STILL FAILS IF SUBSOIL COLLAPSES"
    )

    # SHOT 46 & 48: Elizabeth NJ
    shots["46"] = wrap_html(
        "CASE 1 · ELIZABETH, NEW JERSEY",
        "Hidden Pipe Three Feet Under Soggy Soil",
        "FEB 12, 2020",
        "#EF4444",
        """<svg viewBox="0 0 1680 720" width="1680" height="720">
          <rect x="80" y="320" width="1520" height="330" fill="#1E293B" stroke="#334155" stroke-width="3"/>
          <rect x="80" y="320" width="1520" height="28" fill="#38BDF8" fill-opacity="0.3"/>
          <text x="140" y="380" fill="#BAE6FD" font-size="26" font-weight="800" font-family="JetBrains Mono, monospace">RAIN-SOAKED GROUND</text>
          <!-- Buried concrete pipe -->
          <circle id="pipe" cx="840" cy="510" r="78" fill="#0F172A" stroke="#94A3B8" stroke-width="14"/>
          <text x="840" y="518" text-anchor="middle" fill="#CBD5E1" font-size="22" font-weight="700">3 FT DEEP</text>
          <!-- Outrigger sinking -->
          <g id="jack">
            <rect x="700" y="286" width="280" height="34" rx="4" fill="#92400E" stroke="#F59E0B" stroke-width="3"/>
            <rect x="805" y="100" width="70" height="186" rx="6" fill="#38BDF8"/>
          </g>
          <text x="1220" y="230" fill="#FCA5A5" font-size="30" font-weight="800">ROY ROCK, LLC</text>
          <text x="1220" y="275" fill="#CBD5E1" font-size="24">Outrigger placed over unseen pipe</text>
        </svg>""",
        """
        const drop = easeOut((t - dur*0.42) / 1.1) * 58;
        document.getElementById('jack').setAttribute('transform', `translate(0,${drop.toFixed(1)}) rotate(${(drop*0.09).toFixed(2)}, 840, 300)`);
        const sq = 1 - (drop / 240);
        document.getElementById('pipe').setAttribute('stroke', drop > 5 ? '#EF4444' : '#94A3B8');
        document.getElementById('pipe').setAttribute('transform', `translate(840,510) scale(${(1+drop/450).toFixed(3)},${sq.toFixed(3)}) translate(-840,-510)`);
        """,
        "SOURCE: OSHRC DOCKET NO. 20-1212"
    )

    shots["48"] = wrap_html(
        "CASE 1 · OFFICIAL RULING",
        "OSHRC Docket 20-1212: Ground Responsibility",
        "$13,494 PROPOSED",
        "#EF4444",
        """<div class="panel" style="width:1420px;border-left:10px solid #EF4444;">
          <div style="font-family:JetBrains Mono,monospace;color:#EF4444;font-size:24px;font-weight:700;margin-bottom:20px;">SERIOUS · SECTION 5(a)(1) GENERAL DUTY CLAUSE</div>
          <div style="font-size:76px;font-family:JetBrains Mono,monospace;font-weight:800;margin-bottom:26px;">$13,494</div>
          <div style="font-size:30px;line-height:1.5;color:#E2E8F0;">Elizabeth, New Jersey · Feb 12, 2020. Judge affirmed that pump operators must match cribbing and pad placement to real ground bearing capacity, even when the general contractor chooses the spot.</div>
        </div>""",
        "document.querySelector('.panel').style.opacity = easeOut(t/0.5).toFixed(3);",
        "SOURCE: U.S. OSHRC DOCKET 20-1212"
    )

    # SHOT 50 & 52: Harvey Township / Litchfield MN
    shots["50"] = wrap_html(
        "CASE 2 · HARVEY TOWNSHIP, MINNESOTA",
        "Outrigger Base Failure Drops the Boom",
        "OCT 16, 2020",
        "#EF4444",
        """<div class="panel" style="width:1480px;border-top:8px solid #EF4444;">
          <div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:32px;">
            <div>
              <div style="font-family:JetBrains Mono,monospace;color:#F59E0B;font-size:24px;font-weight:700;">HIGHWAY 22 · NEAR LITCHFIELD, MN</div>
              <div style="font-size:52px;font-weight:800;margin-top:10px;">Stabilizing Platform Gave Way</div>
            </div>
            <div style="text-align:right;">
              <div class="kpi-num" style="color:#EF4444;">1 FATAL</div>
              <div style="font-size:24px;color:#FCA5A5;">1 critically injured</div>
            </div>
          </div>
          <div style="font-size:28px;color:#CBD5E1;line-height:1.5;">Meeker County Sheriff &amp; OSHA records confirm the concrete boom truck tipped onto two workers below when the outrigger base failed.</div>
        </div>""",
        "document.querySelector('.panel').style.transform = 'translateY(' + ((1-easeOut(t/0.5))*22).toFixed(1) + 'px)';",
        "SOURCE: MEEKER COUNTY SHERIFF / OSHA RECORDS"
    )

    shots["52"] = wrap_html(
        "ESCALATION LADDER",
        "From Weak Dirt to Trapped Pressure",
        "3 REAL CASES",
        "#F59E0B",
        """<div style="display:flex;gap:36px;width:100%;max-width:1680px;">
          <div class="panel" style="flex:1;border-top:6px solid #F59E0B;">
            <div style="color:#F59E0B;font-family:JetBrains Mono,monospace;font-size:20px;font-weight:700;">CASE 01 · NJ 2020</div>
            <div style="font-size:34px;font-weight:800;margin:14px 0;">Buried Pipe Tilt</div>
            <div class="kpi-lbl" style="font-size:22px;">Worker knocked unconscious · $13,494</div>
          </div>
          <div class="panel" style="flex:1;border-top:6px solid #EF4444;">
            <div style="color:#EF4444;font-family:JetBrains Mono,monospace;font-size:20px;font-weight:700;">CASE 02 · MN 2020</div>
            <div style="font-size:34px;font-weight:800;margin:14px 0;">Base Collapse</div>
            <div class="kpi-lbl" style="font-size:22px;">1 killed, 1 critical · Boom fell</div>
          </div>
          <div class="panel" id="c3" style="flex:1;border:3px solid #EF4444;background:rgba(127,29,29,0.28);">
            <div style="color:#FCA5A5;font-family:JetBrains Mono,monospace;font-size:20px;font-weight:700;">CASE 03 · CA 2022</div>
            <div style="font-size:34px;font-weight:800;margin:14px 0;">Live Air Inside Pipe</div>
            <div class="kpi-lbl" style="font-size:22px;color:#FECACA;">No weak soil. No weld crack.</div>
          </div>
        </div>""",
        """
        const pulse = 0.5 + 0.5 * Math.sin(t * 5);
        document.getElementById('c3').style.borderColor = `rgba(239,68,68,${(0.5+0.5*pulse).toFixed(2)})`;
        """,
        "OPEN MACHINERY · CASE PROGRESSION"
    )

    # SHOT 54 & 55: Air vs concrete deep physics
    shots["54"] = wrap_html(
        "FLUID PHYSICS",
        "Pure Wet Concrete Holds Almost No Spring Energy",
        "INCOMPRESSIBLE",
        "#38BDF8",
        """<svg viewBox="0 0 1680 680" width="1680" height="680">
          <rect x="180" y="210" width="1320" height="240" rx="20" fill="#1E293B" stroke="#38BDF8" stroke-width="6"/>
          <rect x="200" y="230" width="1120" height="200" fill="#64748B"/>
          <rect id="crack" x="1320" y="230" width="12" height="200" fill="#0D1117"/>
          <text x="760" y="340" text-anchor="middle" fill="#F8FAFC" font-size="38" font-weight="800">1 mm LEAK = PRESSURE DROPS INSTANTLY</text>
          <text x="840" y="545" text-anchor="middle" fill="#7DD3FC" font-size="28" font-family="JetBrains Mono, monospace">STORED ENERGY: MINIMAL</text>
        </svg>""",
        """
        const w = 6 + easeOut((t - 1.5)/2.0) * 28;
        document.getElementById('crack').setAttribute('width', w.toFixed(1));
        """,
        "LIQUID SLURRY BEHAVIOR UNDER CONFINEMENT"
    )

    shots["55"] = wrap_html(
        "STORED ENERGY",
        "Compressed Air Turns the Pipe Into a Cannon",
        "COMPRESSIBLE GAS",
        "#EF4444",
        """<svg viewBox="0 0 1680 680" width="1680" height="680">
          <rect x="140" y="210" width="1400" height="240" rx="20" fill="#1E293B" stroke="#EF4444" stroke-width="6"/>
          <path id="coil" d="" stroke="#F59E0B" stroke-width="14" fill="none" stroke-linecap="round"/>
          <rect id="slug" x="980" y="230" width="220" height="200" rx="10" fill="#64748B" stroke="#F8FAFC" stroke-width="3"/>
          <text x="1090" y="340" text-anchor="middle" fill="#F8FAFC" font-size="28" font-weight="800">CONCRETE</text>
          <text id="st" x="840" y="545" text-anchor="middle" fill="#FCA5A5" font-size="32" font-family="JetBrains Mono, monospace" font-weight="700">AIR PACKING ENERGY...</text>
        </svg>""",
        """
        const phase = t < dur*0.65 ? (t / (dur*0.65)) : -1;
        let sx = 980, airEnd = 970;
        if (phase >= 0) {
          sx = 980 - easeOut(phase)*120;
          airEnd = sx - 10;
          document.getElementById('st').textContent = 'COMPRESSING AIR → STORED SPRING ENERGY';
        } else {
          const rp = easeOut((t - dur*0.65)/0.55);
          sx = 860 + rp * 640;
          airEnd = sx - 10;
          document.getElementById('st').textContent = 'RELEASE → VIOLENT SLUG LAUNCH';
        }
        document.getElementById('slug').setAttribute('x', sx.toFixed(1));
        const x0 = 175, coils = 10;
        let d = `M ${x0} 330`;
        for (let i=1; i<=coils; i++) {
          const x = x0 + ((airEnd-x0)*(i-0.5))/coils;
          d += ` L ${x.toFixed(1)} ${i%2===0 ? 250 : 410}`;
        }
        d += ` L ${airEnd.toFixed(1)} 330`;
        document.getElementById('coil').setAttribute('d', d);
        """,
        "COMPRESSIBLE GAS EXPANSION PHYSICS"
    )

    # SHOT 62 & 63: Chico CA climax
    shots["62"] = wrap_html(
        "CASE 3 · CHICO, CALIFORNIA",
        "Struck With a Hammer While Pressurized",
        "OCT 21, 2022",
        "#EF4444",
        """<svg viewBox="0 0 1680 720" width="1680" height="720">
          <rect x="180" y="260" width="1320" height="190" rx="18" fill="#1E293B" stroke="#EF4444" stroke-width="6"/>
          <rect x="640" y="280" width="260" height="150" rx="8" fill="#475569" stroke="#F8FAFC" stroke-width="3"/>
          <text x="770" y="365" text-anchor="middle" fill="#F8FAFC" font-size="28" font-weight="800">PLUGGED</text>
          <text x="390" y="365" text-anchor="middle" fill="#F59E0B" font-size="30" font-family="JetBrains Mono, monospace" font-weight="800">LIVE AIR GAS →</text>
          <g id="hammer">
            <rect x="735" y="95" width="70" height="44" rx="6" fill="#EF4444"/>
            <rect x="760" y="30" width="20" height="80" rx="4" fill="#94A3B8"/>
          </g>
          <circle id="burst" cx="770" cy="260" r="0" fill="#F59E0B" fill-opacity="0.45" stroke="#EF4444" stroke-width="6"/>
          <text x="840" y="565" text-anchor="middle" fill="#FCA5A5" font-size="32" font-weight="800">STORED PNEUMATIC ENERGY RUPTURED THE STEEL PIPE</text>
        </svg>""",
        """
        const hitT = dur * 0.52;
        if (t < hitT) {
          const swing = Math.sin(t * 2.2) * 18;
          document.getElementById('hammer').setAttribute('transform', `translate(0,${(swing).toFixed(1)})`);
        } else {
          const bp = easeOut((t - hitT) / 0.6);
          document.getElementById('hammer').setAttribute('transform', `translate(0,118)`);
          document.getElementById('burst').setAttribute('r', (bp * 210).toFixed(1));
          document.getElementById('burst').setAttribute('opacity', (1 - bp * 0.65).toFixed(2));
        }
        """,
        "SOURCE: CAL/OSHA INCIDENT INVESTIGATION · CHICO, CA (2022-10-21)"
    )

    shots["63"] = wrap_html(
        "CASE 3 · CAL/OSHA CITATION",
        "Title 8 Violations and Final Penalty",
        "$18,910 FINAL",
        "#EF4444",
        """<div class="panel" style="width:1460px;border-left:10px solid #EF4444;">
          <div style="font-family:JetBrains Mono,monospace;color:#EF4444;font-size:24px;font-weight:700;">CAL/OSHA TITLE 8 · §3203(a)(7) &amp; §3328(a)(2)</div>
          <div style="display:flex;gap:80px;margin:34px 0;">
            <div>
              <div style="color:#94A3B8;font-size:22px;">INITIAL PROPOSED</div>
              <div class="kpi-num" style="color:#CBD5E1;">$30,375</div>
            </div>
            <div>
              <div style="color:#FCA5A5;font-size:22px;">FINAL RECORD</div>
              <div class="kpi-num" style="color:#EF4444;">$18,910</div>
            </div>
          </div>
          <div style="font-size:28px;color:#E2E8F0;line-height:1.5;">Hazard training and running pressurized equipment outside safe limits. Never hammer, cut, or open a concrete pump line until all trapped air pressure is fully bled off.</div>
        </div>""",
        "document.querySelector('.panel').style.opacity = easeOut(t/0.5).toFixed(3);",
        "SOURCE: CAL/OSHA ENFORCEMENT RECORD (CHICO, CA)"
    )

    # SHOT 71 & 72: MRF binge loop
    shots["71"] = wrap_html(
        "NEXT INSIDE OPEN MACHINERY",
        "Where One Hidden Battery Stops a Whole Plant",
        "RECYCLING MRF",
        "#F59E0B",
        """<svg viewBox="0 0 1680 680" width="1680" height="680">
          <rect x="80" y="340" width="1520" height="58" rx="28" fill="#1E293B" stroke="#38BDF8" stroke-width="4"/>
          <g id="items">
            <rect x="200" y="292" width="70" height="48" rx="6" fill="#38BDF8"/>
            <rect x="500" y="280" width="54" height="60" rx="10" fill="#94A3B8"/>
            <rect id="cell" x="800" y="302" width="58" height="36" rx="6" fill="#EF4444" stroke="#FEF08A" stroke-width="4"/>
            <rect x="1100" y="288" width="90" height="52" rx="6" fill="#475569"/>
          </g>
          <rect x="1280" y="160" width="220" height="180" rx="16" fill="#0F172A" stroke="#F59E0B" stroke-width="4"/>
          <text x="1390" y="260" text-anchor="middle" fill="#F59E0B" font-size="24" font-weight="800">SORTER</text>
          <text x="840" y="510" text-anchor="middle" fill="#FCA5A5" font-size="32" font-weight="800">SPINNING SCREENS · MAGNETS · AIR JETS · 1 HIDDEN CELL</text>
        </svg>""",
        """
        const dx = (t * 140) % 1400;
        document.getElementById('items').setAttribute('transform', `translate(${(dx - 200).toFixed(1)},0)`);
        const g = 0.5 + 0.5 * Math.sin(t * 8);
        document.getElementById('cell').setAttribute('stroke-opacity', (0.4 + 0.6*g).toFixed(2));
        """,
        "OPEN MACHINERY · NEXT EPISODE"
    )

    shots["72"] = wrap_html(
        "VERIFIED FIRE DATA",
        "Why Recycling Plants Are Catching Fire",
        "EPA + FIRE ROVER",
        "#EF4444",
        """<div style="display:flex;gap:48px;width:100%;max-width:1680px;">
          <div class="panel" style="flex:1;border-top:8px solid #F59E0B;">
            <div style="color:#F59E0B;font-family:JetBrains Mono,monospace;font-size:22px;font-weight:700;">U.S. EPA 530-R-26-007 (2013–2024)</div>
            <div id="e-num" class="kpi-num" style="font-size:92px;color:#F8FAFC;margin:20px 0;">966</div>
            <div class="kpi-lbl" style="font-size:26px;">known or likely lithium battery fires across 228 facilities and trucks</div>
          </div>
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;">
            <div style="color:#EF4444;font-family:JetBrains Mono,monospace;font-size:22px;font-weight:700;">NORTH AMERICA · 2025 RECORD</div>
            <div id="f-num" class="kpi-num" style="font-size:92px;color:#EF4444;margin:20px 0;">448</div>
            <div class="kpi-lbl" style="font-size:26px;">publicly reported fires in one year — watch the sorting plant next</div>
          </div>
        </div>""",
        """
        const p = easeOut(t / (dur * 0.5));
        document.getElementById('e-num').textContent = Math.round(966 * p).toLocaleString('en-US');
        document.getElementById('f-num').textContent = Math.round(448 * p).toLocaleString('en-US');
        """,
        "SOURCES: U.S. EPA 530-R-26-007 · FIRE ROVER / RESOURCE RECYCLING"
    )

    return shots


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    out = pathlib.Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    shots = build_shots()
    for sid, html in shots.items():
        (out / f"S{sid}.html").write_text(html, encoding="utf-8")
    print(f"V4 HTML generated: {len(shots)} shots -> {out}")


if __name__ == "__main__":
    main()
