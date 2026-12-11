#!/usr/bin/env python3
"""Merge lane JSON files into data.js (DS_SCOPE / DS_LESSONS / DS_QUESTIONS / DS_TERMS)."""
import json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
scope = json.loads((root / "data" / "scope-map.json").read_text(encoding="utf-8"))
lessons, questions, terms = [], [], []
for lane in "ABC":
    base = root / "data" / "lanes" / lane
    lessons += json.loads((base / "lessons.json").read_text(encoding="utf-8"))
    questions += json.loads((base / "questions.json").read_text(encoding="utf-8"))
    terms += json.loads((base / "terms.json").read_text(encoding="utf-8"))

out = (
    "window.DS_SCOPE = " + json.dumps(scope, ensure_ascii=False) + ";\n"
    "window.DS_LESSONS = " + json.dumps(lessons, ensure_ascii=False) + ";\n"
    "window.DS_QUESTIONS = " + json.dumps(questions, ensure_ascii=False) + ";\n"
    "window.DS_TERMS = " + json.dumps(terms, ensure_ascii=False) + ";\n"
    'window.DS_CONTENT_VERSION = "2026-12-11.1";\n'
)
(root / "data.js").write_text(out, encoding="utf-8")
print(f"lessons={len(lessons)} questions={len(questions)} terms={len(terms)} bytes={len(out.encode())}")
