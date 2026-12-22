"""Check content.json against the repository commit it names, then write script.md from it."""

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
CAPTION_MAX = 95  # characters; about one line and a bit at 33 px in a 1680 px box, so two lines always hold it
BANNED = ("\u2014", "\u2013", ";", "delve", "moreover", "furthermore", "underscore")


def show(commit, path):
    run = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=HERE, capture_output=True, text=True, encoding="utf-8")
    if run.returncode:
        raise SystemExit(f"{path} is not in {commit}")
    return run.stdout.splitlines()


def main():
    content = json.loads((HERE / "content.json").read_text(encoding="utf-8"))
    meta, files, problems, clock, n_beats = content["meta"], {}, [], 0.0, 0
    body = []
    for st in content["stations"]:
        start = clock
        rows = []
        for i, b in enumerate(st["beats"], 1):
            where = f"{st['id']}.{i}"
            clock += len(b["n"].split()) / meta["words_per_minute"] * 60 + meta["pause_s"]
            n_beats += 1
            for text in (b["n"], b["c"], b["ch"]):
                problems += [f"{where}: banned {w!r}" for w in BANNED if w in text.lower()]
            if len(b["c"]) > CAPTION_MAX:
                problems.append(f"{where}: caption has {len(b['c'])} characters")
            source = b["s"]
            if source != "made-up example":
                lines = files.setdefault(source, show(meta["commit"], source))
                source = f"`{source}`"
            rows += [f"**{where}**", "", f"- Narration: {b['n']}", f"- Caption: {b['c']}", f"- On screen: {b['ch']}",
                     f"- Source: {source}", ""]
            if b.get("hl"):
                rows += ["```text"]
                lines = files.setdefault(st["code"]["file"], show(meta["commit"], st["code"]["file"]))
                blocks = [r for r in st["code"]["lines"] if any(r[0] <= n <= r[1] for n in b["hl"])]
                if sum(any(lo <= n <= hi for lo, hi in blocks) for n in b["hl"]) != len(b["hl"]):
                    problems.append(f"{where}: a highlighted line is not shown")
                for k, (lo, hi) in enumerate(blocks):
                    rows += ["…"] if k else []
                    rows += [f"{'>' if n in b['hl'] else ' '}{n:4d}  {lines[n - 1]}" for n in range(lo, hi + 1)]
                rows += ["```", ""]
        body += [f"## {st['id']} · {st['title']} (starts {int(start // 60)}:{int(start % 60):02d})", "", *rows]
    if problems:
        raise SystemExit("\n".join(problems))
    head = [f"# Script: {meta['title']}", "", meta["status"], "",
            f"{len(content['stations'])} stations, {n_beats} beats (one click each in the deck), "
            f"about {int(clock // 60)} min {int(clock % 60):02d} s at {meta['words_per_minute']} words a minute. "
            f"Sources are files at commit `{meta['commit']}` of this repository. Lines marked `>` are highlighted.", "",
            "This file is made from [content.json](content.json) by `build_script.py`. Edit the JSON, not this file.", ""]
    (HERE / "script.md").write_text("\n".join(head + body).rstrip() + "\n", encoding="utf-8")
    print(head[4])
    for st in content["stations"]:
        print(st["id"], st["title"], len(st["beats"]))


if __name__ == "__main__":
    main()
