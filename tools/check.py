#!/usr/bin/env python3
"""Local sanity checks for README plates and generators."""
from __future__ import annotations

import os
import re
import tempfile
import xml.etree.ElementTree as ET

import contrib_svg
import xmas_svg


def _check_style_balanced(name: str, raw: str) -> None:
    for style in re.findall(r"<style>(.*?)</style>", raw, re.S):
        assert 'fill="' not in style, f"{name}: invalid CSS fill= in <style>"
        depth = 0
        for ch in style:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                assert depth >= 0, f"{name}: stray closing brace in <style>"
        assert depth == 0, f"{name}: unclosed brace in <style>"


def main() -> int:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    readme = open(os.path.join(root, "README.md"), encoding="utf-8").read()
    imgs = re.findall(r'<img\s+[^>]*src="([^"]+)"', readme)
    assert imgs, "README.md has no <img> plates"

    mode = "space" if "space.svg" in imgs else "xmas" if "xmas.svg" in imgs else "mono"
    for name in imgs:
        path = os.path.join(root, name)
        assert os.path.isfile(path), f"missing plate: {name}"
        raw = open(path, encoding="utf-8").read()
        el = ET.fromstring(raw)
        assert el.attrib.get("width") == "781", f"{name}: width={el.attrib.get('width')}, expected 781"
        if mode == "space":
            assert 'class="xmas-lights"' not in raw, f"{name}: unexpected Christmas lights in space mode"
            if name == "space.svg":
                assert "event-horizon" in raw, "space.svg: missing event-horizon group"
            else:
                assert 'class="space-stars"' in raw, f"{name}: missing space dust layer"
        elif mode == "xmas":
            assert 'id="card-clip"' in raw, f"{name}: missing rounded card-clip frame"
            assert 'class="snow"' in raw, f"{name}: missing falling snow layer"
            assert 'class="xmas-lights"' in raw, f"{name}: missing Christmas lights"
        else:
            assert 'id="card-clip"' in raw, f"{name}: missing rounded card-clip frame"
            assert 'class="xmas-lights"' not in raw, f"{name}: unexpected Christmas lights in mono mode"
        _check_style_balanced(name, raw)

    # Smoke-test contrib_svg parser/builder without network.
    sample = (
        '<h2>12 contributions in the last year</h2>'
        '<td id="contribution-day-component-0-0" data-date="2026-01-01" data-level="2"></td>'
        '<tool-tip for="contribution-day-component-0-0">12 contributions on Jan 1</tool-tip>'
    )
    cells, total, active = contrib_svg.parse(sample)
    assert total == 12 and active == 1 and len(cells) == 1
    with tempfile.NamedTemporaryFile(suffix=".svg") as tmp:
        w, h = contrib_svg.build(cells, total, active, tmp.name, space=True)
        assert w == 781 and h >= 164
        ET.parse(tmp.name)
    with tempfile.NamedTemporaryFile(suffix=".svg") as tmp:
        w, h = xmas_svg.build(tmp.name)
        assert (w, h) == (781, xmas_svg.H)
        ET.parse(tmp.name)

    print(f"ok ({mode}): {len(imgs)} plates valid · width 781px · contrib & xmas ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
