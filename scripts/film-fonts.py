"""Convert the site's variable typefaces to static TTFs for the film renderer."""
from pathlib import Path
import sys

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

output = Path(sys.argv[1])
output.mkdir(exist_ok=True, parents=True)
source = Path(__file__).resolve().parents[1] / "website/assets/fonts"
for path in sorted(source.glob("*.woff2")):
    font = TTFont(path)
    axes = {"wght": 400 if path.stem.startswith("newsreader") else 500, "opsz": 72}
    instance = instantiateVariableFont(font, {
        axis.axisTag: axes[axis.axisTag] for axis in font["fvar"].axes
    })
    instance.flavor = None
    instance.save(output / (path.stem + ".ttf"))
