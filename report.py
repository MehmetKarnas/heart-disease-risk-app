"""Patient report as a single web page (can be printed or saved as PDF)."""
from datetime import date
from html import escape


def build_report(rows, risk, level_name, conditions, note):
    values = "".join(f"<tr><td>{escape(k)}</td><td>{escape(str(v))}</td></tr>" for k, v in rows)
    found = "".join(f"<li><b>{escape(c)}</b>: {escape(r)} {escape(a)}</li>"
                    for c, r, a in conditions) or "<li>No warning signs in these values.</li>"
    note = escape(note).replace("\n", "<br>") or "&nbsp;<br><br><br>"
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Heart risk report</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;max-width:700px;margin:30px auto;color:#14263F}}
td{{border-bottom:1px solid #ddd;padding:4px 18px 4px 0}} .note{{border:1px solid #999;padding:12px}}
</style></head><body>
<h1>Heart disease risk report</h1>
<p>Date: {date.today():%d.%m.%Y}</p>
<h2>Estimated risk: {risk:.0%}</h2><p>{escape(level_name)}</p>
<h3>Patient values</h3><table>{values}</table>
<h3>Conditions to check</h3><ul>{found}</ul>
<h3>Doctor's assessment</h3><div class="note">{note}</div>
<p><small>Decision support prototype. It does not diagnose; the doctor decides.</small></p>
</body></html>"""
