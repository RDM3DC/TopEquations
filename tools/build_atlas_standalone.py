"""Build a portable Math Atlas HTML export from the repository sources."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
docs = root / "docs"
html = (docs / "atlas.html").read_text(encoding="utf-8")
for name in ("atlas-data.js", "strategy-engine.js", "strategy-ui.js"):
    pattern = rf'<script src="\./{re.escape(name)}(?:\?v=[0-9a-f]+)?"></script>'
    markers = re.findall(pattern, html)
    if len(markers) != 1:
        raise ValueError(f"Expected exactly one script reference for {name}")
    script = (docs / name).read_text(encoding="utf-8")
    if "</script" in script.lower():
        raise ValueError(f"Unsafe script terminator in {name}")
    html = html.replace(markers[0], "<script>\n" + script + "\n</script>")
html = html.replace('href="./index.html">← TopEquations', 'href="https://github.com/RDM3DC/TopEquations">← TopEquations')
out = root / "Math-Atlas-Strategies.html"
out.write_text(html, encoding="utf-8")
print(out)
