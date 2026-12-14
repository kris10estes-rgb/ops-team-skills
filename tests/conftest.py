import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
EXPECTED = EXAMPLES / "expected"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def expected(name: str):
    return json.loads((EXPECTED / name).read_text(encoding="utf-8"))
