"""Make the text field's font: Departure Mono with one more point of advance at 11 points.

    uv run --with fonttools python tools/tracked.py

`ui` has no letter spacing for text fields, so the kit's tracking goes into the font itself.
"""
from pathlib import Path

from fontTools.ttLib import TTFont

FONTS = Path(__file__).parent.parent / "assets" / "fonts"

font = TTFont(FONTS / "DepartureMono-Regular.otf", recalcTimestamp=False)
extra = font["head"].unitsPerEm // 11
cff = font["CFF "].cff
top = cff.topDictIndex[0]
for name, (advance, bearing) in font["hmtx"].metrics.items():
    font["hmtx"].metrics[name] = (advance + extra, bearing)
    glyph = top.CharStrings[name]
    glyph.decompile()
    # The width comes first in a charstring, as a difference from the private dictionary's own.
    glyph.width = advance + extra
top.Private.defaultWidthX += extra
top.Private.nominalWidthX += extra
font["hhea"].advanceWidthMax += extra
font["OS/2"].xAvgCharWidth += extra
for record in font["name"].names:
    if record.nameID in (1, 3, 4, 6, 16):
        record.string = str(record).replace("DepartureMono", "DepartureMonoTracked").replace("Departure Mono", "Departure Mono Tracked")
cff.fontNames[0] = "DepartureMonoTracked-Regular"
for field in ("FullName", "FamilyName"):
    if hasattr(top, field):
        setattr(top, field, getattr(top, field).replace("Departure Mono", "Departure Mono Tracked"))
font.save(FONTS / "DepartureMono-Tracked.otf")
