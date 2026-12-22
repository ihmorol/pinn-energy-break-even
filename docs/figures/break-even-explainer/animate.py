"""Group the shapes of each element and add one click per beat. Usage: python animate.py static.pptx timing.json out.pptx"""
import json
import sys
import zipfile

from lxml import etree

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS = {"a": A, "p": P}


def q(tag):
    prefix, name = tag.split(":")
    return f"{{{NS[prefix]}}}{name}"


class Timing:
    def __init__(self):
        self.n, self.build, self.grp = 2, [], {}

    def id(self):
        self.n += 1
        return self.n

    def behaviour(self, spid, dur, attrs=(), hold=True, delay=None):
        cond = f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst>' if delay is not None else ""
        names = "".join(f"<p:attrName>{a}</p:attrName>" for a in attrs)
        return (f'<p:cBhvr><p:cTn id="{self.id()}" dur="{dur}"{" fill=" + chr(34) + "hold" + chr(34) if hold else ""}>{cond}</p:cTn>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>{"<p:attrNameLst>" + names + "</p:attrNameLst>" if attrs else ""}</p:cBhvr>')

    def visible(self, spid, state, delay=0):
        return f'<p:set>{self.behaviour(spid, 1, ["style.visibility"], delay=delay)}<p:to><p:strVal val="{state}"/></p:to></p:set>'

    def effect(self, spid, preset, kind, delay, first, body, subtype=0, shape=False):
        g = self.grp.get(spid, -1) + 1
        self.grp[spid] = g
        if shape:
            self.build.append(f'<p:bldP spid="{spid}" grpId="{g}" animBg="1"/>')
        return (f'<p:par><p:cTn id="{self.id()}" presetID="{preset}" presetClass="{kind}" presetSubtype="{subtype}" fill="hold" '
                f'{f"grpId={chr(34)}{g}{chr(34)} " if shape else ""}nodeType="{"clickEffect" if first else "withEffect"}">'
                f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>{body}</p:childTnLst></p:cTn></p:par>')

    def enter(self, spid, fx, delay, first, shape):
        show = self.visible(spid, "visible")
        if fx == "pop":
            grow = "".join(
                f'<p:anim calcmode="lin" valueType="num">{self.behaviour(spid, 450, [a])}<p:tavLst><p:tav tm="0"><p:val><p:strVal val="#{a}*0.8"/></p:val></p:tav>'
                f'<p:tav tm="100000"><p:val><p:strVal val="#{a}"/></p:val></p:tav></p:tavLst></p:anim>' for a in ("ppt_w", "ppt_h"))
            return self.effect(spid, 53, "entr", delay, first, show + grow + self.fx("in", "fade", spid, 450), 16, shape)
        if fx == "draw":
            return self.effect(spid, 22, "entr", delay, first, show + self.fx("in", "wipe(left)", spid, 600), 8, shape)
        return self.effect(spid, 10, "entr", delay, first, show + self.fx("in", "fade", spid, 500), 0, shape)

    def fx(self, way, name, spid, dur):
        return f'<p:animEffect transition="{way}" filter="{name}">{self.behaviour(spid, dur, hold=False)}</p:animEffect>'

    def leave(self, spid, delay, first, shape):
        return self.effect(spid, 10, "exit", delay, first, self.fx("out", "fade", spid, 300) + self.visible(spid, "hidden", 299), 0, shape)

    def travel(self, spid, delay, dur, path, first, shape):
        appear = self.effect(spid, 1, "entr", delay, first, self.visible(spid, "visible"), 0, shape)
        route = "M 0 0 " + " ".join(f"L {x:.5f} {y:.5f}" for x, y in path[1:]) + " E"
        body = (f'<p:animMotion origin="layout" path="{route}" pathEditMode="relative" ptsTypes="{"A" * len(path)}">'
                f'{self.behaviour(spid, dur, ["ppt_x", "ppt_y"])}</p:animMotion>')
        move = self.effect(spid, 0, "path", delay, False, body, 0, shape)
        return appear + move + self.effect(spid, 1, "exit", delay + dur, False, self.visible(spid, "hidden"), 0, shape)


def group(tree, rows):
    """Turn the parts of one element into one group (or keep the single shape); return element id -> (shape id, is a shape)."""
    parts, ids = {}, {}
    for el in list(tree):
        c = el.find(".//p:cNvPr", NS)
        if c is not None and c.get("name", "").count("§") == 2:
            parts.setdefault(c.get("name").split("§")[0], []).append(el)
    top = max(int(c.get("id")) for c in tree.iter(q("p:cNvPr")))
    for row in rows:
        els = parts[row["id"]]
        if len(els) == 1 and not row.get("rot"):
            c = els[0].find(".//p:cNvPr", NS)
            c.set("name", row["name"])
            ids[row["id"]] = (c.get("id"), els[0].tag == q("p:sp"))
            continue
        top += 1
        x0 = y0 = float("inf")
        x1 = y1 = 0
        for k, el in enumerate(els):
            c = el.find(".//p:cNvPr", NS)
            c.set("name", f'{row["name"]} part {k + 1}')
            off, ext = el.find(".//a:off", NS), el.find(".//a:ext[@cx]", NS)
            x, y = int(off.get("x")), int(off.get("y"))
            x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x + int(ext.get("cx"))), max(y1, y + int(ext.get("cy")))
        rot = f' rot="{round((row["rot"] % 360) * 60000)}"' if row.get("rot") else ""
        name = row["name"].replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
        g = etree.fromstring(
            f'<p:grpSp xmlns:p="{P}" xmlns:a="{A}"><p:nvGrpSpPr><p:cNvPr id="{top}" name="{name}"/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            f'<p:grpSpPr><a:xfrm{rot}><a:off x="{x0}" y="{y0}"/><a:ext cx="{x1 - x0}" cy="{y1 - y0}"/><a:chOff x="{x0}" y="{y0}"/>'
            f'<a:chExt cx="{x1 - x0}" cy="{y1 - y0}"/></a:xfrm></p:grpSpPr></p:grpSp>')
        els[0].addprevious(g)
        g.extend(els)
        ids[row["id"]] = (str(top), False)
    return ids


