#!/usr/bin/env python3
"""
mindmap-skill/scripts/render.py
Zero-dependency renderer that converts a Markdown outline or JSON tree
(or multiple merged JSON chapter parts) into:
  1. Standalone offline interactive XMind HTML (using assets/template.html)
  2. Clean standalone vector SVG (cubic Bezier XMind layout)
  3. Optional high-DPI PNG (via cairosvg / playwright if installed)
Also performs structural validation (unique IDs, depth stats, L3 atomicity audit).
"""

import argparse
import html as html_lib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PALETTE = [
    "#475569",  # slate
    "#2563eb",  # blue
    "#0891b2",  # cyan
    "#059669",  # emerald
    "#dc2626",  # crimson
    "#ea580c",  # orange
    "#7c3aed",  # violet
    "#0d9488",  # teal
    "#db2777",  # pink
]

TAG_RE = re.compile(r"\s*\[(hot|star|trap):([^\]]+)\]\s*$")


def extract_tag(text: str) -> Tuple[str, Optional[Dict[str, str]]]:
    m = TAG_RE.search(text)
    if not m:
        return text.strip(), None
    clean = text[: m.start()].strip()
    return clean, {"type": m.group(1), "text": m.group(2).strip()}


def parse_markdown(md_text: str) -> Dict[str, Any]:
    """Parse a 4-level Markdown outline (# / ## / ### / #### / -) into JSON tree."""
    root: Dict[str, Any] = {
        "id": "root",
        "label": "思维导图总览",
        "sub": "XMind 4级知识导图",
        "children": [],
    }
    cur_l1: Optional[Dict[str, Any]] = None
    cur_l2: Optional[Dict[str, Any]] = None
    cur_l3: Optional[Dict[str, Any]] = None

    c1 = c2 = c3 = c4 = 0

    for raw in md_text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# ") and not line.startswith("## "):
            lbl, _ = extract_tag(line[2:])
            root["label"] = lbl
        elif line.startswith("> ") and cur_l1 is None:
            root["sub"] = line[2:].strip()
        elif line.startswith("## "):
            c1 += 1
            c2 = c3 = c4 = 0
            lbl, tag = extract_tag(line[3:])
            node: Dict[str, Any] = {
                "id": f"ch{c1}",
                "label": lbl,
                "children": [],
            }
            if tag:
                node["tag"] = tag
            root["children"].append(node)
            cur_l1, cur_l2, cur_l3 = node, None, None
        elif line.startswith("### "):
            if cur_l1 is None:
                c1 += 1
                cur_l1 = {"id": f"ch{c1}", "label": "默认章节", "children": []}
                root["children"].append(cur_l1)
            c2 += 1
            c3 = c4 = 0
            lbl, tag = extract_tag(line[4:])
            node = {"id": f"{cur_l1['id']}-{c2}", "label": lbl, "children": []}
            if tag:
                node["tag"] = tag
            cur_l1["children"].append(node)
            cur_l2, cur_l3 = node, None
        elif line.startswith("#### "):
            if cur_l2 is None:
                if cur_l1 is None:
                    c1 += 1
                    cur_l1 = {"id": f"ch{c1}", "label": "默认章节", "children": []}
                    root["children"].append(cur_l1)
                c2 += 1
                cur_l2 = {"id": f"{cur_l1['id']}-{c2}", "label": "核心模块", "children": []}
                cur_l1["children"].append(cur_l2)
            c3 += 1
            c4 = 0
            lbl, tag = extract_tag(line[5:])
            node = {"id": f"{cur_l2['id']}-{c3}", "label": lbl, "children": []}
            if tag:
                node["tag"] = tag
            cur_l2["children"].append(node)
            cur_l3 = node
        elif re.match(r"^[-*+]\s+", line):
            content = re.sub(r"^[-*+]\s+", "", line)
            lbl, tag = extract_tag(content)
            target = cur_l3 or cur_l2 or cur_l1
            if target is None:
                c1 += 1
                cur_l1 = {"id": f"ch{c1}", "label": "要点", "children": []}
                root["children"].append(cur_l1)
                target = cur_l1
            c4 += 1
            node = {"id": f"{target['id']}-item{c4}", "label": lbl}
            if tag:
                node["tag"] = tag
            target.setdefault("children", []).append(node)

    return root


