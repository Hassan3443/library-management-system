#!/usr/bin/env python3
"""Wrap dfd1.svg in a fixed 4961 x 3508 px page so headless Chrome can
screenshot it at exactly A3 landscape 300 dpi."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
svg = open(os.path.join(HERE, "dfd1.svg")).read()
svg = svg.replace('width="420mm" height="297mm"', 'width="4961" height="3508"', 1)
html = ('<!doctype html><html><head><meta charset="utf-8"><style>'
        'html,body{margin:0;padding:0;background:#fff;}svg{display:block;}'
        '</style></head><body>' + svg + '</body></html>')
open(os.path.join(HERE, "render.html"), "w").write(html)
print("wrote render.html")
