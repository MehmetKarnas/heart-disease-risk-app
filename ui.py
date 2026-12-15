"""Look of the application: colours, header, risk gauge, bars and cards (HTML/CSS)."""
import base64
import math

import streamlit as st

INK, MUTED, RED, AMBER, GREEN = "#14263F", "#5C6B80", "#C8102E", "#B7791F", "#1E7F5C"

CSS = """
<style>
.block-container {max-width: 1120px; padding-top: 2.2rem;}
header[data-testid="stHeader"] {background: transparent;}
.stApp {background: radial-gradient(1200px 500px at 10% -10%, #FBE3E7 0%, transparent 60%),
  radial-gradient(900px 500px at 100% 0%, #E3ECF8 0%, transparent 55%), #F2F5F9;}
div[class*="st-key-card"] {background: #FFFFFF; border-radius: 16px !important;
  border-color: #E3E8EF !important; box-shadow: 0 4px 18px rgba(20,38,63,.06);
  padding: 6px 10px 10px;}
div[data-testid="stMetric"], div[data-testid="stExpander"] details {background: #FFFFFF;}
.hero {border-radius: 18px; padding: 26px 30px 10px; overflow: hidden; position: relative;
  background-color: #0F1D33;
  background-image: linear-gradient(rgba(255,255,255,.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.05) 1px, transparent 1px),
    linear-gradient(135deg, #0F1D33 0%, #1C2F50 100%);
  background-size: 22px 22px, 22px 22px, 100% 100%;
  box-shadow: 0 10px 30px rgba(15,29,51,.25);}
.hero .top {display: flex; justify-content: space-between; align-items: flex-start; gap: 16px;}
.hero h1 {margin: 0; padding: 0; font-size: 2.1rem; color: #FFFFFF;}
.hero p {margin: 6px 0 0; color: #B9C6DA;}
.hero .bpm {display: flex; align-items: baseline; gap: 8px; color: #FF6B81;
  font-weight: 700; font-size: 1.7rem; white-space: nowrap;}
.hero .bpm small {font-size: .8rem; color: #B9C6DA; font-weight: 600;}
.hero .bpm .heart {display: inline-block; animation: beat 1.2s ease-in-out infinite;}
@keyframes beat {0%,100% {transform: scale(1);} 12% {transform: scale(1.25);}
  24% {transform: scale(1);} 36% {transform: scale(1.15);}}
@media (prefers-reduced-motion: reduce) {.hero .bpm .heart {animation: none;}}
.hero img {display: block; width: 100%; height: 90px; margin-top: 6px;}
.gauge {text-align: center;}
.gauge img {width: 100%; max-width: 330px;}
.band {font-size: 1.25rem; font-weight: 700; margin-top: -4px;}
.card {border-left: 4px solid #C8102E; background: #F2F5F8; border-radius: 6px;
  padding: 10px 14px; color: #14263F;}
.cards {display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 10px;}
.card b {display: block;}
.card span {display: block; font-size: .9rem; color: #5C6B80;}
div[data-testid="stButtonGroup"] > div:last-child{flex-wrap:wrap !important;overflow:visible !important;row-gap:.4rem;}
button[kind="segmented_control"], button[kind="segmented_controlActive"],
button[kind="pills"], button[kind="pillsActive"] {font-size: 1rem; padding: .5rem 1.1rem;}
div[data-testid="stColumn"]:has(.result-anchor) {position: sticky; top: 1rem;
  align-self: flex-start;}
.rbox {border-radius: 12px; padding: 16px 18px; margin-bottom: 12px; color: #14263F;}
.rbox b {display: block; font-size: 1.35rem; margin-bottom: 4px;}
.rbox.red {background: #FDECEC; border: 2px solid #C8102E;}
.rbox.amber {background: #FFF4DE; border: 2px solid #B7791F;}
.rbox.green {background: #E6F5EE; border: 2px solid #1E7F5C;}
.chip {display: inline-block; background: #F2F5F8; border: 1px solid #C9D3DE;
  border-radius: 999px; padding: 3px 12px; margin: 0 6px 6px 0; font-size: .9rem;}
.row {display: grid; grid-template-columns: 150px 1fr; gap: 10px; align-items: center;
  margin: 5px 0; font-size: .9rem; color: #14263F;}
.track {position: relative; height: 14px; background: #F2F5F8; border-radius: 3px;}
.track i {position: absolute; top: 0; height: 100%; border-radius: 3px;}
.track::after {content: ""; position: absolute; left: 50%; top: -3px; bottom: -3px;
  width: 1px; background: #5C6B80;}
</style>
"""


def _image(svg, alt):
    """Streamlit removes inline SVG, so the drawing is embedded as an image."""
    data = base64.b64encode(svg.encode()).decode()
    return f'<img src="data:image/svg+xml;base64,{data}" alt="{alt}">'


