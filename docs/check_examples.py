"""Compare the tables and examples of the docs with the source of the plugin.

Standard library only. The package is not imported: the sources are read as text
and as an AST. Run from any directory: ``python3 docs/check_examples.py``.
"""
import ast
import json
import re
from pathlib import Path

try:
    import tomllib
except ImportError:  # pragma: no cover
    raise SystemExit("this check needs tomllib")

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "ovos_tts_transformer_audiosr"
CLASS = "AudioSRTTSTransformer"
# keys that the ovos-audio runner reads, not the plugin
RUNNER_KEYS = {"active"}

SOURCE = (ROOT / PACKAGE / "__init__.py").read_text(encoding="utf-8")
TREE = ast.parse(SOURCE)
PAGES = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
         for p in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]}
failures = []
compared = []


def check(label, got, want):
    compared.append(f"{label}: {want}")
    if got != want:
        failures.append(f"{label}: the docs say {got!r}, the source says {want!r}")


def rows(page, header):
    """Cells of each row of the table whose first header cell is ``header``."""
    out, inside = [], False
    for line in PAGES[page].splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0] == header:
            inside = True
        elif inside and line.startswith("|"):
            if not set(cells[0]) <= {"-", ":"}:
                out.append(cells)
        elif inside:
            break
    return out


def blocks(language):
    for name, text in PAGES.items():
        for body in re.findall(rf"^```{language}\n(.*?)^```", text, re.S | re.M):
            yield name, body


def calls(attr):
    for node in ast.walk(TREE):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == attr:
            yield node


# source facts
defaults = {c.args[0].value: c.args[1].value for c in calls("get")
            if ast.unparse(c.func.value) == "self.config"}
cls = next(n for n in TREE.body if isinstance(n, ast.ClassDef) and n.name == CLASS)
methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
init = methods["__init__"]
params = dict(zip([a.arg for a in init.args.args][-len(init.args.defaults):],
                  [ast.literal_eval(d) for d in init.args.defaults]))
rate = next(ast.literal_eval(n.value) for n in TREE.body
            if isinstance(n, ast.Assign) and n.targets[0].id == "OUTPUT_SAMPLE_RATE")
strings = " ".join(n.value for n in ast.walk(TREE) if isinstance(n, ast.Constant) and isinstance(n.value, str))
comments = " ".join(line.strip().lstrip("# ") for line in SOURCE.splitlines() if line.strip().startswith("#"))
others = re.search(r"([\w]+(?:/[\w]+)+) are also available", comments).group(1).split("/")
entry = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["entry-points"]["opm.transformer.tts"]
plugin = next(iter(entry))
check("entry point class", CLASS, entry[plugin].split(":")[1])

# config key table of the README
table = {r[0].strip("`"): r[1].strip("`") for r in rows("README.md", "Key")}
check("config keys", sorted(set(table) - RUNNER_KEYS), sorted(defaults))
for key, value in defaults.items():
    check(f"default of {key}", json.loads(table.get(key, "null")), value)

# engine table
engines = [r[0].strip("`") for r in rows("docs/engines.md", "`engine`")]
check("engines", sorted(engines), sorted([defaults["engine"], *others]))

# configuration blocks
for page, body in blocks("json"):
    section = json.loads(body)["tts_transformers"]
    check(f"{page} json block holds the plugin name", plugin in section, True)
    used = set(section.get(plugin, {}))
    check(f"{page} json block has no unknown key", sorted(used - set(defaults) - RUNNER_KEYS), [])
    if "engine" in section.get(plugin, {}):
        check(f"{page} engine value is in the table", section[plugin]["engine"] in engines, True)

# Python examples
for page, body in blocks("python"):
    for node in ast.walk(ast.parse(body)):
        if isinstance(node, ast.ImportFrom):
            check(f"{page} import", (node.module, [a.name for a in node.names]), (PACKAGE, [CLASS]))
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            check(f"{page} method {node.func.attr}", node.func.attr in methods, True)

# priority, output rate and output suffix
page = PAGES["docs/how-it-works.md"]
check("priority", int(re.search(r"has the priority (\d+)", page).group(1)), params["priority"])
check("output rate (kHz)", int(re.search(r"mono WAV file at (\d+) kHz", page).group(1)) * 1000, rate)
suffix = next(n.value for n in ast.walk(methods["transform"])
              if isinstance(n, ast.Constant) and str(n.value).endswith(".wav") and str(n.value).startswith("_"))
for source_name, output in ((r[0].strip("`"), r[1].strip("`")) for r in rows("docs/how-it-works.md", "Input file")):
    stem = source_name[:-4] if source_name.endswith(".wav") else source_name
    check(f"output of {source_name}", output, stem + suffix)

# log messages
levels = {}
for level in ("info", "warning", "debug"):
    levels[level] = " ".join(
        "".join(c.value for c in ast.walk(call.args[0]) if isinstance(c, ast.Constant))
        for call in calls(level) if ast.unparse(call.func.value) == "LOG")
log_rows = rows("docs/how-it-works.md", "The log contains")
check("number of log rows", len(log_rows), sum(1 for lv in levels for _ in calls(lv)))
for message, level, _ in log_rows:
    check(f"log message {message}", message.strip("`") in levels.get(level, ""), True)
check("pip command of the warning", "pip install ovos-tts-transformer-audiosr" in strings, True)

print("\n".join(compared))
print(f"compared: {len(compared)}, failures: {len(failures)}")
for failure in failures:
    print("FAIL", failure)
raise SystemExit(1 if failures else 0)
