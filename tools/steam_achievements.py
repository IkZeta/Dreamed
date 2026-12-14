"""Lista de logros para dar de alta en Steamworks: nombre de API, nombre y descripción en los seis
idiomas, sacada de los logros del juego (Progress.ACHIEVEMENTS) y de sus textos.
List of achievements to register in Steamworks: API name, name and description in the six
languages, built from the game's achievements (Progress.ACHIEVEMENTS) and their texts.

    python3 tools/steam_achievements.py   ->  docs/steam_achievements.csv
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ["es", "en", "pt", "fr", "ca", "zh"]


def main() -> None:
    prog = (ROOT / "scripts/autoload/progress.gd").read_text(encoding="utf-8")
    block = prog[prog.index("const ACHIEVEMENTS"):]
    block = block[: block.index("\n]\n")]
    ids = re.findall(r'\{"id": "(\w+)"', block)
    src = json.loads((ROOT / "tools/i18n/source.json").read_text(encoding="utf-8"))
    tr = {l: json.loads((ROOT / f"tools/i18n/{l}.json").read_text(encoding="utf-8")) for l in LANGS[2:]}

    def text(key: str, lang: str) -> str:
        if lang in ("es", "en"):
            return src.get(key, {}).get(lang, "")
        return tr[lang].get(key, "")

    out = ROOT / "docs/steam_achievements.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["api_name"] + [f"name_{l}" for l in LANGS] + [f"desc_{l}" for l in LANGS])
        for i in ids:
            k = i.upper()
            w.writerow([f"ACH_{k}"] + [text(f"ACH_{k}_NAME", l) for l in LANGS] + [text(f"ACH_{k}_DESC", l) for l in LANGS])
    print(f"{out.relative_to(ROOT)}: {len(ids)} logros / achievements")


if __name__ == "__main__":
    main()
