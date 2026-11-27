"""Validate the written collection without executing notebooks or training models."""
import ast
import collections
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import textwrap

import pymupdf as fitz
import numpy as np
from PIL import Image
import yaml

ROOT = Path.cwd()
COURSE = ROOT / "University/Artificial Neural Networks & Deep Learning"
RUN = ROOT / "outputs/an2dl-practical-notes-2026-11-26"
notes = sorted((COURSE / "Practical lessons").rglob("*.md"))
notes += [COURSE / "Study Configuration.md", COURSE / "Course Workflow.md", COURSE / "Index.md"]
errors = []
checks = collections.Counter()

def record(condition, description):
    checks["assertions"] += 1
    if not condition:
        errors.append(description)

manifest = json.loads((RUN / "source-manifest.json").read_text())
for item in manifest:
    path = ROOT / item["path"]
    record(path.is_file(), "Missing original: " + item["path"])
    if path.is_file():
        record(hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"], "Changed original: " + item["path"])
checks["original_sources"] = len(manifest)

theory = COURSE / "Perceptron to Neural Networks.md"
previous = subprocess.check_output(["git", "show", "HEAD:" + str(theory.relative_to(ROOT))])
record(previous == theory.read_bytes(), "Pre-existing theory note changed")

paths = [ROOT / p for p in subprocess.check_output(["rg", "--files", "--hidden", "-g", "!.git/**", "-g", "!.obsidian/**", "-g", "!outputs/**"]).decode().splitlines()]
by_name, by_stem = collections.defaultdict(list), collections.defaultdict(list)
for path in paths:
    by_name[path.name].append(path)
    by_stem[path.stem].append(path)

def without_fences(text):
    return re.sub(r"(?ms)^```[^\n]*\n.*?^```[ \t]*$", "", text)

def headings(path):
    return set(re.findall(r"(?m)^#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$", without_fences(path.read_text())))

def resolve(target, origin):
    options = [origin.parent / target, ROOT / target]
    if not Path(target).suffix:
        options += [Path(str(p) + ".md") for p in options]
    for path in options:
        if path.is_file():
            return path
    matches = by_name.get(target, []) if Path(target).suffix else by_stem.get(target, [])
    return matches[0] if len(matches) == 1 else None

external = set()
for path in notes:
    text = path.read_text()
    relative = str(path.relative_to(ROOT))
    checks["markdown_files"] += 1
    if path.name != "Index.md":
        record(len(re.findall(r"(?m)^# ", without_fences(text))) == 1, "H1 count: " + relative)
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        record(end != -1, "Unclosed frontmatter: " + relative)
        if end != -1:
            try:
                props = yaml.safe_load(text[4:end])
                record(isinstance(props, dict), "Frontmatter mapping: " + relative)
            except yaml.YAMLError as exc:
                errors.append("YAML " + relative + ": " + str(exc))
    record(len(re.findall(r"(?m)^```", text)) % 2 == 0, "Unbalanced fences: " + relative)
    for i, block in enumerate(re.finditer(r"(?ms)^```python\n(.*?)^```[ \t]*$", text)):
        snippet = block.group(1)
        try:
            compile(snippet, relative, "exec")
        except SyntaxError as exc:
            if "outside function" in str(exc):
                try:
                    compile("def excerpt_context():\n" + textwrap.indent(snippet, "    "), relative, "exec")
                    checks["function_body_excerpts"] += 1
                except SyntaxError as nested:
                    errors.append("Python excerpt " + relative + ": " + str(nested))
            else:
                errors.append("Python excerpt " + relative + ": " + str(exc))
        checks["python_excerpts"] += 1
    plain = without_fences(text)
    for match in re.finditer(r"(!?)\[\[([^\]]+)\]\]", plain):
        spec = match.group(2).replace("\\|", "|").split("|", 1)[0]
        file_part, separator, subpath = spec.partition("#")
        target = resolve(file_part, path) if file_part else path
        checks["internal_references"] += 1
        record(target is not None, "Unresolved link in " + relative + ": " + spec)
        if target and separator and target.suffix == ".md":
            checks["heading_references"] += 1
            record(subpath in headings(target), "Missing heading in " + relative + ": " + spec)
        if target and match.group(1) and target.suffix == ".png":
            checks["image_embeds"] += 1
    display_count = len(re.findall(r"(?<!\\)\$\$", plain))
    record(display_count % 2 == 0, "Unbalanced display math: " + relative)
    inline = re.sub(r"\$\$.*?\$\$", "", plain, flags=re.S)
    record(len(re.findall(r"(?<!\\)\$", inline)) % 2 == 0, "Unbalanced inline math: " + relative)
    widths = []
    for line in plain.splitlines() + [""]:
        if line.startswith("|"):
            widths.append(len(re.split(r"(?<!\\)\|", line)) - 2)
        elif widths:
            record(len(set(widths)) == 1, "Table columns: " + relative + " " + str(widths))
            checks["tables"] += 1
            widths = []
    external.update(re.findall(r"\]\((https?://[^)\s]+)\)", text))

for session in range(1, 8):
    note = next((COURSE / "Practical lessons/Notes").glob(f"AN2DL Practical {session:02d} - *.md"))
    for title in ["1. Overview and objectives", "2. General implementation workflow", "3. Detailed explanation", "4. Design decisions and practical considerations", "5. Reusable implementation patterns", "6. Key takeaways"]:
        record(title in headings(note), f"Required section missing: {note.name}: {title}")

asset_dir = COURSE / "Practical lessons/Attachments/AN2DL Practical 03"
assets = json.loads((asset_dir / "an2dl-practical03-assets.json").read_text())
pdf = fitz.open(assets["source"])
for asset in assets["assets"]:
    path = asset_dir / asset["file"]
    record(1 <= asset["physical_page"] <= len(pdf), "Invalid PDF page: " + str(asset))
    record(hashlib.sha256(path.read_bytes()).hexdigest() == asset["sha256"], "Image hash mismatch: " + str(path))
    with Image.open(path) as image:
        image.verify()
    checks["verified_source_figures"] += 1
pdf.close()

arithmetic = {}
def arithmetic_check(name, condition):
    arithmetic[name] = bool(condition)
    record(bool(condition), "Arithmetic: " + name)

arithmetic_check("Iris parameter count", 4*32+32+32*3+3 == 259)
arithmetic_check("Iris batches", math.ceil(110/16) == 7 and 110 % 16 == 14)
test_n = math.ceil(1484*0.2)
val_n = math.ceil((1484-test_n)*0.2)
arithmetic_check("Yeast split", (1484-test_n-val_n, val_n, test_n) == (949,238,297))
arithmetic_check("Window overlap count", (1000-200)//50+1 == 17)
arithmetic_check("Forecast train windows", (43800-5700-800-50)//5+1 == 7451)
arithmetic_check("Forecast validation windows", 2850-800-50+1 == 2001)
arithmetic_check("Grid budget", (5+5+9+9+12)*3 == 120)
arithmetic_check("AdamW direct decay factor", math.isclose(1-1e-3*1e-1,0.9999))

def cnn_parameters(blocks, per_block):
    count, channels = 0, 3
    for i in range(blocks):
        out = 32*2**i
        for _ in range(per_block):
            count += out*(channels*3*3+1)
            channels = out
    side = 32//2**blocks
    return count+(channels*side*side+1)*10

arithmetic_check("CNN parameter totals", [cnn_parameters(2,1),cnn_parameters(3,2),cnn_parameters(4,2)] == [60362,307498,1182506])
arithmetic_check("MLP comparison count", (3072+1)*100+(100+1)*10 == 308310)
arithmetic_check("Template parameter counts", [(28*28+1)*10,(3*32*32+1)*10] == [7850,30730])
arr = np.arange(1,10).reshape(3,3)
arithmetic_check("Fancy row indexing shape", arr[np.array([[0,2],[1,1]])].shape == (2,2,3))
arithmetic_check("Wrong metric broadcasting is pairwise", (np.arange(4)-np.arange(4)[:,None]).shape == (4,4))
toy = np.arange(9).reshape(3,3)
views = [toy,toy[:,::-1],toy[::-1,:],toy[::-1,::-1],np.rot90(toy,1),np.rot90(toy,2),np.rot90(toy,3)]
arithmetic_check("TTA duplicate orientation", len(views)==7 and len({x.tobytes() for x in views})==6)
arithmetic_check("Attention context shape", (np.ones((2,800,1))*np.ones((2,800,256))).sum(axis=1,keepdims=True).shape==(2,1,256))

report = {
    "status": "passed" if not errors else "needs-corrections",
    "checks": dict(checks),
    "arithmetic": arithmetic,
    "errors": errors,
    "external_reference_urls": sorted(external),
    "scope": "Source hashes, note structure, internal links/headings, Python excerpt syntax, math delimiters, table columns, image hashes/decoding/page bounds and stated arithmetic. Notebooks and training were not executed; no framework runtime parity or benchmark claim. Mermaid source inspected separately, not rendered by this script."
}
(RUN / "verification.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({"status":report["status"],"checks":report["checks"],"errors":errors},indent=2))
