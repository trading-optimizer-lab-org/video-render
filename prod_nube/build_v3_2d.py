"""Generates ALL 31 animated dark-slate 1920x1080 HTML/SVG cards + 15 transparent FLOW+2D callout overlays for V3 (Concrete Mixer Truck).
ZERO AI labels on screen (dec-6040b57a35bf). Style: Mustard / DesignLimits8 / Animagraffs.
"""
from __future__ import annotations
import argparse, pathlib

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
.ftr { position: absolute; bottom: 32px; left: 74px; right: 74px; display: flex; justify-content: space-between; align-items: center; font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; font-size: 16px; color: rgba(148,163,184,0.68); letter-spacing: .08em; }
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
  if(bg){{const bx=(50+Math.sin(t*0.45)*22).toFixed(1),by=(42+Math.cos(t*0.35)*16).toFixed(1);bg.style.backgroundImage='radial-gradient(circle at '+bx+'% '+by+'%, rgba(56,189,248,0.11) 0%, rgba(13,17,23,0) 64%), linear-gradient(rgba(148,163,184,0.065) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.065) 1px, transparent 1px)';bg.style.backgroundPosition='0px 0px, '+(t*16).toFixed(1)+'px '+(t*10).toFixed(1)+'px, '+(t*16).toFixed(1)+'px '+(t*10).toFixed(1)+'px';}}
  const stg=document.querySelector('.stage');
  if(stg){{const sc=1.0+clamp(p,0,1)*0.068;stg.style.transform='scale('+sc.toFixed(4)+')';stg.style.transformOrigin='50% 50%';}}
  {js}
}};
window.setFrame(0,10,0);
</script></body></html>"""


def overlay_html(label: str, sub: str, accent: str, pos: str = "bl", extra_svg: str = "") -> str:
    pos_css = {
        "bl": "bottom:74px;left:72px;",
        "tl": "top:68px;left:72px;",
        "tr": "top:68px;right:72px;",
        "br": "bottom:74px;right:72px;",
    }[pos]
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0;}}
html,body{{width:1920px;height:1080px;overflow:hidden;background:transparent;font-family:'Inter','DejaVu Sans',sans-serif;}}
.card{{position:absolute;{pos_css}display:flex;align-items:center;gap:16px;padding:18px 26px;background:rgba(13,17,23,0.82);border:1.5px solid rgba(148,163,184,0.28);border-radius:12px;box-shadow:0 12px 32px rgba(0,0,0,0.45);}}
.bar{{width:7px;height:52px;border-radius:4px;background:{accent};}}
.lbl{{font-family:'JetBrains Mono','DejaVu Sans Mono',monospace;font-size:32px;font-weight:800;color:#F8FAFC;letter-spacing:0.04em;}}
.sub{{font-size:20px;color:#CBD5E1;margin-top:2px;}}
</style></head><body>{extra_svg}<div class="card"><div class="bar"></div><div><div class="lbl">{label}</div><div class="sub">{sub}</div></div></div></body></html>"""


