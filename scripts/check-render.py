#!/usr/bin/env python3
"""Render-equivalence harness for the portfolio rewrite (Phase 0 scaffold,
gate corrected in Phase 2).

Builds the Astro site, hashes all 11 built HTML pages, and compares them
against a pin file, then verifies the built CSS bundle against a CSS
baseline at used-rule level. This is the durable verification harness for
the whole rewrite: a reviewer reruns it after every unit.

Usage (from the repo root):
    python3 scripts/check-render.py [--no-build] [--pin PATH]
        [--snapshot DIR] [--css-baseline PATH]
    python3 scripts/check-render.py --rebaseline PIN_PATH [CSS_PATH]
        [--no-build]

Why the gate is written this way (Phase 2 correction): the HTML embeds the
CSS bundle under a content-hashed filename, so any change to the CSS bundle
changes all 11 HTML files although the render is unchanged. A byte-identical
HTML gate therefore fails on output-neutral deletions (e.g. removing unused
Tailwind @plugin lines, or deleting files that only contribute unused
utility rules). The gate below fixes the root cause instead of the symptom:
the HTML comparison masks the stylesheet href, and the CSS is verified
separately at used-rule level against a baseline bundle.

Per-file HTML verdicts, one line each:
    BYTE-IDENTICAL      raw bytes match the pin
    RENDER-EQUIVALENT   matches only after masking the stylesheet href
                        and/or sorting class tokens (identical class set)
    NOT EQUIVALENT      anything else

CSS verdict, one line plus detail:
    CSS EQUIVALENT      the :root/theme block and every @property block are
                        byte-identical to the baseline, and every differing
                        rule touches only classes unused across all 11 built
                        HTML files
    CSS NOT EQUIVALENT  a theme/@property block differs, a differing rule
                        touches a used class, or the bundle is missing /
                        ambiguous

Final verdict PASS only when every HTML file is BYTE-IDENTICAL or
RENDER-EQUIVALENT AND the CSS is EQUIVALENT. Exit 0 only on PASS.

Pin file format, one line per file:
    <byte-sha256>  <path>                                  (classic pin)
    <byte-sha256>  <normalized-sha256>  <path>             (extended pin)

The classic single-hash pin (the current ~/workspace/portfolio-jzitnik-pin.txt)
can only prove byte equality on its own: a hash is one-way, so no normalized
reference can be recovered from it. --snapshot DIR supplies the reference
text instead: a directory holding a snapshot of the pinned HTML files (same
relative paths as the pin, minus the leading dist/). On a byte mismatch, the
script compares the normalized forms of the current file and the snapshot
file, so a href-only or class-order-only difference is reported
RENDER-EQUIVALENT. --rebaseline writes the extended format, which records
the normalized hash alongside the byte hash, and only then can a
href-only/class-order-only difference be reported RENDER-EQUIVALENT from the
pin alone. --rebaseline also copies the built CSS bundle to CSS_PATH
(default: css-baseline.css alongside the pin).

Sitemap check: the script builds twice in a row and compares the hashes of
dist/sitemap-0.xml and dist/sitemap-index.xml across the two builds. It prints
SITEMAP DETERMINISTIC or SITEMAP NON-DETERMINISTIC. A non-deterministic
sitemap is a finding to report, not a failure of the HTML verdict.

Deterministic, stdlib only, no network. Build output goes to a log file under
/tmp; stdout carries only the per-file lines, the CSS lines, the sitemap
line, and the verdict.
"""

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PIN = Path.home() / "workspace" / "portfolio-jzitnik-pin.txt"
DEFAULT_SNAPSHOT = Path.home() / "workspace" / "portfolio-jzitnik-pin-html"
DEFAULT_CSS_BASELINE = (
    Path.home() / "workspace" / "portfolio-jzitnik-pin-css" / "with-plugins.css"
)
BUILD_LOG = Path("/tmp/check-render-build.log")
SITEMAP_FILES = ("dist/sitemap-0.xml", "dist/sitemap-index.xml")

# Matches a class attribute with either quote style; group 1 is the quote,
# group 2 is the attribute value.
CLASS_ATTR_RE = re.compile(r'class=(["\'])(.*?)\1', re.DOTALL)

