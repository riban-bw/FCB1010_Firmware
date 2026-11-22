# Build hook: check the firmware code size against the ROM size and record it in the
# documentation. Usage: check_size.py <raw image .bin> <rom size in bytes> [docs/building.md]
# Fails (exit 1) if the code does not fit; without the documentation file it only checks. Rewrites the size sentence ("The code
# is about N KB (N bytes at the last build), so it needs a N KB or larger chip") only when
# the numbers change, and warns if that sentence is missing.
import os
import re
import sys

image, rom_size = sys.argv[1], int(sys.argv[2])
readme = sys.argv[3] if len(sys.argv) > 3 else None
size = os.path.getsize(image)

if size > rom_size:
    sys.exit("firmware size: %d bytes is over the %d byte ROM by %d" % (size, rom_size, size - rom_size))

if readme is None:
    sys.exit(0)

# Smallest standard EPROM that holds it (8 KB 2764 upwards).
chip = 8192
while chip < size:
    chip *= 2

print("firmware size: %d bytes (%.1f KB), %d free of %d; fits a %d KB or larger chip"
      % (size, size / 1024, rom_size - size, rom_size, chip // 1024))

# The ROM socket decodes A0-A14, so 32KB is the limit; warn well before it, so the code
# can be optimised for size in time.
if size > rom_size - 2048:
    print("note: the code is within %d bytes of the %d byte ROM: time to optimise for size"
          % (rom_size - size, rom_size))

# No space before the unit (documentation style); an older spaced sentence is still found.
pattern = re.compile(r"The code is about [0-9.]+ ?KB \([0-9]+ bytes at the last build\), "
                     r"so it needs an? [0-9]+ ?KB or larger chip")
new = ("The code is about %.1fKB (%d bytes at the last build), so it needs a %dKB or larger chip"
       % (size / 1024, size, chip // 1024))

text = open(readme).read()
found = pattern.search(text)

if not found:
    print("note: %s has no 'The code is about ... larger chip' sentence; size not recorded" % readme)
elif found.group(0) != new:
    open(readme, "w").write(text[:found.start()] + new + text[found.end():])
    print("updated the size in " + readme)
