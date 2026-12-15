"""Download and check the exact upstream fonts. Run once before typesetting."""

import json
import subprocess
from hashlib import sha256
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

here = Path(__file__).resolve().parent
fonts = here / "fonts"
fonts.mkdir(exist_ok=True)
spec = json.loads((here / "fonts.json").read_text(encoding="utf-8"))


def valid(path, digest):
    return path.is_file() and sha256(path.read_bytes()).hexdigest() == digest


for name, row in spec.items():
    dest = fonts / (name + ".ttf")
    raw = fonts / (name + ".src.ttf") if "wght" in row else dest
    if not valid(raw, row["sha256"]):
        print("Fetching", name, flush=True)
        tmp = raw.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "--fail",
                "--silent",
                "--show-error",
                "--location",
                "--max-time",
                "180",
                "--retry",
                "2",
                row["url"],
                "--output",
                str(tmp),
            ],
            check=True,
        )
        if not valid(tmp, row["sha256"]):
            raise ValueError(f"Font checksum failed for {name}")
        tmp.replace(raw)
    if "wght" in row:
        f = TTFont(raw, recalcTimestamp=False)
        instantiateVariableFont(f, {"wght": row["wght"]}, inplace=True, optimize=False)
        for rec in f["name"].names:
            if rec.nameID in (1, 4, 6):
                rec.string = ("Ordinary" + name.title()).encode(rec.getEncoding())
        f.save(dest)
    print("OK", name)
