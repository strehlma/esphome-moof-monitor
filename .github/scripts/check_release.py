"""Checks run on every pull request.

1. Version consistency: COMPONENT_VERSION, vanmoof/bike.yaml, the README install
   refs and a CHANGELOG section must all name the same version.
2. Privacy: no real MAC addresses, keys, IP addresses, e-mail addresses or local
   home paths in the published files. Placeholders are allowed.

Usage: python .github/scripts/check_release.py [--print-version | --notes VERSION]
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def component_version():
    text = (ROOT / "components/vanmoof_ble/__init__.py").read_text()
    return re.search(r'COMPONENT_VERSION = "([0-9.]+)"', text).group(1)


def changelog_section(version):
    text = (ROOT / "CHANGELOG.md").read_text()
    m = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else None


def check_versions(errors):
    v = component_version()
    bike = (ROOT / "vanmoof/bike.yaml").read_text()
    if f'version: "{v}"' not in bike:
        errors.append(f"vanmoof/bike.yaml: esphome.project.version is not {v}")
    readme = (ROOT / "README.md").read_text()
    for ref in re.findall(r"ref: v([0-9.]+)", readme) + re.findall(r"esphome-moof-monitor@v([0-9.]+)", readme):
        if ref != v:
            errors.append(f"README.md: install ref v{ref} does not match {v}")
    if not changelog_section(v):
        errors.append(f"CHANGELOG.md: no section '## [{v}]'")
    return v


PLACEHOLDER_MACS = {"AA:BB:CC:DD:EE:FF", "00:00:00:00:00:00", "XX:XX:XX:XX:XX:XX"}
CHECKS = [
    ("MAC address", re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b"),
     lambda m: m.upper().replace("-", ":") not in PLACEHOLDER_MACS),
    ("hex key", re.compile(r"\b[0-9A-Fa-f]{32}\b"),
     lambda m: len(set(m.lower())) > 2 and m.lower() != "00112233445566778899aabbccddeeff"),
    ("private IP address", re.compile(r"\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[01]))(?:\.\d{1,3}){2,3}\b"),
     lambda m: True),
    ("e-mail address", re.compile(r"\b[\w.+-]+@[\w-]+\.[a-z]{2,}\b", re.I),
     lambda m: not m.endswith("users.noreply.github.com")),
    ("local home path", re.compile(r"/Users/\w+|/home/(?!assistant)\w+"), lambda m: True),
]
SKIP_DIRS = {".git", ".esphome"}
SKIP_FILES = {"check_release.py"}


def check_privacy(errors):
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or SKIP_DIRS & set(path.relative_to(ROOT).parts) or path.name in SKIP_FILES:
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for i, line in enumerate(lines, 1):
            for label, rx, keep in CHECKS:
                for m in rx.findall(line):
                    if keep(m):
                        errors.append(f"{path.relative_to(ROOT)}:{i}: possible {label}: {m}")


def main():
    if sys.argv[1:2] == ["--print-version"]:
        print(component_version())
        return 0
    if sys.argv[1:2] == ["--notes"]:
        notes = changelog_section(sys.argv[2])
        if not notes:
            print(f"No CHANGELOG section for {sys.argv[2]}", file=sys.stderr)
            return 1
        print(notes)
        return 0
    errors = []
    v = check_versions(errors)
    check_privacy(errors)
    for e in errors:
        print(f"::error::{e}")
    print(f"Version {v}: {'FAILED' if errors else 'OK'} ({len(errors)} problem(s))")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
