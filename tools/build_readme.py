"""Build README.md from README.template.md and the tested files in solutions/.

The catalogue section is generated so the README always shows exactly the SQL that the tests run.
Usage: python3 tools/build_readme.py
"""
from __future__ import annotations

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent

SECTIONS = [
    ("Filtering and NULL logic", [1757, 584, 595, 1148, 1683, 620]),
    ("Joins", [175, 181, 183, 1378, 1068, 1581, 197, 1661, 577, 1280, 570, 1934]),
    ("Aggregation with GROUP BY and HAVING",
     [182, 2356, 1729, 596, 619, 1045, 1141, 1075, 1251, 1633, 1211, 1193, 550, 1327, 1731]),
    ("CASE and conditional logic", [610, 608, 626, 1789, 1907]),
    ("Subqueries", [176, 1978]),
    ("Window functions", [178, 180, 184, 185, 1070, 1164, 1174, 1204, 585, 1321]),
    ("CTEs and multi-step queries", [601, 262, 602, 1341]),
    ("String functions and regular expressions", [1667, 1527, 1484, 1517]),
    ("Data modification (UPDATE and DELETE)", [627, 196]),
]

DIFFICULTY = {
    175: "Easy", 176: "Medium", 178: "Medium", 180: "Medium", 181: "Easy", 182: "Easy", 183: "Easy",
    184: "Medium", 185: "Hard", 196: "Easy", 197: "Easy", 262: "Hard", 550: "Medium", 570: "Medium",
    577: "Easy", 584: "Easy", 585: "Medium", 595: "Easy", 596: "Easy", 601: "Hard", 602: "Medium",
    608: "Medium", 610: "Easy", 619: "Easy", 620: "Easy", 626: "Medium", 627: "Easy", 1045: "Medium",
    1068: "Easy", 1070: "Medium", 1075: "Easy", 1141: "Easy", 1148: "Easy", 1164: "Medium",
    1174: "Medium", 1193: "Medium", 1204: "Medium", 1211: "Easy", 1251: "Easy", 1280: "Easy",
    1321: "Medium", 1327: "Easy", 1341: "Medium", 1378: "Easy", 1484: "Easy", 1517: "Easy",
    1527: "Easy", 1581: "Easy", 1633: "Easy", 1661: "Easy", 1667: "Easy", 1683: "Easy", 1729: "Easy",
    1731: "Easy", 1757: "Easy", 1789: "Easy", 1907: "Medium", 1934: "Medium", 1978: "Easy", 2356: "Easy",
}


def anchor(title: str) -> str:
    slug = re.sub(r"[^a-z0-9 -]", "", title.lower())
    return slug.replace(" ", "-")


def main() -> None:
    files = {int(p.name.split("-")[0]): p for p in (ROOT / "solutions").glob("*.sql")}
    listed = [n for _, nums in SECTIONS for n in nums]
    assert sorted(listed) == sorted(files), "every solution must appear in exactly one section"
    assert len(listed) == len(set(listed))

    toc, out = [], []
    for name, numbers in SECTIONS:
        toc.append(f"  - [{name}](#{anchor(name)})")
        out.append(f"### {name}\n")
        for n in numbers:
            path = files[n]
            slug = path.stem.split("-", 1)[1]
            lines = path.read_text().strip().splitlines()
            title = lines[0].lstrip("- ").strip()
            notes = [l[3:].strip() for l in lines[1:] if l.startswith("--")]
            body = "\n".join(l for l in lines[1:] if not l.startswith("--")).strip()
            out.append(f"#### {title}\n")
            out.append(f"[Problem on LeetCode](https://leetcode.com/problems/{slug}/) · {DIFFICULTY[n]} · "
                       f"[`{path.name}`](solutions/{path.name})\n")
            if notes:
                out.append(" ".join(notes) + "\n")
            out.append(f"```sql\n{body}\n```\n")
    template = (ROOT / "README.template.md").read_text()
    readme = template.replace("{{TOC}}", "\n".join(toc)).replace("{{CATALOGUE}}", "\n".join(out).strip())
    (ROOT / "README.md").write_text(readme)
    print(f"README.md written with {len(listed)} problems")


if __name__ == "__main__":
    main()
