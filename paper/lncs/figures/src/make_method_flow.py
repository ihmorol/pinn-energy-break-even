"""Fig. 2, the methodology flowchart. The content is in method-flow.json; the methodology-flowchart skill draws and checks it.

Run from the repository root (needs the skill in ~/.claude/skills and Chrome or Edge):
  uv run --no-project --with fonttools --with pymupdf python -X utf8 paper/lncs/figures/src/make_method_flow.py
It adds one page size to the builder: 122 mm wide, the LNCS text width, so that the box text prints at about 7 pt.
"""

import shutil
import sys
from pathlib import Path

SKILL = Path.home() / ".claude/skills/methodology-flowchart/scripts"
sys.path.insert(0, str(SKILL))
import build_diagram  # noqa: E402

HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 620, 906
build_diagram.PAGES["lncs"] = (WIDTH, HEIGHT, "122mm", f"{122 * HEIGHT / WIDTH:.2f}mm")
draw_path = build_diagram.Scene.add_path


def add_path(self, *args, inner=False, **kwargs):
    """The builder puts the arrows between the cells of a frame under the fill of the frame. Lift them on top."""
    draw_path(self, *args, inner=inner, **kwargs)
    if inner:
        self.layers["nodes"].append(self.layers["arrows"].pop())


build_diagram.Scene.add_path = add_path
sys.argv = ["build_diagram.py", str(HERE / "method-flow.json"), "--out", str(HERE), *sys.argv[1:]]
build_diagram.main()  # leaves with an error message if a check fails
if "--check" not in sys.argv:
    shutil.copy(HERE / "method-flow.pdf", HERE.parent / "method-flow.pdf")
