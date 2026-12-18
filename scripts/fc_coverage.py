"""Full FormalConjectures coverage, before the sorry / formal_proof filter.

scripts/ingest.py writes data/fc_coverage.json from every parsed declaration.
scripts/ingest_extra.py and scripts/ingest_more.py also read data/fc_files.json.gz,
the pinned snapshot, so a problem already stated upstream is not imported again as
"not formalized" when the coverage file has not been regenerated yet.
"""
import gzip
import json
import os
import re
from urllib.parse import unquote

MO_RE = re.compile(r"mathoverflow\.net/(?:questions|q)/(\d+)", re.I)
OPG_RE = re.compile(r"openproblemgarden\.org/op/([A-Za-z0-9_-]+)", re.I)
WIKI_RE = re.compile(r"wikipedia\.org/wiki/([^#\s)\]>\"']+)", re.I)
ERDOS_FILE_RE = re.compile(r"(?:^|/)ErdosProblems/(\d+)\.lean$")
BOLD_RE = re.compile(r"^\*\*([^*\n]{3,80})\*\*")
HEADING_RE = re.compile(r"/-!\s*\n\s*#\s+(.+)")


def empty():
    return {"erdos": set(), "titles": set(), "wiki": set(), "names": set(), "mathoverflow": set(), "opg": set()}


def observe_text(cov, rel, text):
    """One Lean file: its Erdős number, module title, and cited question URLs."""
    rel = (rel or "").replace("\\", "/")
    m = ERDOS_FILE_RE.search(rel)
    if m:
        cov["erdos"].add(int(m.group(1)))
    base = os.path.basename(rel)
    if base.endswith(".lean"):
        cov["names"].add(base[:-5])
    if not isinstance(text, str) or not text:
        return
    for n in MO_RE.findall(text):
        cov["mathoverflow"].add(int(n))
    for slug in OPG_RE.findall(text):
        cov["opg"].add(slug)
    for page in WIKI_RE.findall(text):
        cov["wiki"].add(unquote(page))
    heading = HEADING_RE.search(text)
    if heading:
        title = heading.group(1).strip()
        if title:
            cov["titles"].add(title)


def observe_decl(cov, entry):
    """One declaration, including those the proof catalogue drops (no sorry, or a linked proof)."""
    title = entry.get("title") or ""
    bold = BOLD_RE.match(entry.get("doc") or "")
    if bold:
        title = bold.group(1).strip().rstrip(":")
    if title:
        cov["titles"].add(title)
    file = (entry.get("file") or "").replace("\\", "/")
    if file.endswith(".lean"):
        cov["names"].add(os.path.basename(file)[:-5])
        m = ERDOS_FILE_RE.search(file)
        if m:
            cov["erdos"].add(int(m.group(1)))
    decl = entry.get("decl") or ""
    if decl:
        cov["names"].update(part for part in decl.split(".") if part)
    erdos = entry.get("erdos")
    if isinstance(erdos, int):
        cov["erdos"].add(erdos)


def absorb(cov, saved):
    if not isinstance(saved, dict):
        return
    cov["erdos"].update(int(n) for n in saved.get("erdos") or [])
    cov["titles"].update(t for t in saved.get("titles") or [] if t)
    cov["wiki"].update(saved.get("wiki") or [])
    cov["names"].update(saved.get("names") or [])
    cov["mathoverflow"].update(int(n) for n in saved.get("mathoverflow") or [])
    cov["opg"].update(saved.get("opg") or [])


def dump(cov):
    return {
        "erdos": sorted(cov["erdos"]),
        "titles": sorted(cov["titles"]),
        "wiki": sorted(cov["wiki"]),
        "names": sorted(cov["names"]),
        "mathoverflow": sorted(cov["mathoverflow"]),
        "opg": sorted(cov["opg"]),
    }


def load(data_dir):
    """Union of the ingest export and the pinned fc_files snapshot."""
    cov = empty()
    saved = os.path.join(data_dir, "fc_coverage.json")
    if os.path.isfile(saved):
        with open(saved, encoding="utf-8") as handle:
            absorb(cov, json.load(handle))
    snapshot = os.path.join(data_dir, "fc_files.json.gz")
    if os.path.isfile(snapshot):
        with gzip.open(snapshot, "rt", encoding="utf-8") as handle:
            files = json.load(handle)
        for rel, text in files.items():
            observe_text(cov, rel, text)
    return cov
