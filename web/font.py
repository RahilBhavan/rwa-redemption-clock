"""Build the static Latin display subset from the licensed Archivo source."""

from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools import subset

with TemporaryDirectory() as tmp:
    p = Path(tmp) / "Archivo-850.ttf"
    with TTFont("assets/fonts/Archivo-VF.ttf", recalcTimestamp=False) as src:
        font = instantiateVariableFont(src, {"wght": 850, "wdth": 100}, inplace=False)
        sub = subset.Subsetter()
        sub.populate(unicodes=[*range(32, 256), *range(0x2000, 0x2070), 0x2193, 0x2212])
        sub.subset(font)
        font.save(p)
    run(["woff2_compress", p], check=True)
    Path("web/fonts/Archivo-850.woff2").write_bytes(p.with_suffix(".woff2").read_bytes())
