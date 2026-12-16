"""Verify a fresh vanilla client log against the expected pack IDs for one SMP join."""
import argparse
import re
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("log", type=Path)
parser.add_argument("nexo")
parser.add_argument("capes", nargs="+")
args = parser.parse_args()
expected = {args.nexo, *args.capes}
if len(expected) != 1 + len(args.capes):
    parser.error("expected pack IDs must be distinct")

loads = []
for line in args.log.read_text(encoding="utf-8", errors="replace").splitlines():
    if "Reloading ResourceManager:" not in line:
        continue
    packs = re.findall(r"server/[^/]+/([0-9a-f-]{36})", line)
    if expected.intersection(packs):
        loads.append(packs)
if len(loads) != 1 or any(loads[0].count(pack) != 1 for pack in expected):
    raise SystemExit(f"Expected one reload containing {expected}, got {loads}")
print("PASS one reload", loads[0])
