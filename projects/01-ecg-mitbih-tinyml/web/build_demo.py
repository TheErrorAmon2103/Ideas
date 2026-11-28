"""Inline demo_data.json and model.js into page.html -> index.html (one self-contained file)."""
from pathlib import Path

H = Path(__file__).parent
page = (H / "page.html").read_text()
page = page.replace("/*MODEL*/", (H / "model.js").read_text()).replace("/*DATA*/", (H / "demo_data.json").read_text())
(H / "index.html").write_text(page)
print(f"wrote {H / 'index.html'} ({len(page) / 1024:.0f} KB)")