# The stylesheet href carries the CSS content hash, so it changes whenever
# the CSS bundle changes even when the render does not. Mask it before
# comparing HTML. Matches /_astro/<name>.css up to a quote, whitespace,
# or closing paren.
CSS_HREF_RE = re.compile(r'/_astro/[^"\'\s)]*\.css')
CSS_HREF_PLACEHOLDER = "/_astro/MASKED.css"

# Matches a class selector (with CSS escapes) in a selector prelude, e.g.
# a color utility carrying an opacity modifier, a hover variant, or a
# numeric breakpoint variant. Group 1 is the raw (escaped) class name.
CLASS_SELECTOR_RE = re.compile(r'\.((?:\\.|[A-Za-z0-9_-])+)')


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def mask_css_href(text: str) -> str:
    """Replace the content-hashed stylesheet href with a fixed placeholder,
    so a CSS-bundle change alone does not fail the HTML comparison."""
    return CSS_HREF_RE.sub(CSS_HREF_PLACEHOLDER, text)


def normalize_html(data: bytes) -> bytes:
    """Mask the stylesheet href, then sort (and dedupe) the
    whitespace-separated tokens inside every class="..." attribute.
    Everything else is left byte-identical, so a normalized match proves
    the only differences are the CSS href and/or class-token order."""

    def sort_tokens(match: re.Match) -> str:
        quote, value = match.group(1), match.group(2)
        tokens = sorted(set(value.split()))
        return "class=" + quote + " ".join(tokens) + quote

    text = mask_css_href(data.decode("utf-8"))
    return CLASS_ATTR_RE.sub(sort_tokens, text).encode("utf-8")


def read_pin(pin_path: Path):
    """Return a list of (rel_path, byte_hash, normalized_hash_or_None),
    preserving the pin file's order."""
    entries = []
    for line in pin_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        fields = line.split()
        if len(fields) == 2:
            byte_hash, rel = fields
            norm_hash = None
        elif len(fields) == 3:
            byte_hash, norm_hash, rel = fields
        else:
            raise ValueError(f"malformed pin line in {pin_path}: {line!r}")
        entries.append((rel, byte_hash, norm_hash))
    return entries


def run_build() -> bool:
    """Run `npm run build` in the repo root, capturing output to BUILD_LOG.
    Return True on exit 0."""
    with open(BUILD_LOG, "w", encoding="utf-8") as log:
        result = subprocess.run(
            ["npm", "run", "build"],
            cwd=REPO_ROOT,
            stdout=log,
            stderr=subprocess.STDOUT,
            text=True,
        )
    return result.returncode == 0


def sitemap_hashes() -> dict:
    """Hash each sitemap file if present, else None. Presence is part of
    the comparison, so a file that appears in only one build is a change."""
    hashes = {}
    for rel in SITEMAP_FILES:
        path = REPO_ROOT / rel
        hashes[rel] = sha256_file(path) if path.is_file() else None
    return hashes


def snapshot_path(snapshot_dir: Path, rel: str) -> Path:
    """Map a pinned path (e.g. dist/index.html) to its file in the snapshot
    directory, where the snapshot is stored without the leading dist/."""
    return snapshot_dir / (rel[5:] if rel.startswith("dist/") else rel)


def check_files(entries, snapshot_dir: Path) -> tuple[list[str], int, int]:
    """Compare each pinned file against dist. Return (lines, n_byte,
    n_render). Lines are the per-file verdict lines; NOT EQUIVALENT lines
    are followed by an inspectable excerpt of the actual file."""
    lines: list[str] = []
    n_byte = 0
    n_render = 0
    for rel, byte_hash, norm_hash in entries:
        path = REPO_ROOT / rel
        if not path.is_file():
            lines.append(f"NOT EQUIVALENT  {rel} (missing from dist)")
            continue
        data = path.read_bytes()
        actual_byte = sha256_bytes(data)
        if actual_byte == byte_hash:
            lines.append(f"BYTE-IDENTICAL  {rel}")
            n_byte += 1
            continue
        actual_norm = sha256_bytes(normalize_html(data))
        if norm_hash is not None and actual_norm == norm_hash:
            lines.append(f"RENDER-EQUIVALENT  {rel}")
            n_render += 1
            continue
        snap = snapshot_path(snapshot_dir, rel)
        if snap.is_file():
            snap_data = snap.read_bytes()
            if normalize_html(snap_data) == normalize_html(data):
                lines.append(f"RENDER-EQUIVALENT  {rel}")
                n_render += 1
                continue
            lines.append(f"NOT EQUIVALENT  {rel}")
            lines.append(f"  expected sha256: {byte_hash}")
            lines.append(f"  actual   sha256: {actual_byte}")
            lines.append(f"  actual normalized sha256: {actual_norm}")
            lines.append(
                f"  snapshot normalized sha256: "
                f"{sha256_bytes(normalize_html(snap_data))}"
            )
        else:
            lines.append(f"NOT EQUIVALENT  {rel}")
            lines.append(f"  expected sha256: {byte_hash}")
            lines.append(f"  actual   sha256: {actual_byte}")
            if norm_hash is None:
                lines.append(
                    "  (pin carries no normalized hash, so a href-only or")
                lines.append(
                    "   class-order-only difference cannot be distinguished")
                lines.append("   from a real change without a snapshot)")
            else:
                lines.append(f"  actual normalized sha256: {actual_norm}")
            lines.append(f"  (no snapshot file at {snap})")
        # The pin holds hashes only, so there is no reference text to diff
        # against. Print the head of the actual file so the failure is
        # inspectable instead of just a hash.
        text = data.decode("utf-8", errors="replace").splitlines()
        for line in text[:4]:
            lines.append(f"  | {line[:220]}")
    return lines, n_byte, n_render


