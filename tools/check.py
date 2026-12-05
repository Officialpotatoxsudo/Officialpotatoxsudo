#!/usr/bin/env python3
"""Local sanity checks for README plates and generators."""
from __future__ import annotations

import os
import re
import tempfile
import xml.etree.ElementTree as ET

import contrib_svg
import xmas_svg


def main() -> int:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    readme = open(os.path.join(root, "README.md"), encoding="utf-8").read()
    imgs = re.findall(r'<img\s+[^>]*src="([^"]+)"', readme)
    assert imgs, "README.md has no <img> plates"

    is_xmas = "xmas.svg" in imgs
    for name in imgs:
        path = os.path.join(root, name)
        assert os.path.isfile(path), f"missing plate: {name}"
        raw = open(path, encoding="utf-8").read()
        el = ET.fromstring(raw)
        assert el.attrib.get("width") == "781", f"{name}: width={el.attrib.get('width')}, expected 781"
        assert 'id="card-clip"' in raw, f"{name}: missing rounded card-clip frame"
        if is_xmas:
            assert 'class="snow"' in raw, f"{name}: missing falling snow layer"
            assert 'class="xmas-lights"' in raw, f"{name}: missing Christmas lights"
        else:
            assert 'class="xmas-lights"' not in raw, f"{name}: unexpected Christmas lights in mono mode"
        for style in re.findall(r"<style>(.*?)</style>", raw, re.S):
            assert 'fill="' not in style, f"{name}: invalid CSS fill= in <style>"

    # Smoke-test contrib_svg parser/builder without network.
    sample = (
        '<h2>12 contributions in the last year</h2>'
        '<td id="contribution-day-component-0-0" data-date="2026-01-01" data-level="2"></td>'
        '<tool-tip for="contribution-day-component-0-0">12 contributions on Jan 1</tool-tip>'
    )
    cells, total, active = contrib_svg.parse(sample)
    assert total == 12 and active == 1 and len(cells) == 1
    with tempfile.NamedTemporaryFile(suffix=".svg") as tmp:
        w, h = contrib_svg.build(cells, total, active, tmp.name, xmas=True)
        assert (w, h) == (781, 164)
        ET.parse(tmp.name)
    with tempfile.NamedTemporaryFile(suffix=".svg") as tmp:
        w, h = xmas_svg.build(tmp.name)
        assert (w, h) == (781, xmas_svg.H)
        ET.parse(tmp.name)

    print(f"ok: {len(imgs)} plates valid · width 781px · contrib & xmas ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