def normalize_tree(root: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure root metadata, balanced left/right sides, colors, short labels, and IDs."""
    root.setdefault("id", "root")
    root.setdefault("label", "思维导图")
    root.setdefault("sub", "XMind 知识导图")
    chapters = root.setdefault("children", [])
    half = len(chapters) // 2

    for idx, ch in enumerate(chapters):
        ch.setdefault("id", f"ch{idx + 1}")
        ch.setdefault("color", PALETTE[idx % len(PALETTE)])
        ch.setdefault("side", "left" if idx < half else "right")
        if "short" not in ch:
            lbl = ch.get("label", "")
            ch["short"] = lbl if len(lbl) <= 10 else lbl[:10]

    def fill_ids(node: Dict[str, Any], prefix: str) -> None:
        for i, child in enumerate(node.get("children", []), 1):
            if not child.get("id"):
                child["id"] = f"{prefix}-{i}"
            fill_ids(child, child["id"])

    fill_ids(root, "n")
    return root


def validate_tree(root: Dict[str, Any]) -> Dict[str, Any]:
    """Audit IDs, depth distribution, compound L3 titles, and compressed L4 items."""
    seen_ids = set()
    dup_ids: List[str] = []
    empty_labels: List[str] = []
    lvl_counts = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    compound_l3: List[str] = []
    compressed_l4: List[str] = []

    def walk(n: Dict[str, Any], lvl: int) -> None:
        lvl_counts[min(lvl, 5)] += 1
        nid = n.get("id", "")
        if nid in seen_ids:
            dup_ids.append(nid)
        seen_ids.add(nid)
        lbl = (n.get("label") or "").strip()
        if not lbl:
            empty_labels.append(nid)
        if lvl == 3 and (" · " in lbl or " & " in lbl or "&" in lbl):
            compound_l3.append(f"{nid}: {lbl}")
        if lvl == 4 and lbl.count("·") >= 3:
            compressed_l4.append(f"{nid}: {lbl[:40]}")
        for c in n.get("children", []):
            walk(c, lvl + 1)

    walk(root, 0)
    return {
        "total": len(seen_ids),
        "by_level": lvl_counts,
        "dup_ids": dup_ids,
        "empty_labels": empty_labels,
        "compound_l3": compound_l3,
        "compressed_l4": compressed_l4,
    }


def render_html(
    root: Dict[str, Any],
    template_path: Path,
    out_path: Path,
    title: Optional[str] = None,
    badge: str = "XMind 冲刺版",
    storage_key: str = "mindmap_mastered_v1",
) -> None:
    tpl = template_path.read_text(encoding="utf-8")
    page_title = title or f"{root['label']} · XMind 思维导图"
    header_title = title or root["label"]

    out = (
        tpl.replace("__PAGE_TITLE__", html_lib.escape(page_title))
        .replace("__BADGE_TEXT__", html_lib.escape(badge))
        .replace("__HEADER_TITLE__", html_lib.escape(header_title))
        .replace("__STORAGE_KEY__", re.sub(r"[^a-zA-Z0-9_-]", "_", storage_key))
        .replace("__MINDMAP_DATA__", json.dumps(root, ensure_ascii=False, indent=2))
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out, encoding="utf-8")


# ---------------- Pure-Python Vector SVG Renderer ----------------

def _char_width(ch: str) -> float:
    return 1.0 if ord(ch) > 127 else 0.56


def _wrap_text(text: str, max_units: float) -> List[str]:
    lines: List[str] = []
    cur = ""
    w = 0.0
    for ch in text:
        cw = _char_width(ch)
        if w + cw > max_units and cur:
            lines.append(cur)
            cur = ch
            w = cw
        else:
            cur += ch
            w += cw
    if cur:
        lines.append(cur)
    return lines or [""]


def render_svg(root: Dict[str, Any], out_svg: Path, layout: str = "balanced") -> None:
    """Render a clean standalone XMind-style SVG with cubic Bezier curves."""
    font_sizes = {0: 17, 1: 14, 2: 12.5, 3: 12, 4: 11.5}
    pad_x = {0: 20, 1: 14, 2: 11, 3: 10, 4: 9}
    pad_y = {0: 12, 1: 8, 2: 6, 3: 5, 4: 4.5}
    gap_x = [60, 48, 38, 32]
    gap_y = [22, 14, 9, 6]

    nodes_meta: List[Dict[str, Any]] = []

    def measure(node: Dict[str, Any], lvl: int, color: str, direction: int) -> Dict[str, Any]:
        fs = font_sizes[min(lvl, 4)]
        px = pad_x[min(lvl, 4)]
        py = pad_y[min(lvl, 4)]
        lbl = node.get("label", "")
        max_units = 28.0 if lvl >= 4 else 40.0
        lines = _wrap_text(lbl, max_units)
        max_line_w = max(sum(_char_width(c) for c in ln) * fs for ln in lines)
        w = max_line_w + px * 2
        line_h = fs * 1.42
        h = len(lines) * line_h + py * 2
        if lvl == 0 and node.get("sub"):
            sub_w = sum(_char_width(c) for c in node["sub"]) * 11 + px * 2
            w = max(w, sub_w)
            h += 16

        m = {
            "node": node,
            "lvl": lvl,
            "color": color if lvl > 0 else "#1e293b",
            "dir": direction,
            "lines": lines,
            "fs": fs,
            "px": px,
            "py": py,
            "line_h": line_h,
            "w": w,
            "h": h,
            "children": [],
        }
        for c in node.get("children", []):
            c_dir = (
                (1 if layout == "right" or c.get("side") != "left" else -1)
                if lvl == 0
                else direction
            )
            c_color = c.get("color", PALETTE[0]) if lvl == 0 else color
            m["children"].append(measure(c, lvl + 1, c_color, c_dir))
        return m

    tree = measure(root, 0, "#1e293b", 0)

    def calc_sub_h(m: Dict[str, Any]) -> float:
        kids = m["children"]
        if not kids:
            m["sub_h"] = m["h"]
            return m["sub_h"]
        gy = gap_y[min(m["lvl"], len(gap_y) - 1)]
        total = sum(calc_sub_h(k) for k in kids) + gy * (len(kids) - 1)
        m["sub_h"] = max(m["h"], total)
        return m["sub_h"]

    def place(m: Dict[str, Any], x: float, cy: float, direction: int) -> None:
        m["y"] = cy - m["h"] / 2
        m["x"] = x if direction == 1 else x - m["w"]
        nodes_meta.append(m)
        kids = m["children"]
        if not kids:
            return
        gx = gap_x[min(m["lvl"], len(gap_x) - 1)]
        gy = gap_y[min(m["lvl"], len(gap_y) - 1)]
        total = sum(k["sub_h"] for k in kids) + gy * (len(kids) - 1)
        cur_y = cy - total / 2
        anchor_x = (m["x"] + m["w"] + gx) if direction == 1 else (m["x"] - gx)
        for k in kids:
            place(k, anchor_x, cur_y + k["sub_h"] / 2, direction)
            cur_y += k["sub_h"] + gy

    tree["x"] = -tree["w"] / 2
    tree["y"] = -tree["h"] / 2
    nodes_meta.append(tree)

    right_kids = [k for k in tree["children"] if k["dir"] == 1]
    left_kids = [k for k in tree["children"] if k["dir"] == -1]

    for side_kids, d in ((right_kids, 1), (left_kids, -1)):
        if not side_kids:
            continue
        for k in side_kids:
            calc_sub_h(k)
        total = sum(k["sub_h"] for k in side_kids) + gap_y[0] * (len(side_kids) - 1)
        cur_y = -total / 2
        start_x = (tree["x"] + tree["w"] + gap_x[0]) if d == 1 else (tree["x"] - gap_x[0])
        for k in side_kids:
            place(k, start_x, cur_y + k["sub_h"] / 2, d)
            cur_y += k["sub_h"] + gap_y[0]

    min_x = min(m["x"] for m in nodes_meta) - 40
    max_x = max(m["x"] + m["w"] for m in nodes_meta) + 40
    min_y = min(m["y"] for m in nodes_meta) - 40
    max_y = max(m["y"] + m["h"] for m in nodes_meta) + 40
    vb_w, vb_h = max_x - min_x, max_y - min_y

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{vb_w:.0f}" height="{vb_h:.0f}" '
        f'viewBox="{min_x:.1f} {min_y:.1f} {vb_w:.1f} {vb_h:.1f}" '
        f'style="background:#f6f8fc;font-family:\'PingFang SC\',\'Microsoft YaHei\',sans-serif;">'
    ]

    # Edges
    def draw_edges(parent: Dict[str, Any]) -> None:
        for child in parent["children"]:
            d = child["dir"]
            x1 = (parent["x"] + parent["w"]) if d == 1 else parent["x"]
            y1 = parent["y"] + parent["h"] / 2
            x2 = child["x"] if d == 1 else (child["x"] + child["w"])
            y2 = child["y"] + child["h"] / 2
            dx = abs(x2 - x1)
            cp1x = x1 + d * dx * 0.46
            cp2x = x2 - d * dx * 0.46
            sw = 3.2 if child["lvl"] == 1 else (2.1 if child["lvl"] == 2 else (1.5 if child["lvl"] == 3 else 1.1))
            svg_parts.append(
                f'<path d="M {x1:.1f} {y1:.1f} C {cp1x:.1f} {y1:.1f}, {cp2x:.1f} {y2:.1f}, {x2:.1f} {y2:.1f}" '
                f'fill="none" stroke="{child["color"]}" stroke-width="{sw}" stroke-opacity="0.72" stroke-linecap="round"/>'
            )
            draw_edges(child)

    draw_edges(tree)

    # Nodes
    for m in nodes_meta:
        lvl = m["lvl"]
        x, y, w, h = m["x"], m["y"], m["w"], m["h"]
        rx = 14 if lvl == 0 else (10 if lvl == 1 else (8 if lvl == 2 else 6))
        if lvl == 0:
            fill, stroke, sw, txt_fill, fw = "#0f172a", "#2563eb", 2.0, "#ffffff", "700"
        elif lvl == 1:
            fill, stroke, sw, txt_fill, fw = m["color"], m["color"], 1.0, "#ffffff", "700"
        elif lvl == 2:
            fill, stroke, sw, txt_fill, fw = "#ffffff", m["color"], 1.6, "#0f172a", "700"
        elif lvl == 3:
            fill, stroke, sw, txt_fill, fw = "#ffffff", "#cbd5e1", 1.0, "#0f172a", "600"
        else:
            fill, stroke, sw, txt_fill, fw = "#ffffff", "#e2e8f0", 1.0, "#334155", "400"

        svg_parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        )
        if lvl == 3:
            svg_parts.append(
                f'<rect x="{x:.1f}" y="{y + 2:.1f}" width="3.5" height="{h - 4:.1f}" rx="1.5" fill="{m["color"]}"/>'
            )

        ty = y + m["py"] + m["fs"] * 0.92
        for ln in m["lines"]:
            svg_parts.append(
                f'<text x="{x + m["px"]:.1f}" y="{ty:.1f}" font-size="{m["fs"]}" '
                f'font-weight="{fw}" fill="{txt_fill}">{html_lib.escape(ln)}</text>'
            )
            ty += m["line_h"]
        if lvl == 0 and m["node"].get("sub"):
            svg_parts.append(
                f'<text x="{x + m["px"]:.1f}" y="{ty + 2:.1f}" font-size="11" '
                f'fill="#cbd5e1">{html_lib.escape(m["node"]["sub"])}</text>'
            )

    svg_parts.append("</svg>")
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text("\n".join(svg_parts), encoding="utf-8")


def render_png(svg_path: Path, png_path: Path, scale: float = 2.0) -> bool:
    """Convert SVG to PNG using cairosvg if available."""
    try:
        import cairosvg  # type: ignore

        png_path.parent.mkdir(parents=True, exist_ok=True)
        cairosvg.svg2png(url=str(svg_path), write_to=str(png_path), scale=scale)
        return True
    except ImportError:
        print(
            "[WARN] PNG export requires `cairosvg` (`pip install cairosvg`). "
            "HTML and SVG outputs were still generated cleanly.",
            file=sys.stderr,
        )
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Render Markdown/JSON outline into XMind HTML / SVG / PNG.")
    parser.add_argument("-i", "--input", help="Input .json or .md file")
    parser.add_argument("--merge", nargs="+", help="Merge multiple chapter JSON array files into one root tree")
    parser.add_argument("--root-label", default="知识总览思维导图", help="Root label when using --merge")
    parser.add_argument("--root-sub", default="4级详尽考点 · XMind 冲刺版", help="Root subtitle when using --merge")
    parser.add_argument("-o", "--output", help="Output interactive HTML path")
    parser.add_argument("--svg", help="Output standalone vector SVG path")
    parser.add_argument("--png", help="Output PNG path (requires cairosvg)")
    parser.add_argument("--layout", choices=["balanced", "right"], default="balanced", help="SVG layout mode")
    parser.add_argument("--title", help="HTML page title & header title")
    parser.add_argument("--badge", default="XMind 冲刺版", help="Header badge text")
    parser.add_argument("--storage-key", default="mindmap_mastered_v1", help="localStorage key for mastery state")
    parser.add_argument("--validate-only", action="store_true", help="Only run structure audit without rendering")
    args = parser.parse_args()

    if not args.input and not args.merge:
        parser.error("Provide either -i/--input or --merge.")

    if args.merge:
        chapters: List[Dict[str, Any]] = []
        for p in args.merge:
            data = json.loads(Path(p).read_text(encoding="utf-8"))
            if isinstance(data, list):
                chapters.extend(data)
            elif isinstance(data, dict):
                chapters.append(data)
        root: Dict[str, Any] = {
            "id": "root",
            "label": args.root_label,
            "sub": args.root_sub,
            "children": chapters,
        }
    else:
        in_path = Path(args.input)
        text = in_path.read_text(encoding="utf-8")
        if in_path.suffix.lower() in {".md", ".markdown", ".txt"}:
            root = parse_markdown(text)
        else:
            raw = json.loads(text)
            if isinstance(raw, list):
                root = {"id": "root", "label": args.root_label, "sub": args.root_sub, "children": raw}
            else:
                root = raw

    root = normalize_tree(root)
    report = validate_tree(root)

    print(f"[AUDIT] Total nodes: {report['total']} | By level: {report['by_level']}")
    if report["dup_ids"]:
        print(f"[ERROR] Duplicate IDs: {report['dup_ids']}", file=sys.stderr)
        return 1
    if report["empty_labels"]:
        print(f"[ERROR] Empty labels: {report['empty_labels']}", file=sys.stderr)
        return 1
    if report["compound_l3"]:
        print(f"[WARN] Possible compound L3 titles ({len(report['compound_l3'])}):")
        for item in report["compound_l3"][:10]:
            print(f"  - {item}")
    if report["compressed_l4"]:
        print(f"[WARN] Possible compressed L4 items ({len(report['compressed_l4'])}):")
        for item in report["compressed_l4"][:10]:
            print(f"  - {item}")

    if args.validate_only:
        return 0

    skill_dir = Path(__file__).resolve().parent.parent
    template_path = skill_dir / "assets" / "template.html"

    if args.output:
        render_html(
            root,
            template_path=template_path,
            out_path=Path(args.output),
            title=args.title,
            badge=args.badge,
            storage_key=args.storage_key,
        )
        print(f"[OK] Rendered HTML: {args.output}")

    svg_target: Optional[Path] = Path(args.svg) if args.svg else None
    if args.png and not svg_target:
        svg_target = Path(args.png).with_suffix(".svg")

    if svg_target:
        render_svg(root, svg_target, layout=args.layout)
        print(f"[OK] Rendered SVG:  {svg_target}")

    if args.png and svg_target:
        if render_png(svg_target, Path(args.png)):
            print(f"[OK] Rendered PNG:  {args.png}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