# ---------------------------------------------------------------------------
# CSS verification
# ---------------------------------------------------------------------------

def _scan_top_level(text: str):
    """Yield top-level items of a CSS bundle: ("stmt", text, None) for a
    statement ending in ';', or ("block", prelude, body) for a {...} block.
    Strings, comments, and escapes are skipped so braces inside them do
    not confuse the brace matching."""
    items = []
    depth = 0
    start = 0
    i = 0
    n = len(text)
    in_str = None
    in_comment = False
    prelude = None
    body_start = None
    while i < n:
        c = text[i]
        if in_comment:
            if text[i:i + 2] == "*/":
                in_comment = False
                i += 2
            else:
                i += 1
            continue
        if in_str is not None:
            if c == "\\":
                i += 2
                continue
            if c == in_str:
                in_str = None
            i += 1
            continue
        if text[i:i + 2] == "/*":
            in_comment = True
            i += 2
            continue
        if c in "\"'":
            in_str = c
            i += 1
            continue
        if c == "{":
            if depth == 0:
                prelude = text[start:i]
                body_start = i + 1
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                items.append(("block", prelude, text[body_start:i]))
                start = i + 1
        elif c == ";" and depth == 0:
            items.append(("stmt", text[start:i + 1], None))
            start = i + 1
        i += 1
    return items


def _body_has_nested_block(body: str) -> bool:
    """True when the body contains a '{' outside strings/comments, i.e.
    the block wraps nested rules (an at-rule) rather than declarations."""
    in_str = None
    in_comment = False
    i = 0
    n = len(body)
    while i < n:
        c = body[i]
        if in_comment:
            if body[i:i + 2] == "*/":
                in_comment = False
                i += 2
            else:
                i += 1
            continue
        if in_str is not None:
            if c == "\\":
                i += 2
                continue
            if c == in_str:
                in_str = None
            i += 1
            continue
        if body[i:i + 2] == "/*":
            in_comment = True
            i += 2
            continue
        if c in "\"'":
            in_str = c
            i += 1
            continue
        if c == "{":
            return True
        i += 1
    return False


def _walk_css(text: str, context: tuple, leaves: list, specials: list,
              statements: list):
    """Recursively flatten a CSS bundle.

    leaves: (context, prelude, body) for declaration rules, where context
        is the tuple of enclosing at-rule preludes.
    specials: raw text of the :root/theme block and every @property block,
        which must be byte-identical to the baseline.
    statements: top-level ';' statements (e.g. @layer components;).
    """
    for kind, prelude, body in _scan_top_level(text):
        if kind == "stmt":
            statements.append(prelude.strip())
            continue
        p = prelude.strip()
        if p.startswith("@property") or p.startswith(":root"):
            specials.append(p + "{" + body + "}")
            continue
        if _body_has_nested_block(body):
            _walk_css(body, context + (p,), leaves, specials, statements)
        else:
            leaves.append((context, p, body))


def parse_css(text: str):
    """Return (leaves, specials, statements) for a CSS bundle."""
    leaves: list = []
    specials: list = []
    statements: list = []
    _walk_css(text, (), leaves, specials, statements)
    return leaves, specials, statements


