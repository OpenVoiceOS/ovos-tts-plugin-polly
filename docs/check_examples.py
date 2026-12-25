#!/usr/bin/env python3
"""Compare the tables of README.md and docs/ with the source. Standard library only."""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "ovos_tts_plugin_polly"
MODULE = ast.parse((PACKAGE / "__init__.py").read_text(encoding="utf-8"))
BRIDGE = ast.parse((PACKAGE / "bidirectional.py").read_text(encoding="utf-8"))
PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
failures = []


def page(name):
    return (ROOT / name).read_text(encoding="utf-8")


def check(label, documented, code):
    if documented != code:
        failures.append(f"{label}\n  pages: {documented}\n  code:  {code}")


def rows(name, first_header):
    """Cells of each body row of the table whose header starts with `first_header`."""
    lines = page(name).splitlines()
    for i, line in enumerate(lines[:-1]):
        if line.startswith(f"| {first_header} |") and lines[i + 1].startswith("|-"):
            break
    else:
        sys.exit(f"{name}: no table with the header {first_header!r}")
    out = []
    for line in lines[i + 2:]:
        if not line.startswith("|"):
            break
        out.append([cell.strip() for cell in line.strip("|").split("|")])
    return out


def is_config(node):
    return isinstance(node, ast.Attribute) and node.attr == "config"


def config_keys():
    """Map each key that the plugin reads to its literal default, or None."""
    keys = {}
    for node in [*ast.walk(MODULE), *ast.walk(BRIDGE)]:
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                and node.func.attr == "get" and is_config(node.func.value):
            default = ast.literal_eval(node.args[1]) if len(node.args) > 1 else None
            key = node.args[0].value
            keys[key] = default if default is not None else keys.get(key)
        elif isinstance(node, ast.Subscript) and is_config(node.value) \
                and isinstance(node.slice, ast.Constant):
            keys.setdefault(node.slice.value, None)
    return keys


def assigned(name):
    """Value nodes of every assignment to `name` or `self.name` in the module."""
    for node in ast.walk(MODULE):
        if isinstance(node, ast.Assign):
            target = node.targets[0]
            if getattr(target, "id", getattr(target, "attr", None)) == name:
                yield node.value


def pick(node, output_format, engine):
    """Follow a chain of conditional expressions without running source code."""
    while isinstance(node, ast.IfExp):
        value = {"output_format": output_format, "engine": engine}[node.test.left.attr]
        other = ast.literal_eval(node.test.comparators[0])
        hit = value == other if isinstance(node.test.ops[0], ast.Eq) else value in other
        node = node.body if hit else node.orelse
    return ast.literal_eval(node)


keys = config_keys()
documented = rows("docs/configuration.md", "Key")
check("docs/configuration.md key set", sorted(r[0].strip("`") for r in documented), sorted(keys))
for name, table in (("docs/configuration.md", documented), ("README.md", rows("README.md", "Key"))):
    for row in table:
        key, default = row[0].strip("`"), row[1]
        if key not in keys:
            check(f"{name} key {key}", "documented", "not read by the code")
        elif key != "sample_rate":
            expected = "none" if keys[key] is None else f"`{keys[key]}`"
            check(f"{name} default of {key}", default, expected)

extensions = ast.literal_eval(next(assigned("extensions")))
rate_default = next(assigned("sample_rate")).args[0].values[1]
valid_rates = next(assigned("valid_rates"))
format_rows = rows("docs/configuration.md", "`output_format`")
check("output formats", [r[0].strip("`") for r in format_rows], list(extensions))
for row in format_rows:
    fmt = row[0].strip("`")
    check(f"extension of {fmt}", row[1].strip("`"), extensions.get(fmt))
    check(f"rates of {fmt}", [int(n) for n in row[2].split(", ")],
          sorted(int(n) for n in pick(valid_rates, fmt, "standard")))
    standard, neural = pick(rate_default, fmt, "standard"), pick(rate_default, fmt, "neural")
    expected = standard if standard == neural else f"{standard} (`standard`), {neural} (other engines)"
    check(f"default rate of {fmt}", row[3], str(expected))

engines = next(n.comparators[0] for n in ast.walk(MODULE) if isinstance(n, ast.Compare)
               and getattr(n.left, "attr", None) == "engine" and isinstance(n.ops[0], ast.NotIn))
for name in ("README.md", "docs/configuration.md"):
    cell = next(r[2] for r in rows(name, "Key") if r[0] == "`engine`")
    check(f"{name} engines", sorted(re.findall(r"`([^`]+)`", cell)), sorted(ast.literal_eval(engines)))

tags = ast.literal_eval(next(assigned("ssml_tags")))
check("SSML tags", sorted(t for r in rows("docs/ssml.md", "Tags") for t in re.findall(r"`([^`]+)`", r[0])),
      sorted(tags))

presets = {lang: list(dict.fromkeys(v["voice"] for v in voices))
           for lang, voices in ast.literal_eval(next(assigned("PollyTTSPluginConfig"))).items()}
leaders = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK",
           "kab", "hi-IN", "bn-IN", "mwr"]
order = leaders + sorted(set(presets) - set(leaders))
check("voice preset table", [(r[0], r[1]) for r in rows("docs/voices.md", "Language")],
      [(lang, ", ".join(presets[lang]) if lang in presets else "no preset") for lang in order])
count = re.search(r"voice presets for (\d+) language tags", page("docs/index.md"))
check("preset language count", int(count.group(1)), len(presets))

plugin = next(n for n in MODULE.body if isinstance(n, ast.ClassDef) and n.name == "PollyTTS")
methods = {n.name: n for n in plugin.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
for row in rows("docs/python.md", "Method"):
    signature = row[0].strip("`")
    name = signature.split("(")[0]
    args = methods[name].args
    args.args = args.args[1:]
    for arg in args.args:
        arg.annotation = None
    code = ast.parse(f"def {name}({ast.unparse(args)}): pass")
    pages_form = ast.parse(f"def {signature}: pass")
    check(f"signature of {name}", ast.dump(pages_form), ast.dump(code))

docker = dict(re.findall(r"^ARG (POLLY_\w+)=(\S+)$", page("Dockerfile"), re.M))
check("Docker build arguments",
      {r[0].strip("`"): r[1].strip("`") for r in rows("docs/docker.md", "Build argument")}, docker)

module_names = list(PYPROJECT["project"]["entry-points"]["opm.tts"])
for name in ["README.md", *sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs").glob("*.md"))]:
    for module in re.findall(r'"module": "([^"]+)"', page(name)):
        check(f"{name} module name", [module], module_names)

print(f"compared: {len(keys)} config keys, {len(format_rows)} output formats, {len(tags)} SSML tags, "
      f"{len(presets)} preset languages, method signatures, Docker arguments, module names")
for failure in failures:
    print(failure)
print(f"differences: {len(failures)}")
sys.exit(1 if failures else 0)
