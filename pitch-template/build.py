#!/usr/bin/env python3
"""Build one brand's pitch-video script and clip cue sheet.

    python3 build.py brands/canyon-air.yaml
    python3 build.py brands/canyon-air.yaml --reroll     # new clip picks
    python3 build.py brands/canyon-air.yaml --dry-run    # don't record picks

It fills script_template.md with the brand file, and picks one clip variant
per slot from library/clips.yaml. Picks favour the variants other brands have
used least, so every brand gets a different video. They are recorded in
library/registry.json; building the same brand again keeps its picks unless
you pass --reroll.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "script_template.md"
LIBRARY = ROOT / "library" / "clips.yaml"
REGISTRY = ROOT / "library" / "registry.json"
OUT = ROOT / "out"

VAR_RE = re.compile(r"\{\{(join_or:|join:)?([\w.]+)\}\}")
SLOT_LINE_RE = re.compile(r"^\{\{slot:(\w+)(?:\.(\w+))?(?:\|(.*))?\}\}$")
PROFANITY_RE = re.compile(r"\[\[([^|\]]*)\|([^\]]*)\]\]")
# Fish Audio s3-pro delivery tags: [free-text direction] and paired tags.
DIRECTION_RE = re.compile(r"\[([a-z][a-z ,'\-]*)\](?!\()")
PAIR_RE = re.compile(r"<(emphasis|forceful|fast|slow|soft|stress|whisper)>(.*?)</\1>", re.S)

# Words that soften a pitch. TONE.md explains the rule.
HEDGES = [
    "might", "maybe", "perhaps", "potentially", "possibly", "hopefully", "somewhat",
    "we think", "we believe", "we feel", "we'd love", "feel free", "just wanted",
    "could help", "may help", "solutions", "leverage", "synergy", "seamless", "robust",
]
LONG_SENTENCE = 22  # words
# The voice is the devil on the owner's shoulder: smooth, sly, never shouting.
LOUD_DELIVERY = re.compile(r"<forceful>|\[[^\]]*\b(angry|yell\w*|shout\w*|scream\w*|aggressive|intense|loud)\b[^\]]*\]", re.I)

# Slots that use many sources are picked first so the smaller slots work
# around them.
PICK_FIRST = ["thread", "cold_open", "close"]


class BuildError(Exception):
    pass


# ───────────────────────────── text filling ─────────────────────────────

def lookup(brand: dict, path: str):
    node = brand
    for key in path.split("."):
        if not isinstance(node, dict) or key not in node:
            raise KeyError(path)
        node = node[key]
    return node


def join_list(items, last_word):
    items = [str(i) for i in items]
    if len(items) < 2:
        return "".join(items)
    return f"{', '.join(items[:-1])} {last_word} {items[-1]}"


def fill_vars(text: str, brand: dict, missing: set) -> str:
    def sub(m):
        mode, path = m.group(1), m.group(2)
        try:
            value = lookup(brand, path)
        except KeyError:
            missing.add(path)
            return m.group(0)
        if mode == "join:":
            return join_list(value, "and")
        if mode == "join_or:":
            return join_list(value, "or")
        return str(value).strip()

    return VAR_RE.sub(sub, text)


def fill_profanity(text: str, explicit: bool) -> str:
    return PROFANITY_RE.sub(lambda m: m.group(1) if explicit else m.group(2), text)


def strip_delivery(text: str) -> str:
    """The words as spoken and captioned, without delivery tags."""
    text = PAIR_RE.sub(r"\2", DIRECTION_RE.sub("", text))
    return re.sub(r"[ \t]{2,}", " ", text).strip()


def show_delivery(text: str) -> str:
    """Delivery tags as the director reads them: hits in bold, directions in italics."""
    return DIRECTION_RE.sub(r"*[\1]*", PAIR_RE.sub(r"**\2**", text))


def spoken_sections(script: str):
    """(section, text with delivery tags) for every section, cue cards left out."""
    sections, name, buf = [], None, []
    for ln in script.splitlines():
        if ln.startswith("## "):
            if name and buf:
                sections.append((name, " ".join(buf)))
            name, buf = ln[3:].strip(), []
        elif name and ln.strip() and not ln.startswith((">", "#")):
            buf.append(ln.strip())
    if name and buf:
        sections.append((name, " ".join(buf)))
    return sections


def tone_check(sections) -> list[str]:
    notes = []
    for name, text in sections:
        for m in LOUD_DELIVERY.finditer(text):
            notes.append(f"{name}: shouty delivery tag '{m.group(0)}' (keep it smooth, see TONE.md)")
        plain = strip_delivery(text)
        low = plain.lower()
        for h in HEDGES:
            if re.search(rf"\b{re.escape(h)}\b", low):
                notes.append(f"{name}: soft word '{h}'")
        for sent in re.split(r"(?<=[.?!])\s+", plain):
            n = len(sent.split())
            if n > LONG_SENTENCE:
                notes.append(f"{name}: {n}-word sentence: \"{sent[:60]}…\"")
    return notes


# ───────────────────────────── picking ─────────────────────────────

def sources_of(variant: dict) -> set:
    src = variant.get("source", [])
    return {src} if isinstance(src, str) else set(src)


def eligible(variant: dict, brand: dict) -> bool:
    tags = set(variant.get("tags", []))
    if not brand.get("explicit", True) and "explicit" in tags:
        return False
    return not (tags & set(brand.get("avoid_tags", [])))


def tiebreak(*parts) -> str:
    return hashlib.sha256(":".join(map(str, parts)).encode()).hexdigest()


def pick_all(slot_order, library, brand, slug, registry, reroll):
    entry = registry["brands"].get(slug, {})
    seed = entry.get("seed", 0) + (1 if reroll else 0)
    previous = {} if reroll else entry.get("picks", {})
    pins = brand.get("pins", {}) or {}

    usage: dict[tuple, int] = {}
    for other_slug, other in registry["brands"].items():
        if other_slug == slug:
            continue
        for slot, vid in other.get("picks", {}).items():
            usage[(slot, vid)] = usage.get((slot, vid), 0) + 1

    ordered = [s for s in PICK_FIRST if s in slot_order] + [
        s for s in slot_order if s not in PICK_FIRST
    ]
    picks, used_sources, warnings = {}, set(), []

    for slot in ordered:
        variants = library[slot]["variants"]
        by_id = {v["id"]: v for v in variants}

        if slot in pins:
            if pins[slot] not in by_id:
                raise BuildError(f"pins.{slot}: no variant '{pins[slot]}' (have: {', '.join(by_id)})")
            choice = by_id[pins[slot]]
        else:
            pool = [v for v in variants if eligible(v, brand)]
            if not pool:
                raise BuildError(f"slot '{slot}': every variant is excluded by explicit/avoid_tags")
            fresh = [v for v in pool if not (sources_of(v) & used_sources)]
            if not fresh:
                warnings.append(f"{slot}: every variant reuses a source already in this video")
                fresh = pool
            prev = by_id.get(previous.get(slot, ""))
            if prev is not None and prev in fresh:
                choice = prev
            else:
                choice = min(
                    fresh,
                    key=lambda v: (usage.get((slot, v["id"]), 0), tiebreak(slug, slot, v["id"], seed)),
                )
        picks[slot] = choice
        used_sources |= sources_of(choice)

    return picks, seed, warnings


# ───────────────────────────── rendering ─────────────────────────────

def beats_for(variant: dict, part: str | None, default_vo: str | None):
    if "parts" in variant:
        if part not in variant["parts"]:
            raise BuildError(f"variant '{variant['id']}' has no part '{part}'")
        beats = [dict(b) for b in variant["parts"][part]]
    elif "beats" in variant:
        beats = [dict(b) for b in variant["beats"]]
    else:
        beats = [{k: variant.get(k) for k in ("vo", "clip", "search", "caption", "sfx")}]
    if default_vo and len(beats) == 1 and not beats[0].get("vo"):
        beats[0]["vo"] = default_vo
    return beats


def render_beats(beats, slot, variant, part, section, cues, note=None):
    out = []
    tag = f"{slot}.{part}" if part else slot
    for b in beats:
        if b.get("vo"):
            out.append(b["vo"].strip())
            out.append("")
        if b.get("clip"):
            cue_no = len(cues) + 1
            line = f"> **🎬 CUE {cue_no:02d}** · `{tag}` · {b['clip']}"
            if b.get("caption"):
                line += f"  \n> Caption: **{b['caption']}**"
            if b.get("sfx"):
                line += f" · 🔊 {b['sfx']}"
            if b.get("search"):
                line += f"  \n> 🔎 `{b['search']}`"
            slide = note
            note = None  # the slide note goes on the first clip cue only
            if slide:
                line += f"  \n> 🖼 Slide: {slide}"
            out.append(line)
            out.append("")
            cues.append({
                "cue": cue_no, "section": section, "slot": tag, "variant": variant["id"],
                "vo": (b.get("vo") or "").strip(), "clip": b["clip"], "caption": b.get("caption", ""),
                "sfx": b.get("sfx", ""), "search": b.get("search", ""), "slide_note": slide or "",
            })
    return "\n".join(out).rstrip()


def build(brand_path: Path, reroll=False, dry_run=False):
    brand = yaml.safe_load(brand_path.read_text())
    library = yaml.safe_load(LIBRARY.read_text())["slots"]
    template = re.sub(r"<!--.*?-->\n*", "", TEMPLATE.read_text(), flags=re.S)
    slug = brand.get("slug") or brand_path.stem
    explicit = bool(brand.get("explicit", True))
    missing: set = set()

    registry = json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {"brands": {}}

    lines = fill_vars(template, brand, missing).splitlines()
    slot_order = []
    for ln in lines:
        m = SLOT_LINE_RE.match(ln.strip())
        if m:
            if m.group(1) not in library:
                raise BuildError(f"template uses slot '{m.group(1)}', which isn't in clips.yaml")
            if m.group(1) not in slot_order:
                slot_order.append(m.group(1))

    picks, seed, warnings = pick_all(slot_order, library, brand, slug, registry, reroll)

    cues, out_lines, section = [], [], ""
    for ln in lines:
        if ln.startswith("## "):
            section = ln[3:].strip()
        m = SLOT_LINE_RE.match(ln.strip())
        if not m:
            out_lines.append(ln)
            continue
        slot, part, default_vo = m.group(1), m.group(2), m.group(3)
        variant = picks[slot]
        note = variant.get("slide_note") if part == "setup" else None
        beats = beats_for(variant, part, default_vo)
        out_lines.append(render_beats(beats, slot, variant, part, section, cues, note))

    script = "\n".join(out_lines)
    script = fill_profanity(fill_vars(script, brand, missing), explicit)
    for c in cues:
        for k in ("vo", "clip", "caption"):
            c[k] = strip_delivery(fill_profanity(fill_vars(c[k], brand, missing), explicit))

    if missing:
        raise BuildError("brand file is missing: " + ", ".join(sorted(missing)))

    sections = spoken_sections(script)
    tone_notes = tone_check(sections)
    vo_text = "\n\n".join(f"## {name}\n{text}" for name, text in sections) + "\n"
    script = show_delivery(script)

    summary = ["", "---", "", "## Clip picks for this brand", "", "| Slot | Pick |", "|---|---|"]
    for slot in slot_order:
        v = picks[slot]
        label = v.get("label") or v.get("clip") or v["id"]
        summary.append(f"| `{slot}` | {fill_profanity(label, explicit)} (`{v['id']}`) |")
    script = script.rstrip() + "\n" + "\n".join(summary) + "\n"

    out_dir = OUT / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "script.md").write_text(script)
    (out_dir / "vo.txt").write_text(vo_text)
    with open(out_dir / "cue_sheet.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cues[0].keys()))
        w.writeheader()
        w.writerows(cues)

    overlaps = {}
    for other_slug, other in registry["brands"].items():
        if other_slug != slug:
            same = [s for s in slot_order if other.get("picks", {}).get(s) == picks[s]["id"]]
            overlaps[other_slug] = same

    if not dry_run:
        registry["brands"][slug] = {
            "name": brand["brand"]["name"],
            "seed": seed,
            "picks": {s: picks[s]["id"] for s in slot_order},
        }
        REGISTRY.write_text(json.dumps(registry, indent=2) + "\n")

    warnings += [f"tone: {n}" for n in tone_notes]
    return out_dir, len(cues), picks, overlaps, warnings, slot_order


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brand", type=Path, help="brand file, e.g. brands/canyon-air.yaml")
    ap.add_argument("--reroll", action="store_true", help="ignore this brand's saved picks and pick again")
    ap.add_argument("--dry-run", action="store_true", help="don't record the picks in registry.json")
    args = ap.parse_args(argv)
    try:
        out_dir, n, picks, overlaps, warnings, order = build(args.brand, args.reroll, args.dry_run)
    except (BuildError, FileNotFoundError, yaml.YAMLError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"wrote {out_dir / 'script.md'}")
    print(f"wrote {out_dir / 'cue_sheet.csv'} ({n} clip cues)")
    print(f"wrote {out_dir / 'vo.txt'} (voiceover text with Fish delivery tags)")
    print(f"hero thread: {picks['thread'].get('label', picks['thread']['id'])}")
    for other, same in overlaps.items():
        print(f"shared with {other}: {len(same)}/{len(order)} slots" + (f" ({', '.join(same)})" if same else ""))
    for w in warnings:
        print(f"warning: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