def css_unescape(name: str) -> str:
    """Decode CSS escapes in a class name: \\<1-6 hex digits>[space] is
    the code point (e.g. \\32xl -> 2xl), \\<any other char> is that char."""
    out = []
    i = 0
    while i < len(name):
        c = name[i]
        if c == "\\" and i + 1 < len(name):
            m = re.match(r"([0-9a-fA-F]{1,6})\s?", name[i + 1:])
            if m:
                out.append(chr(int(m.group(1), 16)))
                i += 1 + len(m.group(0))
                continue
            out.append(name[i + 1])
            i += 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def selector_classes(prelude: str) -> set:
    """Class names referenced by a selector prelude, CSS-unescaped.
    Attribute selectors such as [class~=...] are not class
    selectors and are correctly ignored: only .name matches count."""
    return {
        css_unescape(m.group(1))
        for m in CLASS_SELECTOR_RE.finditer(prelude)
    }


def used_class_tokens(entries) -> set:
    """Every whitespace-separated token inside a class="..." attribute
    across all built HTML files listed in the pin."""
    used = set()
    for rel, _, _ in entries:
        path = REPO_ROOT / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for m in CLASS_ATTR_RE.finditer(text):
            used.update(m.group(2).split())
    return used


def find_css_bundle() -> tuple[Path | None, list[Path]]:
    """The dist bundle is the single dist/_astro/*.css file. Return
    (path, all_matches); path is None unless there is exactly one."""
    matches = sorted((REPO_ROOT / "dist" / "_astro").glob("*.css"))
    if len(matches) == 1:
        return matches[0], matches
    return None, matches


