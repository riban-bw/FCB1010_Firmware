# Build hook: put the firmware version that was just linked into the documentation's
# "N. Lamp test and version" table row (any page number). Usage:
#   readme_version.py <version.h> <version_build.inc> <docs/configuration.md>
# In that row it rewrites the four display examples, in order, as the display shows them
# (all in decimal): major with a trailing dot (`MM.`), minor and patch with dots both sides
# (`.mm.`, `.pp.`) and build with a leading dot (`.bb`). The file is only written when
# something changes; if the row or one of the examples is missing it prints a note and
# changes nothing.
import re
import sys

version_h, build_inc, readme = sys.argv[1], sys.argv[2], sys.argv[3]


def number(path, name):
    found = re.search(r"^#define " + name + r" (0x[0-9A-Fa-f]+|[0-9]+)", open(path).read(), re.M)

    if not found:
        sys.exit("%s: no '#define %s' line" % (path, name))

    return int(found.group(1), 0) & 0xFF


parts = [number(version_h, "FW_VERSION_MAJOR"), number(version_h, "FW_VERSION_MINOR"),
         number(version_h, "FW_VERSION_PATCH"), number(build_inc, "FW_VERSION_BUILD")]
# The dots before and after each part's example.
forms = [("", "."), (".", "."), (".", "."), (".", "")]

text = open(readme).read()
row = re.search(r"^\| *\d+\. Lamp test and version *\|.*$", text, re.M)

if not row:
    print("note: %s has no '| N. Lamp test and version |' table row; version not recorded" % readme)
    sys.exit(0)

line = row.group(0)
# Every example in backticks: an optional dot, two or three digits (hex digits too, from
# when the build was hex), an optional dot.
examples = list(re.finditer(r"`(\.?)1?[0-9A-Fa-f]{2}(\.?)`", line))

if [(m.group(1), m.group(2)) for m in examples] != forms:
    print("note: the version row needs the examples `MM.`, `.mm.`, `.pp.` and `.bb` in that order; version not recorded")
    sys.exit(0)

new = line

for m, value, (before, after) in reversed(list(zip(examples, parts, forms))):
    new = new[:m.start()] + "`%s%02d%s`" % (before, value, after) + new[m.end():]

if new != line:
    open(readme, "w").write(text[:row.start()] + new + text[row.end():])
    print("updated the version in %s to %d.%d.%d build %d" % (readme, *parts))
