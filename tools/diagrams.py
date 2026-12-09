"""PlantUML diagrams for the Word copies of documents (used by `ba export --doc`).

A ```plantuml (or ```puml) block in a markdown document is drawn with PlantUML when it is installed, and the Word copy
gets the picture as SVG with a PNG fallback: Word 365 can turn the SVG into shapes (right-click > Convert to Shape) for
small edits, older Word shows the PNG. The block's source is kept next to the Word file (exports/diagrams/) so a
diagram can be changed at its source and exported again. Without PlantUML the Word copy shows the source, as before.

Where PlantUML is looked for, first match wins:
  1. the environment variable BA_PLANTUML: a plantuml.jar, or a plantuml command
  2. .ba/local/tools/plantuml.jar in the project
  3. a `plantuml` command on the PATH (Homebrew, Chocolatey, Linux packages)
A .jar needs Java (`java` on the PATH, or JAVA_HOME). Graphviz is optional: without it (`dot` on the PATH, or
GRAPHVIZ_DOT) PlantUML's own layout engine, Smetana, draws the diagrams; Graphviz lays out large diagrams better.
"""

import os
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

LANGS = ("plantuml", "puml")
FENCE = re.compile(r"^\s*(```+|~~~+)\s*([\w-]*)")
LARGE = 40  # lines: past this, a diagram drawn without Graphviz may look cramped
INSTALL_HINT = ("PlantUML: download plantuml.jar from https://plantuml.com/download and put it in "
                ".ba/local/tools/plantuml.jar (or set BA_PLANTUML to its path); it needs Java "
                "(https://adoptium.net)")
GRAPHVIZ_HINT = ("large diagrams lay out better with Graphviz (https://graphviz.org/download/) - optional, "
                 "PlantUML's built-in Smetana layout was used")


def blocks(markdown):
    """The sources of the ```plantuml blocks, in order (the same fences mddocx.body_xml reads)."""
    lines = markdown.replace("\r\n", "\n").split("\n")
    out, i = [], 0
    while i < len(lines):
        fence = FENCE.match(lines[i])
        if not fence:
            i += 1
            continue
        mark, lang, code = fence.group(1), fence.group(2).lower(), []
        i += 1
        while i < len(lines) and not lines[i].strip().startswith(mark):
            code.append(lines[i])
            i += 1
        i += 1
        if lang in LANGS:
            out.append("\n".join(code))
    return out


def find_java():
    home = os.environ.get("JAVA_HOME")
    if home:
        for name in ("java", "java.exe"):
            if (Path(home) / "bin" / name).is_file():
                return str(Path(home) / "bin" / name)
    return shutil.which("java")


def find_plantuml(root):
    """(command prefix, None) or (None, why not)."""
    def from_path(path, origin):
        path = Path(path)
        if path.suffix.lower() == ".jar":
            if not path.is_file():
                return None, f"{origin}: no file {path}"
            java = find_java()
            if not java:
                return None, f"{origin}: {path.name} needs Java, and no java was found (https://adoptium.net)"
            return [java, "-Djava.awt.headless=true", "-jar", str(path)], None
        exe = shutil.which(str(path))
        return ([exe], None) if exe else (None, f"{origin}: no command {path}")

    env = os.environ.get("BA_PLANTUML")
    if env:
        return from_path(env, "BA_PLANTUML")
    local = Path(root) / ".ba" / "local" / "tools" / "plantuml.jar"
    if local.is_file():
        return from_path(local, ".ba/local/tools")
    exe = shutil.which("plantuml")
    if exe:
        return [exe], None
    return None, "PlantUML is not installed - " + INSTALL_HINT


def has_graphviz():
    return bool(os.environ.get("GRAPHVIZ_DOT") or shutil.which("dot"))


def complete(source):
    """The block as a full PlantUML source: @startuml … @enduml added when the block leaves them out."""
    text = source.strip("\n")
    if not re.search(r"(?m)^\s*@start\w+", text):
        text = "@startuml\n" + text + "\n@enduml"
    return text + "\n"


def for_rendering(source, graphviz):
    """Without Graphviz, PlantUML's Smetana layout draws what would need dot (use case, class, component, state…)."""
    if graphviz or "!pragma layout" in source:
        return source
    return re.sub(r"(?m)^(\s*@startuml\b.*)$", r"\1\n!pragma layout smetana", source, count=1)


def png_size(data):
    """(width, height) in pixels of a PNG, or None."""
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def render(root, sources, outdir, stem, timeout=300):
    """Draw each source. Returns (pictures, notes): pictures[k] is {"png", "svg", "size", "source"} or None (not drawn:
    the Word copy shows the source), notes are lines for the BA. The sources are always kept in outdir."""
    pictures, notes = [None] * len(sources), []
    if not sources:
        return pictures, notes
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    names = [f"{stem}-diagram-{k + 1:02d}" for k in range(len(sources))]
    for name, source in zip(names, sources):
        (outdir / f"{name}.puml").write_text(complete(source), encoding="utf-8")
    command, why = find_plantuml(root)
    if not command:
        notes.append(f"{len(sources)} diagram(s) shown as PlantUML source: {why}")
        return pictures, notes
    graphviz = has_graphviz()
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for name, source in zip(names, sources):
            path = Path(tmp) / f"{name}.puml"
            path.write_text(for_rendering(complete(source), graphviz), encoding="utf-8")
            files.append(str(path))
        errors = ""
        for kind in ("svg", "png"):
            try:
                done = subprocess.run(command + ["-charset", "UTF-8", f"-t{kind}"] + files, capture_output=True,
                                      text=True, encoding="utf-8", errors="replace", timeout=timeout, cwd=tmp)
            except (OSError, subprocess.SubprocessError) as error:
                notes.append(f"PlantUML failed ({error}) - diagrams shown as source")
                return pictures, notes
            errors += (done.stdout or "") + (done.stderr or "")
        failed = {name for name in names if re.search(r"(?i)error line \d+ in file:.*" + re.escape(name), errors)}
        for k, name in enumerate(names):
            png, svg = Path(tmp) / f"{name}.png", Path(tmp) / f"{name}.svg"
            if name in failed or not png.is_file():
                line = re.search(r"(?i)error line (\d+) in file:[^\n]*" + re.escape(name), errors)
                notes.append(f"diagram {k + 1} ({name}.puml) has a PlantUML error"
                             + (f" at line {line.group(1)}" if line else "") + " - shown as source; fix the block")
                continue
            data = png.read_bytes()
            size = png_size(data)
            if not size:
                notes.append(f"diagram {k + 1}: PlantUML wrote no usable picture - shown as source")
                continue
            shutil.copyfile(png, outdir / png.name)
            picture = {"png": data, "svg": None, "size": size, "source": f"{name}.puml"}
            if svg.is_file():
                shutil.copyfile(svg, outdir / svg.name)
                picture["svg"] = svg.read_bytes()
            pictures[k] = picture
    if not graphviz and any(len(s.splitlines()) > LARGE for s in sources):
        notes.append(GRAPHVIZ_HINT)
    return pictures, notes
