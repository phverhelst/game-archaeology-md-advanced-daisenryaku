"""Joins explorer/index.html and its scripts into a single page. Usage: python3 tools/bundle.py OUTPUT.html"""
import os, re, sys
E = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'explorer')
def put(m):
    js = open(os.path.join(E, m[1]), encoding='utf-8').read(); assert '</script' not in js; return '<script>\n' + js + '</script>'
page, n = re.subn(r'<script src="(\w+\.js)"></script>', put, open(os.path.join(E, 'index.html'), encoding='utf-8').read()); assert n == 7
open(sys.argv[1], 'w', encoding='utf-8').write(page)