def check_css(baseline_path: Path, entries) -> tuple[bool, list[str]]:
    """Compare the built CSS bundle against the baseline. Return
    (is_equivalent, report_lines)."""
    lines: list[str] = []
    if not baseline_path.is_file():
        lines.append(f"CSS NOT EQUIVALENT  baseline missing: {baseline_path}")
        return False, lines
    bundle, matches = find_css_bundle()
    if bundle is None:
        lines.append(
            f"CSS NOT EQUIVALENT  expected exactly 1 dist/_astro/*.css "
            f"file, found {len(matches)}: "
            + ", ".join(str(m.name) for m in matches)
        )
        return False, lines

    base_leaves, base_specials, base_stmts = parse_css(
        baseline_path.read_text(encoding="utf-8"))
    new_leaves, new_specials, new_stmts = parse_css(
        bundle.read_text(encoding="utf-8"))
    ok = True

    if sorted(base_specials) != sorted(new_specials):
        ok = False
        base_set = Counter(base_specials)
        new_set = Counter(new_specials)
        for block in sorted(set(base_specials) | set(new_specials)):
            if base_set[block] != new_set[block]:
                prelude = block.split("{", 1)[0][:100]
                lines.append(f"  theme/@property block differs: {prelude}")
    if sorted(base_stmts) != sorted(new_stmts):
        ok = False
        lines.append(f"  top-level statements differ: "
                     f"baseline {sorted(base_stmts)} vs "
                     f"built {sorted(new_stmts)}")

    def group(leaves):
        grouped = {}
        for ctx, prelude, body in leaves:
            grouped.setdefault((ctx, prelude), Counter())[body] += 1
        return grouped

    base_grouped = group(base_leaves)
    new_grouped = group(new_leaves)
    diff_keys = sorted(
        k for k in set(base_grouped) | set(new_grouped)
        if base_grouped.get(k) != new_grouped.get(k)
    )
    used = used_class_tokens(entries)
    bad_selectors = []
    for ctx, prelude in diff_keys:
        touched = selector_classes(prelude) & used
        if touched:
            bad_selectors.append((prelude, sorted(touched)))
    if bad_selectors:
        ok = False
        for prelude, touched in bad_selectors[:10]:
            lines.append(f"  differing rule touches used class(es) "
                         f"{touched}: {prelude[:160]}")
        if len(bad_selectors) > 10:
            lines.append(f"  ... and {len(bad_selectors) - 10} more")
    if diff_keys:
        shown = [prelude for _, prelude in diff_keys[:10]]
        lines.append(f"  differing selectors ({len(diff_keys)}):")
        for prelude in shown:
            lines.append(f"    {prelude[:160]}")
        if len(diff_keys) > 10:
            lines.append(f"    ... and {len(diff_keys) - 10} more")
        if not bad_selectors:
            lines.append("  none of the differing selectors is in the "
                         "used-class set")
    if ok:
        lines.append("CSS EQUIVALENT")
    else:
        lines.insert(0, "CSS NOT EQUIVALENT")
    return ok, lines


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-build", action="store_true",
                        help="compare the existing dist without rebuilding")
    parser.add_argument("--pin", type=Path, default=DEFAULT_PIN,
                        help="pin file to compare against "
                             f"(default: {DEFAULT_PIN})")
    parser.add_argument("--snapshot", type=Path, default=DEFAULT_SNAPSHOT,
                        help="directory holding a snapshot of the pinned "
                             "HTML files, used for the normalized comparison "
                             f"(default: {DEFAULT_SNAPSHOT})")
    parser.add_argument("--css-baseline", type=Path,
                        default=DEFAULT_CSS_BASELINE,
                        help="baseline CSS bundle to compare the built "
                             "bundle against "
                             f"(default: {DEFAULT_CSS_BASELINE})")
    parser.add_argument("--rebaseline", type=Path, default=None, nargs="+",
                        metavar="PATH",
                        help="write a new pin file from the current build "
                             "and copy the built CSS bundle to CSS_PATH "
                             "(default: css-baseline.css alongside the pin); "
                             "usage: --rebaseline PIN_PATH [CSS_PATH]")
    args = parser.parse_args(argv)

    if args.rebaseline is not None:
        pin_out = args.rebaseline[0]
        css_out = (
            args.rebaseline[1] if len(args.rebaseline) > 1
            else pin_out.parent / "css-baseline.css"
        )
        if not args.no_build and not run_build():
            print("BUILD FAILED")
            print(f"(build output in {BUILD_LOG})")
            return 1
        bundle, matches = find_css_bundle()
        if bundle is None:
            print(f"CSS BUNDLE ERROR: expected exactly 1 dist/_astro/*.css "
                  f"file, found {len(matches)}")
            return 1
        if args.pin.is_file():
            rels = [rel for rel, _, _ in read_pin(args.pin)]
        else:
            rels = sorted(
                str(p.relative_to(REPO_ROOT))
                for p in (REPO_ROOT / "dist").rglob("*.html")
            )
        out_lines = []
        for rel in rels:
            path = REPO_ROOT / rel
            data = path.read_bytes()
            out_lines.append(
                f"{sha256_bytes(data)}  {sha256_bytes(normalize_html(data))}  {rel}"
            )
        pin_out.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
        shutil.copyfile(bundle, css_out)
        print(f"REBASELINED  {pin_out} ({len(out_lines)} files)")
        print(f"CSS BASELINE  {css_out}")
        return 0

    if not args.pin.is_file():
        print(f"PIN FILE MISSING: {args.pin}")
        return 1
    try:
        entries = read_pin(args.pin)
    except ValueError as exc:
        print(str(exc))
        return 1

    sitemap_verdict = None
    if args.no_build:
        sitemap_verdict = "SITEMAP NOT CHECKED (--no-build)"
    else:
        if not run_build():
            print("BUILD FAILED")
            print(f"(build output in {BUILD_LOG})")
            return 1
        first = sitemap_hashes()
        if not run_build():
            print("BUILD FAILED")
            print(f"(build output in {BUILD_LOG})")
            return 1
        second = sitemap_hashes()
        sitemap_verdict = (
            "SITEMAP DETERMINISTIC" if first == second
            else "SITEMAP NON-DETERMINISTIC"
        )

    lines, n_byte, n_render = check_files(entries, args.snapshot)
    total = len(entries)
    n_bad = total - n_byte - n_render
    for line in lines:
        print(line)
    css_ok, css_lines = check_css(args.css_baseline, entries)
    for line in css_lines:
        print(line)
    print(sitemap_verdict)
    if n_bad == 0 and css_ok:
        print(f"VERDICT: PASS - {total}/{total} files equivalent "
              f"({n_byte} byte-identical, {n_render} render-equivalent), "
              f"CSS EQUIVALENT")
        return 0
    reasons = []
    if n_bad:
        reasons.append(f"{n_bad} of {total} HTML file(s) NOT EQUIVALENT")
    if not css_ok:
        reasons.append("CSS NOT EQUIVALENT")
    print("VERDICT: FAIL - " + "; ".join(reasons))
    return 1


if __name__ == "__main__":
    sys.exit(main())
