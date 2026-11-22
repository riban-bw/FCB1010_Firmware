# Add one to FW_VERSION_BUILD in the given file (default src/version_build.inc), in
# decimal, wrapping from 127 to 0 (MIDI sends it as one 7-bit byte). With --next it only
# prints the next number, changing nothing: `make` links the image with that number and
# writes it once the build has succeeded.
import re
import sys

args = [a for a in sys.argv[1:] if a != "--next"]
only_next = len(args) < len(sys.argv) - 1
path = args[0] if args else "src/version_build.inc"
text = open(path).read()
pattern = re.compile(r"^(#define FW_VERSION_BUILD )(0x[0-9A-Fa-f]+|[0-9]+)", re.M)
found = pattern.search(text)

if not found:
    sys.exit(path + ": no '#define FW_VERSION_BUILD <number>' line")

build = (int(found.group(2), 0) + 1) & 0x7F

if only_next:
    print(build)
    sys.exit(0)

text = text[:found.start()] + "%s%d" % (found.group(1), build) + text[found.end():]
open(path, "w").write(text)
print("firmware build %d" % build)