def animate(xml, rows):
    root = etree.fromstring(xml)
    ids, t, clicks = group(root.find(".//p:spTree", NS), rows), Timing(), []
    for beat in range(1, max(r["b"] for r in rows) + 1):
        out = []
        for r in rows:
            spid, shape = ids[r["id"]]
            if r["b"] == beat:
                if r["fx"] == "flow":
                    out.append(t.travel(spid, r["d"], r["dur"], r["path"], not out, shape))
                else:
                    out.append(t.enter(spid, r["fx"], r["d"], not out, shape))
            if r.get("out") == beat:
                out.append(t.leave(spid, 0, not out, shape))
        clicks.append(f'<p:par><p:cTn id="{t.id()}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="{t.id()}" fill="hold">'
                      f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{"".join(out)}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')
    timing = (f'<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek">'
              f'<p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(clicks)}</p:childTnLst></p:cTn>'
              '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
              '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>'
              f'{"<p:bldLst>" + "".join(t.build) + "</p:bldLst>" if t.build else ""}</p:timing>')
    # A push to the left stands in for the camera move of the film.
    root.append(etree.fromstring(f'<p:transition xmlns:p="{P}" spd="med"><p:push dir="l"/></p:transition>'))
    root.append(etree.fromstring(timing))
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def main(src, timing, dst):
    slides = json.load(open(timing, encoding="utf-8"))
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item)
            if item.filename.startswith("ppt/slides/slide"):
                data = animate(data, slides[int(item.filename[16:-4]) - 1])
            zout.writestr(item, data)


if __name__ == "__main__":
    main(*sys.argv[1:])
