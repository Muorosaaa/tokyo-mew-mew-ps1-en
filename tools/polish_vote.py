"""Check dialogue proposals and host a local ballot. Never writes game files.

Run work/script/dump.py first. Supply a review folder containing proposals.tsv
(sheet row, English with / for breaks, note). Use check, export, then vote.
"""
import argparse
import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import build
from encode import encode
from fit import check
from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
ENDS = (637, 1171, 1642, 2101, 2561, 3013, 3485, 3935, 4237, 4730, 5205, 5294)
TAGS = dict(zip("AVNECGL", "Accuracy Voice Naturalness Emotion Consistency Grammar Layout".split()))
VOTE_CODES = {"_": " "}


def index():
    data = json.loads((ROOT / "work/script/script.json").read_text(encoding="utf8"))
    rows = [x for x in data if x["en"] and re.search("[぀-ヿ一-鿿]", x["jp"])]
    assert len(rows) == ENDS[-1]
    return {str(i): x for i, x in enumerate(rows, 1)}


def glossary():
    return None


def problems(x, value, terms):
    errors = check(value)
    try:
        encode(value)
    except ValueError as exc:
        errors.append(str(exc))
    codes = r"\{[0-9a-f]+\}|<[0-9a-f]{2}>"
    if re.findall(codes, value) != re.findall(codes, x["en"]):
        errors.append("control codes changed")
    if "「" in x["en"] and value.count("「") != x["en"].count("「"):
        errors.append("choice count changed")
    return errors


def check_space(rows, proposals):
    # Exercise the actual allocator on each entry in memory, including the
    # unchanged lines that supply spare space. No output archive is made.
    disc = (ROOT / "orig/D_SCE.BIN").read_bytes()
    bounds = build.entry_bounds(disc)
    changes = defaultdict(dict)
    for key, value in proposals.items():
        x = rows[key]
        changes[x["entry"]][x["line"]] = (key, value)
    baseline = defaultdict(dict)
    for x in json.loads((ROOT / "work/script/script.json").read_text(encoding="utf8")):
        if x["en"]:
            baseline[x["entry"]][x["line"]] = x["en"]
    bad = []
    for n, group in changes.items():
        start, end = bounds[n]
        e = disc[start:end]
        messages = build.find_messages(e)
        for at, _, _ in build.EXTRA.get(n, []):
            p = at + 2
            messages.append(dict(at=at, hdr=e[at:p], text_at=p, end=p+build.textlen(e,p),
                                 spk=None, mode=e[at+1]))
        tr = baseline[n].copy()
        def excess(k):
            m = messages[k]
            return len(encode(group[k][1])) - (m["end"]-m["text_at"]-1)
        for k in sorted(group, key=excess):
            key, value = group[k]
            try:
                build.rebuild(e, messages, {**baseline[n], k:value})
            except RuntimeError:
                bad.append((key, "alone", excess(k)))
            try:
                tr[k] = value
                build.rebuild(e, messages, tr)
            except RuntimeError:
                tr[k] = baseline[n][k]
                bad.append((key, excess(k)))
    return bad


def ballot(folder, rows):
    proposals, notes = {}, {}
    for line in (folder / "proposals.tsv").read_text(encoding="utf8").splitlines():
        key, value, note = line.split("\t")
        assert key not in proposals
        proposals[key] = value.replace("/", "\n")
        notes[key] = f"[{TAGS[note[0]]}] {note[2:]}" if note[0] in TAGS else note
    errors = {}
    for key, value in proposals.items():
        issues = problems(rows[key], value, None)
        if value == rows[key]["en"]:
            issues.append("unchanged")
        if issues:
            errors[key] = issues
    print("issues", errors)
    space = check_space(rows, {k:v for k,v in proposals.items() if k not in errors})
    print("space (row, bytes over original slot)", space)
    if errors or space:
        sys.exit(1)
    table = []
    for key in sorted(proposals, key=int):
        x = rows[key]
        chapter = next(i for i, last in enumerate(ENDS, 1) if int(key) <= last)
        jp = re.sub(r"<([0-9a-f]{2})>", lambda m: JP.get(int(m[1], 16), m[0]), x["jp"])
        table.append(dict(Key=key, Chapter=f"Chapter {chapter:02}", Speaker=x["speaker"] or "Narration",
                          Limit="30 / 30 / 28", Japanese=jp.replace("/","\n").replace("_"," "),
                          English=x["en"], Proposed=proposals[key], Note=notes[key], Check="ok"))
    print(len(table), "rows", len({(r["Japanese"],r["English"],r["Proposed"]) for r in table}), "cards")
    print(Counter(r["Chapter"] for r in table))
    return table


JP = {i+1:c for i,c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")}
JP.update({0x36+i:str(i) for i in range(10)})
JP.update({0x48:"-", 0x4a:"%"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "export", "vote"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("--port", type=int, default=8876)
    args = parser.parse_args()
    folder = args.folder.resolve()
    rows = index()
    sys.modules["batches"] = sys.modules[__name__]
    spec = importlib.util.spec_from_file_location("review", Path(SKILL)/"assets/review.py")
    review = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(review)
    snapshot = folder/"snapshot.json"
    sheet = folder/"review.csv"
    if args.mode == "vote":
        snap = json.loads(snapshot.read_text(encoding="utf8"))
        assert snap["en"] == {k:x["en"] for k,x in rows.items()}, "export changed"
        return review.vote(folder, args.port)
    table = ballot(folder, rows)
    if args.mode == "export":
        if snapshot.exists() or sheet.exists() or (folder/"review.xlsx").exists():
            sys.exit("Use a new review directory to preserve existing votes.")
        snapshot.write_text(json.dumps(dict(exported="TokyoMewMew-"+folder.name,
                            en={k:x["en"] for k,x in rows.items()}), ensure_ascii=False), encoding="utf8")
        review.write_sheet(sheet, table)


if __name__ == "__main__":
    main()
