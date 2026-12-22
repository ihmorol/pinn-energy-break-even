"""Check the deck: titles, clicks per slide, notes, animation targets, and that nothing leaves the slide."""
import json
import re
import sys
import zipfile

from lxml import etree

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main", "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
stations = json.load(open("content.json", encoding="utf-8"))["stations"]
z, bad, total = zipfile.ZipFile(sys.argv[1]), [], 0
for n, st in enumerate(stations, 1):
    r = etree.fromstring(z.read(f"ppt/slides/slide{n}.xml"))
    ids = [c.get("id") for c in r.iterfind(".//p:cNvPr", NS)]
    clicks = r.xpath("count(.//p:cTn[@nodeType='mainSeq']/p:childTnLst/p:par)", namespaces=NS)
    first = r.xpath("count(.//p:cTn[@nodeType='clickEffect'])", namespaces=NS)
    total += int(clicks)
    title = "".join(r.xpath(".//p:sp[p:nvSpPr/p:nvPr/p:ph[@type='title']]//a:t/text()", namespaces=NS))
    notes = " ".join(etree.fromstring(z.read(f"ppt/notesSlides/notesSlide{n}.xml")).xpath(".//a:t/text()", namespaces=NS))
    tn = [c.get("id") for c in r.iterfind(".//p:cTn", NS)]
    checks = {
        "clicks": clicks == first == len(st["beats"]), "title": title == st["title"], "unique ids": len(ids) == len(set(ids)) and len(tn) == len(set(tn)),
        "targets": {t.get("spid") for t in r.iterfind(".//p:spTgt", NS)} <= set(ids),
        "notes": all(b["n"] in notes for b in st["beats"]) and len(re.findall(r"\[Click \d+\]", notes)) == len(st["beats"]),
        "names": not any("§" in c.get("name") or c.get("name") == "" for c in r.iterfind(".//p:cNvPr", NS) if c.get("id") != "1"),
        "inside": all(0 <= int(x.find("a:off", NS).get("x")) and int(x.find("a:off", NS).get("x")) + int(x.find("a:ext", NS).get("cx")) <= 12192000
                      and 0 <= int(x.find("a:off", NS).get("y")) and int(x.find("a:off", NS).get("y")) + int(x.find("a:ext", NS).get("cy")) <= 6858000
                      for x in r.iterfind(".//a:xfrm", NS) if x.find("a:off", NS) is not None),
    }
    bad += [f"slide {n} {st['title']}: {k}" for k, ok in checks.items() if not ok]
print(f"{len(stations)} slides, {total} clicks;", "problems: " + "; ".join(bad) if bad else "all checks pass")
