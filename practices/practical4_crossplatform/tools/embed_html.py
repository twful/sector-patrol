"""Generate offline HTML containing the actual compiled .wasm binaries."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1] / "wasm"
template = (root / "index.template.html").read_text(encoding="utf-8")
for placeholder, module in [("__TRIANGULAR_BYTES__", "triangular"), ("__SUM_BYTES__", "sum_input")]:
    template = template.replace(placeholder, json.dumps(list((root / (module + ".wasm")).read_bytes())))
(root / "index.html").write_text(template, encoding="utf-8")
print("Generated wasm/index.html")