def build_cards() -> dict[str, str]:
    C: dict[str, str] = {}
    # S07 Clock pivot (0:25)
    C["07"] = page("CHEMICAL CLOCK · 00:25", "90 Minutes or 300 Revolutions", "ASTM C94", "#EF4444",
        """<svg viewBox="0 0 1600 660" width="1600" height="660">
          <circle cx="520" cy="330" r="220" fill="#0F172A" stroke="#334155" stroke-width="26"/>
          <circle id="arc1" cx="520" cy="330" r="220" fill="none" stroke="#EF4444" stroke-width="26" stroke-dasharray="1382" stroke-dashoffset="1382" transform="rotate(-90 520 330)"/>
          <text x="520" y="340" text-anchor="middle" fill="#F8FAFC" font-size="88" font-family="JetBrains Mono,monospace" font-weight="800" id="tval">90m</text>
          <text x="520" y="400" text-anchor="middle" fill="#94A3B8" font-size="24" font-weight="700">DISCHARGE LIMIT</text>
          <circle cx="1080" cy="330" r="220" fill="#0F172A" stroke="#334155" stroke-width="26"/>
          <circle id="arc2" cx="1080" cy="330" r="220" fill="none" stroke="#F59E0B" stroke-width="26" stroke-dasharray="1382" stroke-dashoffset="1382" transform="rotate(-90 1080 330)"/>
          <text x="1080" y="340" text-anchor="middle" fill="#F8FAFC" font-size="88" font-family="JetBrains Mono,monospace" font-weight="800" id="rval">300</text>
          <text x="1080" y="400" text-anchor="middle" fill="#94A3B8" font-size="24" font-weight="700">DRUM REVOLUTIONS</text>
        </svg>""",
        "const q=easeOut(t/(dur*0.75));document.getElementById('arc1').setAttribute('stroke-dashoffset',(1382*(1-q)).toFixed(1));document.getElementById('arc2').setAttribute('stroke-dashoffset',(1382*(1-q)).toFixed(1));document.getElementById('tval').textContent=Math.round(90*q)+'m';document.getElementById('rval').textContent=Math.round(300*q);",
        "BENCHMARK: ASTM C94 / C94M READY-MIXED CONCRETE")
    # S18 Weight stack
    C["18"] = page("MASS BREAKDOWN", "How One Order Hits 60,500–70,500 lbs", "10 YD³ LOAD", "#F59E0B",
        """<div style="width:1540px;display:flex;flex-direction:column;gap:28px;">
          <div><div style="display:flex;justify-content:space-between;font-size:26px;font-weight:700;margin-bottom:8px;"><span>1 Cubic Foot Wet Concrete</span><span style="color:#38BDF8;font-family:JetBrains Mono,monospace;">~150 lb</span></div><div style="height:40px;background:#1E293B;border-radius:10px;overflow:hidden;"><div id="b1" style="height:100%;width:0%;background:#38BDF8;"></div></div></div>
          <div><div style="display:flex;justify-content:space-between;font-size:26px;font-weight:700;margin-bottom:8px;"><span>1 Cubic Yard (27 ft³)</span><span style="color:#38BDF8;font-family:JetBrains Mono,monospace;">~4,050 lb</span></div><div style="height:40px;background:#1E293B;border-radius:10px;overflow:hidden;"><div id="b2" style="height:100%;width:0%;background:#38BDF8;"></div></div></div>
          <div><div style="display:flex;justify-content:space-between;font-size:26px;font-weight:700;margin-bottom:8px;"><span>10-Yard Concrete Batch</span><span style="color:#F59E0B;font-family:JetBrains Mono,monospace;">~40,500 lb</span></div><div style="height:48px;background:#1E293B;border-radius:10px;overflow:hidden;"><div id="b3" style="height:100%;width:0%;background:#F59E0B;"></div></div></div>
          <div><div style="display:flex;justify-content:space-between;font-size:26px;font-weight:700;margin-bottom:8px;"><span>Total Truck + Load (GVW)</span><span style="color:#EF4444;font-family:JetBrains Mono,monospace;">60,500–70,500 lb</span></div><div style="height:56px;background:#1E293B;border-radius:10px;overflow:hidden;"><div id="b4" style="height:100%;width:0%;background:#EF4444;"></div></div></div>
        </div>""",
        "const q=easeOut(t/(dur*0.72));document.getElementById('b1').style.width=(q*14).toFixed(1)+'%';document.getElementById('b2').style.width=(q*26).toFixed(1)+'%';document.getElementById('b3').style.width=(q*62).toFixed(1)+'%';document.getElementById('b4').style.width=(q*96).toFixed(1)+'%';",
        "OPEN MACHINERY · TYPICAL 10-YARD TRANSIT MIXER")
    # S22 Hydration chemistry
    C["22"] = page("CHEMISTRY · NOT DRYING", "Hydration Locks Rock & Releases Heat", "EXOTHERMIC", "#F59E0B",
        """<svg viewBox="0 0 1640 660" width="1640" height="660">
          <rect x="120" y="210" width="320" height="220" rx="22" fill="#1E293B" stroke="#38BDF8" stroke-width="5"/>
          <text x="280" y="310" text-anchor="middle" fill="#7DD3FC" font-size="42" font-weight="800">H₂O</text>
          <text x="280" y="362" text-anchor="middle" fill="#CBD5E1" font-size="24">Mixing Water</text>
          <text x="515" y="340" text-anchor="middle" fill="#F59E0B" font-size="72" font-weight="800">+</text>
          <rect x="590" y="210" width="340" height="220" rx="22" fill="#1E293B" stroke="#94A3B8" stroke-width="5"/>
          <text x="760" y="310" text-anchor="middle" fill="#F8FAFC" font-size="40" font-weight="800">CEMENT</text>
          <text x="760" y="362" text-anchor="middle" fill="#CBD5E1" font-size="24">Silicate Minerals</text>
          <text x="1005" y="340" text-anchor="middle" fill="#F59E0B" font-size="68" font-weight="800">→</text>
          <rect x="1080" y="180" width="440" height="280" rx="22" fill="#1E293B" stroke="#EF4444" stroke-width="6"/>
          <g id="crys" stroke="#F59E0B" stroke-width="6" stroke-linecap="round">
            <line x1="1200" y1="260" x2="1320" y2="320"/><line x1="1320" y1="250" x2="1240" y2="360"/>
            <line x1="1260" y1="230" x2="1400" y2="350"/><line x1="1380" y1="240" x2="1220" y2="340"/>
          </g>
          <text x="1300" y="420" text-anchor="middle" fill="#FCA5A5" font-size="28" font-weight="800">CRYSTAL BONDS + HEAT</text>
        </svg>""",
        "const s=0.8+0.2*easeOut(t/(dur*0.6));document.getElementById('crys').style.opacity=s.toFixed(2);",
        "CONCRETE HARDENS BY HYDRATION — NOT EVAPORATION")
    # S24 Water trap
    C["24"] = page("WATER-TO-CEMENT RATIO", "Extra Water on Site Leaves Weak Voids", "STRENGTH DROP", "#EF4444",
        """<div style="display:flex;gap:100px;align-items:flex-end;height:520px;justify-content:center;width:100%;">
          <div style="text-align:center;width:320px;"><div style="font-family:JetBrains Mono,monospace;font-size:38px;font-weight:800;color:#38BDF8;">DESIGN RATIO</div><div id="w1" style="height:0px;background:#38BDF8;border-radius:14px 14px 0 0;margin-top:18px;"></div><div style="font-size:26px;font-weight:700;margin-top:16px;">Dense Matrix · High PSI</div></div>
          <div style="text-align:center;width:320px;"><div style="font-family:JetBrains Mono,monospace;font-size:38px;font-weight:800;color:#EF4444;">+ EXTRA WATER</div><div id="w2" style="height:0px;background:#EF4444;border-radius:14px 14px 0 0;margin-top:18px;"></div><div style="font-size:26px;font-weight:700;margin-top:16px;">Capillary Voids · Weaker</div></div>
        </div>""",
        "const q=easeOut(t/(dur*0.65));document.getElementById('w1').style.height=(q*360).toFixed(1)+'px';document.getElementById('w2').style.height=(q*225).toFixed(1)+'px';",
        "OPEN MACHINERY · EXCESS MIX WATER COMPROMISES STRENGTH")
    # S29 Archimedes spiral unwrapped
    C["29"] = page("DRUM GEOMETRY · UNWRAPPED", "Two Continuous Welded Helical Ribbons", "ZERO SHAFT", "#F59E0B",
        """<svg viewBox="0 0 1640 620" width="1640" height="620">
          <rect x="120" y="130" width="1400" height="360" rx="14" fill="#1E293B" stroke="#38BDF8" stroke-width="5"/>
          <path id="h1" d="M140 460 Q480 180 820 460 T1500 180" fill="none" stroke="#F59E0B" stroke-width="20" stroke-linecap="round" stroke-dasharray="1900" stroke-dashoffset="1900"/>
          <path id="h2" d="M140 200 Q480 480 820 200 T1500 460" fill="none" stroke="#FDE68A" stroke-width="14" stroke-linecap="round" stroke-dasharray="1900" stroke-dashoffset="1900"/>
          <text x="200" y="550" fill="#94A3B8" font-size="24" font-weight="800">← FRONT NOSE (CLOSED)</text>
          <text x="1180" y="550" fill="#94A3B8" font-size="24" font-weight="800">REAR MOUTH (OPEN) →</text>
        </svg>""",
        "const q=easeOut(t/(dur*0.75));document.getElementById('h1').setAttribute('stroke-dashoffset',(1900*(1-q)).toFixed(1));document.getElementById('h2').setAttribute('stroke-dashoffset',(1900*(1-q)).toFixed(1));",
        "ARCHIMEDES SPIRAL WELDED DIRECTLY TO INNER STEEL WALL")
    # S32 Rotation reversal pivot (3:00)
    C["32"] = page("RE-ENGAGEMENT PIVOT · 03:00", "One Direction Reversal Runs the Entire Truck", "NO GATES", "#F59E0B",
        """<svg viewBox="0 0 1640 620" width="1640" height="620">
          <g transform="translate(460,300)"><circle r="190" fill="#0F172A" stroke="#38BDF8" stroke-width="14"/><path id="cw" d="M-90 -110 A140 140 0 1 1 90 110" fill="none" stroke="#38BDF8" stroke-width="16" stroke-linecap="round"/><text y="12" text-anchor="middle" fill="#7DD3FC" font-size="40" font-weight="800">CW</text><text y="60" text-anchor="middle" fill="#CBD5E1" font-size="24" font-weight="700">CHARGE &amp; MIX</text></g>
          <g transform="translate(1180,300)"><circle r="190" fill="#0F172A" stroke="#F59E0B" stroke-width="14"/><path id="ccw" d="M90 -110 A140 140 0 1 0 -90 110" fill="none" stroke="#F59E0B" stroke-width="16" stroke-linecap="round"/><text y="12" text-anchor="middle" fill="#FDE68A" font-size="40" font-weight="800">CCW</text><text y="60" text-anchor="middle" fill="#CBD5E1" font-size="24" font-weight="700">DISCHARGE OUT</text></g>
        </svg>""",
        "document.getElementById('cw').setAttribute('transform','rotate('+(t*48).toFixed(1)+')');document.getElementById('ccw').setAttribute('transform','rotate('+(-t*48).toFixed(1)+')');",
        "VIEWED FROM REAR DISCHARGE MOUTH")
    # S37 PTO closed loop
    C["37"] = page("HYDROSTATIC DRIVETRAIN", "Diesel Engine → PTO → Closed Oil Loop", "NO CHAINS", "#38BDF8",
        """<svg viewBox="0 0 1640 540" width="1640" height="540">
          <g font-family="Inter,sans-serif" font-weight="800" text-anchor="middle">
            <rect x="60" y="190" width="250" height="140" rx="16" fill="#1E293B" stroke="#94A3B8" stroke-width="5"/><text x="185" y="255" fill="#F8FAFC" font-size="26">DIESEL</text><text x="185" y="292" fill="#94A3B8" font-size="22">ENGINE</text>
            <rect x="380" y="190" width="210" height="140" rx="16" fill="#1E293B" stroke="#38BDF8" stroke-width="5"/><text x="485" y="255" fill="#7DD3FC" font-size="26">PTO</text><text x="485" y="292" fill="#CBD5E1" font-size="20">SHAFT</text>
            <rect x="660" y="190" width="260" height="140" rx="16" fill="#1E293B" stroke="#F59E0B" stroke-width="5"/><text x="790" y="255" fill="#FDE68A" font-size="26">HYDRAULIC</text><text x="790" y="292" fill="#CBD5E1" font-size="20">PUMP</text>
            <rect x="990" y="190" width="260" height="140" rx="16" fill="#1E293B" stroke="#F59E0B" stroke-width="5"/><text x="1120" y="255" fill="#FDE68A" font-size="26">CLOSED</text><text x="1120" y="292" fill="#CBD5E1" font-size="20">OIL LOOP</text>
            <rect x="1320" y="190" width="260" height="140" rx="16" fill="#1E293B" stroke="#EF4444" stroke-width="5"/><text x="1450" y="255" fill="#FCA5A5" font-size="26">MOTOR +</text><text x="1450" y="292" fill="#CBD5E1" font-size="20">GEARBOX</text>
          </g>
          <path id="flow" d="M310 260 L1320 260" stroke="#F59E0B" stroke-width="6" stroke-dasharray="18,14" opacity="0.65"/>
        </svg>""",
        "document.getElementById('flow').setAttribute('stroke-dashoffset',(-t*90).toFixed(1));",
        "OPEN MACHINERY · CLOSED HYDROSTATIC MIXER DRIVE")
    # S39 Pressure gauge
    C["39"] = page("HYDRAULIC PRESSURE", "Steady Mix vs Peak Relief Cap", "400–420 BAR", "#EF4444",
        """<svg viewBox="0 0 1600 660" width="1600" height="660">
          <path d="M400 500 A400 400 0 0 1 1200 500" fill="none" stroke="#1E293B" stroke-width="48"/>
          <path d="M480 280 A400 400 0 0 1 820 100" fill="none" stroke="#38BDF8" stroke-width="48"/>
          <path d="M1010 160 A400 400 0 0 1 1200 500" fill="none" stroke="#EF4444" stroke-width="48"/>
          <g id="nd" transform="translate(800,500) rotate(-60)"><line x1="0" y1="0" x2="0" y2="-330" stroke="#F59E0B" stroke-width="14" stroke-linecap="round"/><circle r="26" fill="#F8FAFC"/></g>
          <text x="530" y="185" text-anchor="middle" fill="#7DD3FC" font-size="28" font-weight="800">1,500–2,500 PSI</text>
          <text x="1150" y="185" text-anchor="middle" fill="#FCA5A5" font-size="28" font-weight="800">4,000–6,000 PSI CAP</text>
        </svg>""",
        "const a=-65+easeOut(t/(dur*0.75))*138;document.getElementById('nd').setAttribute('transform','translate(800,500) rotate('+a.toFixed(1)+')');",
        "NORMAL STEADY MIX vs HEAVY-DUTY RELIEF VALVE SETTING")
    # S41 Relief valve
    C["41"] = page("OVERLOAD PROTECTION", "Cross-Port Relief Valve Prevents Burst", "SAFETY GATE", "#F59E0B",
        """<svg viewBox="0 0 1600 620" width="1600" height="620">
          <rect x="200" y="250" width="1200" height="120" rx="18" fill="#1E293B" stroke="#38BDF8" stroke-width="6"/>
          <rect id="gate" x="760" y="160" width="80" height="160" rx="10" fill="#EF4444"/>
          <text x="800" y="500" text-anchor="middle" fill="#FDE68A" font-size="32" font-weight="800">OPENS AT 4,000–6,000 PSI TO BYPASS EXCESS PRESSURE</text>
        </svg>""",
        "const lift=t>dur*0.42?easeOut((t-dur*0.42)/0.6)*90:0;document.getElementById('gate').setAttribute('y',(160-lift).toFixed(1));",
        "PROTECTING HOSES, SHAFTS &amp; DRUM NOSE")
    # S43 Planetary 100:1
    C["43"] = page("TORQUE MULTIPLICATION", "100:1 Planetary Gearbox Drops Speed", "35K–45K LB-FT", "#F59E0B",
        """<svg viewBox="0 0 1640 620" width="1640" height="620">
          <g transform="translate(820,310)">
            <circle r="220" fill="#0F172A" stroke="#38BDF8" stroke-width="24" stroke-dasharray="32,14"/>
            <g id="planets"><circle cx="0" cy="-120" r="64" fill="#1E293B" stroke="#F59E0B" stroke-width="10"/><circle cx="104" cy="60" r="64" fill="#1E293B" stroke="#F59E0B" stroke-width="10"/><circle cx="-104" cy="60" r="64" fill="#1E293B" stroke="#F59E0B" stroke-width="10"/></g>
            <circle id="sun" r="56" fill="#EF4444" stroke="#FEF08A" stroke-width="6"/>
          </g>
          <text x="260" y="320" text-anchor="middle" fill="#FCA5A5" font-size="36" font-family="JetBrains Mono,monospace" font-weight="800">1,200 RPM IN</text>
          <text x="1380" y="320" text-anchor="middle" fill="#FDE68A" font-size="36" font-family="JetBrains Mono,monospace" font-weight="800">~12 RPM OUT</text>
        </svg>""",
        "document.getElementById('planets').setAttribute('transform','rotate('+(t*16).toFixed(1)+')');document.getElementById('sun').setAttribute('transform','rotate('+(t*240).toFixed(1)+')');",
        "MULTI-STAGE PLANETARY REDUCTION (~100:1)")
    # S48..S54 ASTM / 300 revs / RPM zones / Retarder
    C["48"] = page("ASTM C94 TIMELINE", "Every Drive Part Serves One Chemical Clock", "BENCHMARK", "#38BDF8",
        """<div style="width:1520px;">
          <div style="height:26px;background:#1E293B;border-radius:14px;overflow:hidden;margin-bottom:36px;"><div id="tl" style="height:100%;width:0%;background:linear-gradient(90deg,#38BDF8,#F59E0B,#EF4444);"></div></div>
          <div style="display:flex;justify-content:space-between;font-size:26px;font-weight:800;"><span>00:00 Water Hits Cement</span><span style="color:#F59E0B;">70–100 Mixing Revs</span><span style="color:#EF4444;">90 min / 300 Revs</span></div>
        </div>""",
        "document.getElementById('tl').style.width=(easeOut(t/(dur*0.75))*100).toFixed(1)+'%';",
        "HISTORICAL ASTM C94 READY-MIX LIMIT")
    C["50"] = page("DUAL CUTOFF RULE", "Whichever Limit Arrives First", "HARD STOP", "#EF4444",
        """<div style="width:1520px;display:flex;flex-direction:column;gap:42px;">
          <div class="panel" style="border-left:10px solid #EF4444;">
            <div style="display:flex;justify-content:space-between;font-size:30px;font-weight:800;margin-bottom:16px;"><span>ELAPSED TIME (HOT DAY)</span><span style="color:#EF4444;font-family:JetBrains Mono,monospace;" id="dt1">0 / 90 min</span></div>
            <div style="height:44px;background:#1E293B;border-radius:12px;overflow:hidden;"><div id="db1" style="height:100%;width:0%;background:#EF4444;"></div></div>
          </div>
          <div class="panel" style="border-left:10px solid #F59E0B;">
            <div style="display:flex;justify-content:space-between;font-size:30px;font-weight:800;margin-bottom:16px;"><span>DRUM REVOLUTIONS (TRAFFIC JAM)</span><span style="color:#F59E0B;font-family:JetBrains Mono,monospace;" id="dt2">0 / 300 revs</span></div>
            <div style="height:44px;background:#1E293B;border-radius:12px;overflow:hidden;"><div id="db2" style="height:100%;width:0%;background:#F59E0B;"></div></div>
          </div>
        </div>""",
        "const q1=easeOut(t/(dur*0.6));const q2=easeOut(t/(dur*0.8));document.getElementById('db1').style.width=(q1*100).toFixed(1)+'%';document.getElementById('db2').style.width=(q2*82).toFixed(1)+'%';document.getElementById('dt1').textContent=Math.round(90*q1)+' / 90 min';document.getElementById('dt2').textContent=Math.round(246*q2)+' / 300 revs';",
        "BENCHMARK: ASTM C94 / C94M — FIRST LIMIT TRIGGERS REJECTION")
    C["52"] = page("ROTATION SPEED ZONES", "High Blend Speed vs Low Transit Agitation", "RPM SHIFT", "#38BDF8",
        """<div style="display:flex;gap:64px;width:100%;max-width:1480px;">
          <div class="panel" style="flex:1;border-top:8px solid #F59E0B;text-align:center;"><div style="font-family:JetBrains Mono,monospace;font-size:84px;font-weight:800;color:#F59E0B;">12–18</div><div style="font-size:28px;color:#E2E8F0;margin-top:10px;">RPM · Batch Plant Mixing</div></div>
          <div class="panel" style="flex:1;border-top:8px solid #38BDF8;text-align:center;"><div style="font-family:JetBrains Mono,monospace;font-size:84px;font-weight:800;color:#38BDF8;">2–4</div><div style="font-size:28px;color:#E2E8F0;margin-top:10px;">RPM · Highway Agitation</div></div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.3)/0.45).toFixed(2));",
        "EXTRA TURNS ADD FRICTION HEAT &amp; ACCELERATE SETTING")
    # S54 Set retarder curve (clear label offset + X/Y axis units!)
    C["54"] = page("ADMIXTURE CHEMISTRY", "Set Retarders Buy Time Without Weakening", "SLOW HYDRATION", "#38BDF8",
        """<svg viewBox="0 0 1600 620" width="1600" height="620">
          <line x1="160" y1="490" x2="1480" y2="490" stroke="#94A3B8" stroke-width="5"/>
          <line x1="160" y1="90" x2="160" y2="490" stroke="#94A3B8" stroke-width="5"/>
          <text x="1480" y="542" text-anchor="end" fill="#CBD5E1" font-size="24" font-family="JetBrains Mono,monospace" font-weight="700">ELAPSED TIME (MINUTES) →</text>
          <text x="135" y="108" text-anchor="end" fill="#CBD5E1" font-size="22" font-family="JetBrains Mono,monospace" font-weight="700" transform="rotate(-90 135 108)">STRENGTH ↑</text>
          <path id="c_hot" d="M160 480 Q560 455 860 190 T1460 160" fill="none" stroke="#EF4444" stroke-width="11"/>
          <path id="c_ret" d="M160 480 Q780 475 1130 290 T1460 205" fill="none" stroke="#38BDF8" stroke-width="11"/>
          <rect x="645" y="88" width="380" height="46" rx="8" fill="#0D1117" fill-opacity="0.92" stroke="#EF4444" stroke-width="2.5"/>
          <text x="835" y="120" text-anchor="middle" fill="#FCA5A5" font-size="24" font-weight="800">HOT / UNTREATED SET</text>
          <rect x="1085" y="346" width="350" height="46" rx="8" fill="#0D1117" fill-opacity="0.92" stroke="#38BDF8" stroke-width="2.5"/>
          <text x="1260" y="378" text-anchor="middle" fill="#7DD3FC" font-size="24" font-weight="800">WITH SET RETARDER</text>
        </svg>""",
        "document.querySelector('svg').style.opacity=easeOut(t/0.4).toFixed(2);",
        "CHEMICAL ADMIXTURES DELAY CRYSTAL GROWTH")
    # S58 Slosh physics + S60 CG shift
    C["58"] = page("ROLLOVER PHYSICS · CROSS-SECTION", "Live Liquid Slosh Climbs the Rotating Wall", "OFF-CENTER CG", "#EF4444",
        """<svg viewBox="0 0 1600 640" width="1600" height="640">
          <circle cx="800" cy="320" r="240" fill="#1E293B" stroke="#38BDF8" stroke-width="10"/>
          <path id="slosh" d="M600 410 A220 220 0 0 0 1020 350 L980 230 Q800 350 600 410 Z" fill="#F59E0B" fill-opacity="0.82"/>
          <line x1="800" y1="320" x2="1050" y2="260" stroke="#EF4444" stroke-width="10" stroke-linecap="round"/>
          <text x="1120" y="255" fill="#FCA5A5" font-size="28" font-weight="800">CENTRIFUGAL FORCE →</text>
        </svg>""",
        "const r=Math.sin(t*1.6)*10;document.getElementById('slosh').setAttribute('transform','rotate('+r.toFixed(1)+' 800 320)');",
        "ROTATION + CURVE STACK MASS HIGH &amp; SIDEWAYS")
    C["60"] = page("TIPPING THRESHOLD", "Center of Gravity Crosses Tire Footprint", "ROLLOVER RISK", "#EF4444",
        """<svg viewBox="0 0 1600 640" width="1600" height="640">
          <line x1="280" y1="510" x2="1320" y2="510" stroke="#64748B" stroke-width="8"/>
          <rect x="640" y="450" width="76" height="60" rx="8" fill="#334155"/><rect x="884" y="450" width="76" height="60" rx="8" fill="#334155"/>
          <g id="cg"><circle cx="800" cy="210" r="28" fill="#EF4444" stroke="#FEF08A" stroke-width="6"/><line x1="800" y1="210" x2="800" y2="510" stroke="#EF4444" stroke-width="6" stroke-dasharray="14,10"/></g>
          <text x="1110" y="420" fill="#FCA5A5" font-size="28" font-weight="800">OUTSIDE TRACK WIDTH</text>
        </svg>""",
        "const dx=easeOut(t/(dur*0.75))*190;document.getElementById('cg').setAttribute('transform','translate('+dx.toFixed(1)+',0)');",
        "20 TONS LIQUID MASS + HIGH DRUM HEIGHT")
    # S64, S67, S68 La Honda CA
    C["64"] = page("DOCUMENTED CASE · OSHA FY2012", "La Honda, California — October 12, 2011", "GRANITEROCK", "#EF4444",
        """<div class="panel" style="width:1460px;border-left:10px solid #EF4444;">
          <div style="font-family:JetBrains Mono,monospace;font-size:24px;color:#EF4444;font-weight:700;">OCTOBER 12, 2011 · STEEP COASTAL TERRAIN</div>
          <div style="font-size:58px;font-weight:800;margin:20px 0;">Loaded Concrete Mixer Truck Rollover</div>
          <div style="font-size:30px;color:#CBD5E1;">Graniterock · Recorded in federal OSHA Fatality &amp; Catastrophe Log (FY2012)</div>
        </div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.45).toFixed(3);",
        "SOURCE: FEDERAL OSHA FATALITY LOG (FY2012)")
    C["67"] = page("OSHA FY2012 RECORD", "Loaded Mixer Rollover", "1 FATALITY", "#EF4444",
        """<div class="panel" style="width:1300px;text-align:center;border-top:8px solid #EF4444;"><div style="font-family:JetBrains Mono,monospace;font-size:108px;font-weight:800;color:#EF4444;">1 FATALITY</div><div style="font-size:32px;color:#CBD5E1;margin-top:16px;">Driver lost life inside the cab · La Honda, CA (2011-10-12)</div></div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.4).toFixed(3);",
        "SOURCE: OSHA FY2012 FATALITY LOG")
    C["68"] = page("THREE ROLLOVER MULTIPLIERS", "Zero Margin Once 40,000 lb Tips", "PHYSICS SUMMARY", "#F59E0B",
        """<div style="display:flex;gap:38px;width:100%;max-width:1620px;">
          <div class="panel" style="flex:1;border-top:8px solid #F59E0B;text-align:center;"><div style="font-size:40px;font-weight:800;color:#F59E0B;">HIGH CG</div><div style="font-size:26px;color:#CBD5E1;margin-top:16px;">Mass sits high above frame rails</div></div>
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;text-align:center;"><div style="font-size:40px;font-weight:800;color:#EF4444;">LIVE LIQUID</div><div style="font-size:26px;color:#CBD5E1;margin-top:16px;">Slosh &amp; spin push weight sideways</div></div>
          <div class="panel" style="flex:1;border-top:8px solid #38BDF8;text-align:center;"><div style="font-size:40px;font-weight:800;color:#38BDF8;">SOFT DIRT</div><div style="font-size:26px;color:#CBD5E1;margin-top:16px;">Outer dual tires sink instantly</div></div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.3)/0.45).toFixed(2));",
        "OPEN MACHINERY · TRANSIT STABILITY FACTORS")
    # S77 Buildup hazard
    C["77"] = page("BUILDUP PROGRESSION", "Thin Film → Thick Ring → Rock Plug", "MANUAL CHIPPING", "#EF4444",
        """<div style="display:flex;gap:38px;width:100%;max-width:1620px;">
          <div class="panel" style="flex:1;border-top:8px solid #38BDF8;text-align:center;"><div style="font-size:38px;font-weight:800;color:#38BDF8;">1. FILM</div><div style="font-size:24px;color:#CBD5E1;margin-top:14px;">Rinse washes clean</div></div>
          <div class="panel" style="flex:1;border-top:8px solid #F59E0B;text-align:center;"><div style="font-size:38px;font-weight:800;color:#F59E0B;">2. RING</div><div style="font-size:24px;color:#CBD5E1;margin-top:14px;">Robs payload &amp; balance</div></div>
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;text-align:center;"><div style="font-size:38px;font-weight:800;color:#EF4444;">3. ROCK</div><div style="font-size:24px;color:#FECACA;margin-top:14px;">Water bounces off</div></div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.35)/0.45).toFixed(2));",
        "WHY UNWASHED DRUMS TURN DANGEROUS")
    # S79..S86 Cantonment FL official OSHA case + LOTO + Confined Space
    C["79"] = page("OFFICIAL RECORD · OSHA INSP. 1657202", "Cantonment, Florida — March 15, 2023", "FOLEY PRODUCTS", "#EF4444",
        """<div class="panel" style="width:1460px;border-left:10px solid #EF4444;">
          <div style="font-family:JetBrains Mono,monospace;font-size:24px;color:#EF4444;font-weight:700;">INCIDENT 2023-03-15 · CITED 2023-09-07</div>
          <div style="font-size:56px;font-weight:800;margin:20px 0;">Foley Products Company, LLC</div>
          <div style="font-size:30px;color:#CBD5E1;">Two employees entered a precast plant mixer to chip hardened concrete.</div>
        </div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.45).toFixed(3);",
        "SOURCE: U.S. DOL / OSHA INSPECTION 1657202")
    C["80"] = page("FACT CHECK · EXACT MACHINE TYPE", "Plant Pan Mixer vs Mobile Truck Drum", "EXACT CONTEXT", "#38BDF8",
        """<div style="display:flex;gap:48px;width:100%;max-width:1580px;">
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;text-align:center;"><div style="font-size:36px;font-weight:800;color:#EF4444;">PLANT PAN MIXER</div><div style="font-size:26px;color:#CBD5E1;margin-top:16px;">Foley Products (OSHA 1657202)<br/>Stationary precast tub</div></div>
          <div class="panel" style="flex:1;border-top:8px solid #F59E0B;text-align:center;"><div style="font-size:36px;font-weight:800;color:#F59E0B;">HIGHWAY DRUM</div><div style="font-size:26px;color:#CBD5E1;margin-top:16px;">Mobile transit mixer<br/>Identical LOTO &amp; entry hazard</div></div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.3)/0.45).toFixed(2));",
        "OPEN MACHINERY · TECHNICAL ACCURACY CLARIFICATION")
    C["81"] = page("CONFINED ENTRY · HARDENED CONCRETE", "Chipping Cured Rock Inside Steel Walls", "HIGH HAZARD", "#EF4444",
        """<div style="display:flex;gap:46px;width:100%;max-width:1580px;align-items:center;">
          <div class="panel" style="width:520px;border-color:#EF4444;text-align:center;">
            <svg viewBox="0 0 420 340" width="100%">
              <circle cx="210" cy="170" r="130" fill="#0F172A" stroke="#EF4444" stroke-width="12"/>
              <path d="M115 225 Q210 275 305 225 L295 275 L125 275 Z" fill="#64748B"/>
              <rect x="195" y="110" width="30" height="105" rx="6" fill="#F59E0B"/>
              <rect x="165" y="90" width="90" height="32" rx="6" fill="#EF4444"/>
              <text x="210" y="320" text-anchor="middle" fill="#FCA5A5" font-size="22" font-family="JetBrains Mono,monospace" font-weight="800">LIVE ROTATION RISK</text>
            </svg>
          </div>
          <div class="panel" style="flex:1;border-left:10px solid #EF4444;">
            <div style="font-size:46px;font-weight:800;margin-bottom:20px;">Hammer &amp; Chisel Inside a Live Machine</div>
            <div style="font-size:30px;color:#E2E8F0;line-height:1.45;">Two workers stood inside the mixer tub removing hardened concrete crust before the unexpected restart.</div>
          </div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.18)/0.35).toFixed(2));",
        "SOURCE: OSHA NEWS RELEASE 2023-09-20")
    C["82"] = page("SEQUENCE · MARCH 15, 2023", "Unexpected Startup With Worker Still Inside", "AGE 19", "#EF4444",
        """<div style="display:flex;gap:34px;width:100%;max-width:1620px;">
          <div class="panel" style="flex:1;border-top:6px solid #F59E0B;"><div style="color:#F59E0B;font-family:JetBrains Mono,monospace;font-size:22px;font-weight:700;">STEP 1</div><div style="font-size:30px;font-weight:800;margin-top:12px;">Worker A Climbs Out</div></div>
          <div class="panel" style="flex:1;border-top:6px solid #EF4444;"><div style="color:#EF4444;font-family:JetBrains Mono,monospace;font-size:22px;font-weight:700;">STEP 2</div><div style="font-size:30px;font-weight:800;margin-top:12px;">Unexpected Restart</div></div>
          <div class="panel" style="flex:1;border-top:6px solid #EF4444;"><div style="color:#EF4444;font-family:JetBrains Mono,monospace;font-size:22px;font-weight:700;">RESULT</div><div style="font-size:30px;font-weight:800;margin-top:12px;">19-Year-Old Fatal Injury</div></div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.35)/0.45).toFixed(2));",
        "SOURCE: OSHA INSPECTION 1657202")
    C["83"] = page("OSHA CITATION · 2023-09-07", "$245,546 Proposed Penalties", "1 WILLFUL + 6 SERIOUS", "#EF4444",
        """<div class="panel" style="width:1460px;text-align:center;border-top:8px solid #EF4444;">
          <div style="font-family:JetBrains Mono,monospace;font-size:112px;font-weight:800;color:#EF4444;">$245,546</div>
          <div style="font-size:34px;font-weight:800;margin-top:14px;">1 Willful Violation · 6 Serious Violations</div>
          <div style="font-size:26px;color:#94A3B8;margin-top:12px;">Foley Products Company, LLC · Cantonment, FL · Insp. 1657202</div>
        </div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.45).toFixed(3);",
        "SOURCE: U.S. DOL / OSHA PRESS RELEASE 2023-09-20")
    C["85"] = page("MANDATORY SAFEGUARD · 29 CFR 1910.147", "Lockout / Tagout — Zero Energy State", "LOTO RULE", "#38BDF8",
        """<div style="display:flex;gap:44px;width:100%;max-width:1620px;align-items:center;">
          <div class="panel" style="width:520px;border-color:#38BDF8;text-align:center;">
            <svg viewBox="0 0 420 340" width="100%">
              <rect x="115" y="145" width="190" height="145" rx="18" fill="#1E293B" stroke="#38BDF8" stroke-width="8"/>
              <path d="M150 145 L150 100 A60 60 0 0 1 270 100 L270 145" fill="none" stroke="#F59E0B" stroke-width="18" stroke-linecap="round"/>
              <circle cx="210" cy="212" r="22" fill="#EF4444"/>
              <rect x="200" y="218" width="20" height="38" rx="4" fill="#EF4444"/>
              <text x="210" y="325" text-anchor="middle" fill="#7DD3FC" font-size="22" font-family="JetBrains Mono,monospace" font-weight="800">PERSONAL LOCK APPLIED</text>
            </svg>
          </div>
          <div class="panel" style="flex:1;border-left:10px solid #38BDF8;"><div style="font-size:46px;font-weight:800;margin-bottom:20px;">Before Anyone Steps Inside</div><div style="font-size:30px;color:#E2E8F0;line-height:1.6;">1. Isolate ALL electrical &amp; hydraulic energy<br/>2. Apply personal physical lock on disconnect switch<br/>3. Test controls to verify ZERO energy state</div></div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.18)/0.35).toFixed(2));",
        "STANDARD: 29 CFR 1910.147 (CONTROL OF HAZARDOUS ENERGY)")
    C["86"] = page("MANDATORY SAFEGUARD · 29 CFR 1910.146", "Permit-Required Confined Spaces", "AIR + RESCUE", "#38BDF8",
        """<div style="display:flex;gap:44px;width:100%;max-width:1620px;align-items:center;">
          <div class="panel" style="width:520px;border-color:#38BDF8;">
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;text-align:center;">
              <div style="padding:22px;border-radius:12px;background:#0F172A;border:3px solid #38BDF8;"><div style="font-family:JetBrains Mono,monospace;font-size:34px;font-weight:800;color:#38BDF8;">O₂</div><div style="font-size:18px;color:#CBD5E1;margin-top:6px;">19.5–23.5%</div></div>
              <div style="padding:22px;border-radius:12px;background:#0F172A;border:3px solid #F59E0B;"><div style="font-family:JetBrains Mono,monospace;font-size:34px;font-weight:800;color:#F59E0B;">LEL</div><div style="font-size:18px;color:#CBD5E1;margin-top:6px;">&lt; 10%</div></div>
              <div style="padding:22px;border-radius:12px;background:#0F172A;border:3px solid #EF4444;"><div style="font-family:JetBrains Mono,monospace;font-size:34px;font-weight:800;color:#EF4444;">CO</div><div style="font-size:18px;color:#CBD5E1;margin-top:6px;">MONITOR</div></div>
              <div style="padding:22px;border-radius:12px;background:#0F172A;border:3px solid #EF4444;"><div style="font-family:JetBrains Mono,monospace;font-size:34px;font-weight:800;color:#EF4444;">H₂S</div><div style="font-size:18px;color:#CBD5E1;margin-top:6px;">MONITOR</div></div>
            </div>
          </div>
          <div class="panel" style="flex:1;border-left:10px solid #38BDF8;"><div style="font-size:46px;font-weight:800;margin-bottom:20px;">Atmosphere &amp; Standby Protection</div><div style="font-size:30px;color:#E2E8F0;line-height:1.6;">• Test oxygen, toxic gases, and flammables<br/>• Maintain trained standby attendant outside<br/>• Stage retrieval gear ready for immediate rescue</div></div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.18)/0.35).toFixed(2));",
        "STANDARD: 29 CFR 1910.146 (CONFINED SPACES)")
    # S89 Three forces summary
    C["89"] = page("THE COMPLETE MACHINE", "Three Forces Rule Every Mixer Truck", "RECAP", "#F59E0B",
        """<div style="display:flex;gap:38px;width:100%;max-width:1620px;">
          <div class="panel" style="flex:1;border-top:8px solid #F59E0B;text-align:center;"><div style="font-size:38px;font-weight:800;color:#F59E0B;">SPIRAL</div><div style="font-size:26px;color:#CBD5E1;margin-top:14px;">Welded double helix moves 20 tons by reversal</div></div>
          <div class="panel" style="flex:1;border-top:8px solid #38BDF8;text-align:center;"><div style="font-size:38px;font-weight:800;color:#38BDF8;">100:1 DRIVE</div><div style="font-size:26px;color:#CBD5E1;margin-top:14px;">High-pressure oil delivers 35K–45K lb-ft torque</div></div>
          <div class="panel" style="flex:1;border-top:8px solid #EF4444;text-align:center;"><div style="font-size:38px;font-weight:800;color:#EF4444;">LIVE CG</div><div style="font-size:26px;color:#CBD5E1;margin-top:14px;">Hydration runs the clock &amp; fluid shifts weight</div></div>
        </div>""",
        "document.querySelectorAll('.panel').forEach((e,i)=>e.style.opacity=easeOut((t-i*0.3)/0.45).toFixed(2));",
        "OPEN MACHINERY · VIDEO 3 SUMMARY")
    # S93..S95 Binge loop to V4 Boom Pump
    C["93"] = page("NEXT · CONCRETE BOOM PUMP", "Lifting Heavy Rock Over 100 Feet Straight Up", "UP NEXT: V4", "#F59E0B",
        """<svg viewBox="0 0 1600 620" width="1600" height="620">
          <line x1="200" y1="510" x2="1400" y2="510" stroke="#64748B" stroke-width="6"/>
          <path d="M360 470 L560 220 L880 120 L1140 280" fill="none" stroke="#F59E0B" stroke-width="24" stroke-linejoin="round" stroke-linecap="round"/>
          <path id="pipe" d="M360 470 L560 220 L880 120 L1140 280" fill="none" stroke="#EF4444" stroke-width="8" stroke-dasharray="16,12"/>
          <text x="800" y="575" text-anchor="middle" fill="#FDE68A" font-size="30" font-weight="800">GRAVITY ENDS AT THE CURB — PRESSURE TAKES OVER</text>
        </svg>""",
        "document.getElementById('pipe').setAttribute('stroke-dashoffset',(-t*100).toFixed(1));",
        "OPEN MACHINERY · NEXT EPISODE: CONCRETE BOOM PUMP")
    C["94"] = page("NEXT · INSIDE THE HOPPER", "Twin Pistons &amp; Snapping S-Valve", "UP NEXT: V4", "#38BDF8",
        """<div class="panel" style="width:1460px;text-align:center;border-top:8px solid #38BDF8;"><div style="font-size:52px;font-weight:800;">Alternating Cylinders Drive Rock Through Steel Pipe</div><div style="font-size:30px;color:#CBD5E1;margin-top:20px;">Zero pause. Full hydraulic punch straight up the articulated boom.</div></div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.45).toFixed(3);",
        "OPEN MACHINERY · VIDEO 4 PREVIEW")
    C["95"] = page("WATCH VIDEO 4 NEXT", "One Air Pocket Turns Steel Pipe Into a Spring", "AIR BLAST", "#EF4444",
        """<div class="panel" style="width:1460px;text-align:center;border-top:8px solid #EF4444;"><div style="font-size:56px;font-weight:800;color:#FCA5A5;">Trapped Air Behind a Clog</div><div style="font-size:30px;color:#E2E8F0;margin-top:22px;">Inside the concrete boom pump — and why clearing a jam turns explosive.</div></div>""",
        "document.querySelector('.panel').style.opacity=easeOut(t/0.45).toFixed(3);",
        "OPEN MACHINERY · CONTINUE SERIES")
    return C


def build_overlays() -> dict[str, str]:
    O: dict[str, str] = {
        "02": overlay_html("20 TONS SOLID", "Hardened concrete plug inside steel drum", "#EF4444", "bl"),
        "04": overlay_html("CONSTANT ROTATION", "Stops spinning → load locks solid", "#F59E0B", "tl"),
        "14": overlay_html("CHIPPING HAZARD", "Confined entry into hardened concrete", "#EF4444", "bl"),
        "19": overlay_html("60,500–70,500 LBS", "Typical 10-yd³ loaded gross vehicle weight", "#F59E0B", "bl"),
        "23": overlay_html("EXOTHERMIC REACTION", "Hydration releases heat inside the batch", "#F59E0B", "tr"),
        "30": overlay_html("12°–15° TILT", "Uphill slope toward rear discharge lip", "#38BDF8", "bl"),
        "34": overlay_html("TOP → TOWARD SKY", "Mirror rule keeps load inside (charging)", "#38BDF8", "tl"),
        "40": overlay_html("1,500–2,500 PSI", "Normal steady hydrostatic mix pressure", "#38BDF8", "bl"),
        "42": overlay_html("4,000–6,000 PSI", "Cross-port relief cap (~400–420 bar)", "#EF4444", "tr"),
        "45": overlay_html("35K–45K+ LB-FT", "Drum output torque at ~12 RPM", "#F59E0B", "bl"),
        "49": overlay_html("TIMER 00:00", "Water first contacts cement at plant", "#EF4444", "tl"),
        "55": overlay_html("SET RETARDER", "Delays hydration without weakening slab", "#38BDF8", "bl"),
        "76": overlay_html("CRUST BUILDUP", "Shrinks payload &amp; throws balance off", "#EF4444", "bl"),
        "87": overlay_html("LOCKOUT / TAGOUT", "29 CFR 1910.147 — Zero Energy State", "#38BDF8", "tr"),
        "88": overlay_html("HARDENED CONCRETE", "Same entry danger in plant or truck", "#F59E0B", "bl"),
    }
    return O


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cards-dir", required=True)
    ap.add_argument("--ov-dir", required=True)
    args = ap.parse_args()
    cd = pathlib.Path(args.cards_dir); cd.mkdir(parents=True, exist_ok=True)
    od = pathlib.Path(args.ov_dir); od.mkdir(parents=True, exist_ok=True)
    cards = build_cards()
    ovs = build_overlays()
    for sid, h in cards.items():
        (cd / f"S{sid}.html").write_text(h, encoding="utf-8")
    for sid, h in ovs.items():
        (od / f"S{sid}.html").write_text(h, encoding="utf-8")
    print(f"V3 HTML ready: {len(cards)} cards, {len(ovs)} transparent overlays")


if __name__ == "__main__":
    main()