def _beats(count, width):
    """A realistic heartbeat: P wave, QRS spike and T wave, repeated."""
    path, x, y = "M0 60", 0, 60
    for _ in range(count):
        path += (f" L{x+28} {y} Q{x+36} {y-9} {x+44} {y} L{x+54} {y} L{x+58} {y+7}"
                 f" L{x+64} {y-48} L{x+71} {y+18} L{x+76} {y} L{x+96} {y}"
                 f" Q{x+110} {y-17} {x+124} {y} L{x+width} {y}")
        x += width
    return path


def header():
    path = _beats(5, 180)
    trace = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 90"
preserveAspectRatio="none"><defs><filter id="g" x="-5%" y="-50%" width="110%" height="200%">
<feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/>
<feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#FF4D6D" stop-opacity=".2"/>
<stop offset=".85" stop-color="#FF4D6D"/><stop offset="1" stop-color="#FFC2CC"/></linearGradient></defs>
<style>.live{{stroke-dasharray:1000;stroke-dashoffset:1000;animation:draw 5s linear infinite}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@media (prefers-reduced-motion: reduce){{.live{{animation:none;stroke-dashoffset:0}}}}</style>
<path d="{path}" fill="none" stroke="#FF4D6D" stroke-opacity=".18" stroke-width="2"/>
<path class="live" pathLength="1000" d="{path}" fill="none" stroke="url(#fade)"
stroke-width="2.6" stroke-linejoin="round" filter="url(#g)"/></svg>"""
    st.html(CSS + f"""
<div class="hero">
  <div class="top">
    <div>
      <h1>Heart Disease Risk Assessment</h1>
      <p>Clinical decision support prototype for patients and doctors. It does not diagnose.</p>
    </div>
    <div class="bpm"><span class="heart">&#10084;</span><span>72 <small>bpm</small></span></div>
  </div>
  {_image(trace, "")}
</div>""")


def band(risk):
    """Name and colour of the risk level."""
    if risk >= 0.6:
        return "High risk", RED
    if risk >= 0.3:
        return "Moderate risk", AMBER
    return "Low risk", GREEN


def _arc(start, end, colour):
    """Part of a half circle; 0 is the left end, 1 is the right end."""
    def point(t):
        angle = math.pi * (1 - t)
        return f"{150 + 120 * math.cos(angle):.1f} {150 - 120 * math.sin(angle):.1f}"
    return (f'<path d="M {point(start)} A 120 120 0 0 1 {point(end)}" fill="none" '
            f'stroke="{colour}" stroke-width="22"/>')


def gauge(risk):
    """Half-circle meter. risk=None draws the empty meter."""
    zones = [(0, .295, GREEN), (.305, .595, AMBER), (.605, 1, RED)]
    arcs = "".join(_arc(a, b, c if risk is not None else "#DCE3EA") for a, b, c in zones)
    needle, number, label, colour = "", "–", "Waiting for patient values", MUTED
    if risk is not None:
        angle = math.pi * (1 - risk)
        x, y = 150 + 120 * math.cos(angle), 150 - 120 * math.sin(angle)
        needle = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="#FFFFFF" '
                  f'stroke="{INK}" stroke-width="5"/>')
        number, (label, colour) = f"{risk:.0%}", band(risk)
    drawing = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 170" '
               f'font-family="Segoe UI, sans-serif">{arcs}{needle}<text x="150" y="146" '
               f'text-anchor="middle" font-size="46" font-weight="700" fill="{INK}">'
               f'{number}</text></svg>')
    st.html(f'<div class="gauge">{_image(drawing, "Risk " + number)}'
            f'<div class="band" style="color:{colour}">{label}</div></div>')


def cards(conditions):
    boxes = "".join(f'<div class="card"><b>{name}</b><span>{reason}</span>{advice}</div>'
                    for name, reason, advice in conditions)
    st.html(f'<div class="cards">{boxes}</div>')


def factor_bars(effects):
    """Bars to the right (red) raise the risk, bars to the left (green) lower it."""
    largest = max(effects.abs().max(), 1e-9)
    rows = ""
    for name, value in effects.sort_values(key=abs, ascending=False).items():
        width = abs(value) / largest * 50
        left, colour = (50, RED) if value > 0 else (50 - width, GREEN)
        rows += (f'<div class="row"><span>{name}</span><div class="track">'
                 f'<i style="left:{left}%;width:{width}%;background:{colour}"></i></div></div>')
    st.html(rows)


def result_box(colour, title, text):
    st.html(f'<div class="rbox {colour}"><b>{title}</b>{text}</div>')


def chips(names):
    st.html("".join(f'<span class="chip">{name}</span>' for name in names))
