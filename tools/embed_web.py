"""Generate a standalone offline browser page with embedded Wasm and bytecode."""
from pathlib import Path
import argparse
import base64

ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wasm",type=Path,default=ROOT/"build/vm.wasm")
    parser.add_argument("--code",type=Path,default=ROOT/"build/logic.bin")
    parser.add_argument("--output",type=Path,default=ROOT/"web/index.html")
    args=parser.parse_args()
    html=(ROOT/"web/index.template.html").read_text(encoding="utf-8")
    html=html.replace("__WASM_BASE64__",base64.b64encode(args.wasm.read_bytes()).decode("ascii"))
    html=html.replace("__CODE_BASE64__",base64.b64encode(args.code.read_bytes()).decode("ascii"))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(html,encoding="utf-8")
    print(f"Generated {args.output}")

if __name__=="__main__":
    main()
