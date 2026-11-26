"""Builds out/snowman.html: one section per snowman design, one card per time style."""
import os, sys, json, base64, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import snowman as S


def b64(arr):
    b = io.BytesIO(); Image.fromarray(arr).save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


X0, X1, Y0, Y1 = 8, 176, 84, 148
TIMES = ["18:08", "08:28", "22:28", "23:58"]
DRAWN = {
    "S1": "2 balls, hat (3 rectangles), nose, 2 eyes, 3 buttons",
    "S2": "2 balls, scarf (2 polygons), nose, 2 eyes, 2 buttons",
    "S3": "2 balls, bobble hat, scarf, nose, 2 eyes",
    "S4": "2 balls, hat (3 rectangles), nose, 2 eyes, 3 buttons",
    "S5": "2 balls, nose, 2 eyes, 2 buttons",
}
COLOURS = {
    "S1": "White, text-colour outline and hat, red hat band, orange nose",
    "S2": "White, text-colour outline, red scarf, orange nose",
    "S3": "White, text-colour outline, red hat and scarf, orange nose",
    "S4": "Ice blue #AAFFFF, text-colour outline and hat, red band, orange nose",
    "S5": "White, text-colour outline, orange nose",
}

base = S.BASE.copy()
groups, opts = [], []
for dz, spec in S.DESIGNS.items():
    groups.append((dz, f"{dz} · {spec['title']}", spec["blurb"]))
    for st in S.STYLES:
        crops = {}
        for t in TIMES:
            for dk in ("off", "on"):
                for c in S.TEXT_COLOURS:
                    crops[f"{t}|{dk}|{c}"] = b64(S.render(st, t, dz, dk == "on", c)[Y0:Y1, X0:X1])
        _, w = S.box(st, "8")
        opts.append(dict(id=f"{dz} · {S.STYLE_NAME[st]}", group=dz, name=S.STYLE_NAME[st],
                         facts=[["Height", f"{S.DIGIT_H[st]:g} px, the digit height"],
                                ["Width", f"{w:g} px, the 8's box"],
                                ["Colours", COLOURS[dz]],
                                ["Drawn with", DRAWN[dz] + "; no images"]],
                         note="", crops=crops))
        print(dz, st, flush=True)

data = dict(base=b64(base), band=[X0, Y0, X1 - X0, Y1 - Y0], times=TIMES, groups=groups, opts=opts)
here = os.path.dirname(os.path.abspath(__file__))
html = open(os.path.join(here, "snowman_template.html")).read().replace("/*DATA*/null", json.dumps(data))
open(os.path.join(S.OUT, "snowman.html"), "w").write(html)
print(len(html) // 1024, "KB")
