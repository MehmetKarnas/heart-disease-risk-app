"""Look of the application: colours, header, risk gauge, bars and cards (HTML/CSS)."""
import base64
import math

import streamlit as st

INK, MUTED, RED, AMBER, GREEN = "#14263F", "#5C6B80", "#C8102E", "#B7791F", "#1E7F5C"

CSS = """
<style>
.block-container {max-width: 1120px; padding-top: 2.2rem;}
header[data-testid="stHeader"] {background: transparent;}
.hero {border: 1px solid #F1C9C9; border-radius: 14px; padding: 22px 28px 8px;
  background-color: #FFF9F8;
  background-image: linear-gradient(#F7DCDA 1px, transparent 1px),
                    linear-gradient(90deg, #F7DCDA 1px, transparent 1px);
  background-size: 20px 20px;}
.hero h1 {margin: 0; padding: 0; font-size: 2.1rem; color: #14263F;}
.hero p {margin: 4px 0 0; color: #5C6B80;}
.hero img {display: block; width: 100%; height: 62px;}
.gauge {text-align: center;}
.gauge img {width: 100%; max-width: 330px;}
.band {font-size: 1.25rem; font-weight: 700; margin-top: -4px;}
.card {border-left: 4px solid #C8102E; background: #F2F5F8; border-radius: 6px;
  padding: 10px 14px; color: #14263F;}
.cards {display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 10px;}
.card b {display: block;}
.card span {display: block; font-size: .9rem; color: #5C6B80;}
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


def header():
    beat = "l30 0 l8 -7 l8 7 l14 0 l6 8 l9 -38 l10 50 l8 -20 l18 0 q12 -18 24 0 l45 0 "
    trace = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 62" '
             f'preserveAspectRatio="none"><path d="M0 40 {beat * 5}" fill="none" '
             f'stroke="{RED}" stroke-width="2"/></svg>')
    st.html(CSS + f"""
<div class="hero">
  <h1>Heart Disease Risk Assessment</h1>
  <p>Clinical decision support prototype. For patients and doctors. It does not diagnose.</p>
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
