# Build hook: fill the README's numbers that come from src/config.h (timings, hold times,
# CC numbers, channel, counts), so the documentation always describes the firmware that
# was built. Usage: readme_config.py <config.h> <file.md>... (the README and docs/*.md)
# Two kinds of update:
# - The "Compile-time configuration" table: every row whose first cell is a `NAME`
#   defined in config.h gets that definition in its second cell (a missing NAME prints a
#   note).
# - Numbers in the text: each is found by the words around it (the RULES below); only
#   the number itself is rewritten, in every place the words match. A rule whose words are
#   found in none of the files prints a note (the text was reworded) and changes nothing
#   for that value.
# A file is only written when something changes.
import re
import sys

config_h, docs = sys.argv[1], sys.argv[2:]
cfg_text = open(config_h).read()


def define(name):
    found = re.search(r"^#define " + name + r"\s+(\S.*?)\s*$", cfg_text, re.M)

    return found.group(1) if found else None


def num(name):
    found = re.search(r"^#define " + name + r"\s+(\d+)\s*$", cfg_text, re.M)

    if not found:
        sys.exit("%s: no '#define %s <number>' line" % (config_h, name))

    return int(found.group(1))


def num_list(name):
    found = re.search(r"^#define " + name + r"\s+([\d,\s]+?)\s*$", cfg_text, re.M)

    if not found:
        sys.exit("%s: no '#define %s <list>' line" % (config_h, name))

    return [int(v) for v in found.group(1).split(",")]


def secs(ms):
    return "%g" % (ms / 1000.0)


def sec_words(ms):
    return "1 second" if ms == 1000 else secs(ms) + " seconds"


# "CC 21 to 30" for a run of consecutive numbers, else "CC 21, 25, 22, ...".
def cc_words(ccs):
    if all(ccs[i + 1] == ccs[i] + 1 for i in range(len(ccs) - 1)):
        return "CC %d to %d" % (ccs[0], ccs[-1])

    return "CC " + ", ".join(str(c) for c in ccs)


stomp_cc = num_list("STOMP_CC_LIST")
pedal_cc = num_list("PEDAL_CC_LIST")
channel = num("MIDI_CHANNEL")
hold = num("MOMENTARY_HOLD_MS")
config_hold = num("CONFIG_HOLD_MS")
hold_real = (hold // 12) * 12 + num("DEBOUNCE_SAMPLES") * 12
modes = ["stomp", "stomp with momentary", "momentary", "inverted momentary"]
show = num("VERSION_SHOW_MS")
wrap = num("PROGRAM_WRAP") != 0
banks = num("BANK_COUNT")
# The user's wording says nothing about the ends when they stop (the default); with
# PROGRAM_WRAP a clause saying they wrap is added before the full stop.
WRAP_TEXT = ", wrapping from 127 back to 0, and from 0 to 127"
BANK_WRAP = ", wrapping from bank %d back to 1, and from 1 to %d" % (banks, banks)
CC_PATTERN = r"(CC [0-9][0-9, ]*(?: to [0-9]+)?)"

RULES = [
    # Using the pedal
    (r"Volume \(CC (\d+)\)", [pedal_cc[0]]),
    (r"Expression \(CC (\d+)\)", [pedal_cc[1]]),
    (r"UP \+ DOWN held ([\d.]+)s ", [secs(config_hold)]),
    (r"single MIDI channel \(channel (\d+) by default", [channel]),
    (r"Footswitches 1 to 10 send " + CC_PATTERN + ", with value", [cc_words(stomp_cc)]),
    (r"chosen in configuration mode \(default: ([a-z ]+)\)", [modes[num("DEFAULT_PEDAL_MODE") & 3]]),
    (r"a hold of more than ([\d.]+)s undoes it", [secs(hold)]),
    (r"Released within ([\d.]+ seconds?)", [sec_words(hold)]),
    (r"Released after more than ([\d.]+ seconds?)", [sec_words(hold)]),
    (r"If you let go within (a second|[\d.]+ seconds?) it stays",
     ["a second" if hold == 1000 else sec_words(hold)]),
    (r"step the program number by one, from 0 to 127(|" + re.escape(WRAP_TEXT) + r")\.",
     [WRAP_TEXT if wrap else ""]),
    (r"Held: after (\d+)ms the number auto-repeats at (\d+)Hz",
     [num("PROGRAM_REPEAT_DELAY_MS"), num("PROGRAM_REPEAT_HZ")]),
    (r"speeding up to about (\d+)Hz", [num("PROGRAM_REPEAT_FAST_HZ")]),
    (r"(\d+) banks, chosen with UP and DOWN", [banks]),
    (r"The pedal holds (\d+) banks", [banks]),
    (r"UP and DOWN step through the banks(|, wrapping from bank \d+ back to 1, and from 1 to \d+)\.",
     [BANK_WRAP if wrap else ""]),
    # Configuration
    (r"Hold UP and DOWN together for ([\d.]+ seconds?)", [sec_words(config_hold)]),
    (r"[Hh]old UP \(ENTER\) for ([\d.]+ seconds?)", [sec_words(hold)]),
    (r"hold DOWN \(ESCAPE\) for ([\d.]+ seconds?)", [sec_words(hold)]),
    (r"shows each of its settings for ([\d.]+ seconds?)", [sec_words(num("CONFIG_SHOW_MS"))]),
    (r"every LED lights for ([\d.]+ seconds?)", [sec_words(num("LAMP_TEST_MS"))]),
    (r"active sensing \(FE\) every (\d+)ms", [num("ACTIVE_SENSE_MS")]),
    (r"`On` or `Of`,? in turn, ([\d.]+ seconds?) each", [sec_words(num("CONFIG_SHOW_MS"))]),
    (r"shows its number for ([\d.]+ seconds?)", [sec_words(num("CONFIG_SWITCH_SHOW_MS"))]),
    (r"\| Every (\d+)ms when turned on", [num("ACTIVE_SENSE_MS")]),
    # Technical reference
    (CC_PATTERN + r" \(`STOMP_CC_LIST`\)", [cc_words(stomp_cc)]),
    (r"CC (\d+) and CC (\d+) \(`PEDAL_CC_LIST`\)", [pedal_cc[0], pedal_cc[1]]),
    (r"A CC on channel (\d+) with", [channel]),
    # ON / OFF are capitalised when they name a state; either case matches.
    (r"For example, CC (\d+) value 127 sets stomp 1 (?:on|ON)", [stomp_cc[0]]),
    (r"and CC (\d+) value 0 turns it (?:off|OFF)", [stomp_cc[0]]),
    (r"[Ii]f CC (\d+) turned switch 1 (?:on|ON), pressing switch 1 sends CC (\d+) value 0",
     [stomp_cc[0], stomp_cc[0]]),
    (r"`MOMENTARY_HOLD_MS` in `src/config\.h` \((?:default|currently) (\d+)\)", [hold]),
    (r"so the real threshold is about ([\d.]+)s", ["%.2f" % (hold_real / 1000.0)]),
    (r"`PROGRAM_REPEAT_FAST_AFTER_MS` \(([\d.]+)s\)", [secs(num("PROGRAM_REPEAT_FAST_AFTER_MS"))]),
    (r"shows as two decimal digits, one part (per second|every [\d.]+ seconds?)",
     ["per second" if show == 1000 else "every " + sec_words(show)]),
    (r"The ([\d.]+) second long-press threshold", [secs(hold)]),
    (r"Hold a footswitch for ([\d.]+ seconds?) to open its editor", [sec_words(hold)]),
    (r"`Er` shows for ([\d.]+ seconds?), then the pedal's value", [sec_words(num("CAL_ERROR_SHOW_MS"))]),
    (r"in turn, (a second|[\d.]+ seconds?) each", ["a second" if num("BANK_PC_LABEL_MS") == 1000 else sec_words(num("BANK_PC_LABEL_MS"))]),
    # Expression pedal pickup
    (r"comes within (\d+) steps? of that value", [num("PEDAL_PICKUP_WINDOW")]),
    (r"goes back to normal ([\d.]+ seconds?) after the pedal stops", [sec_words(num("PEDAL_PICKUP_SHOW_MS"))]),
]

texts = {path: open(path).read() for path in docs}
news = dict(texts)

for pattern, values in RULES:
    regex = re.compile(pattern)

    if not any(regex.search(t) for t in news.values()):
        print("note: no match in %s for '%s'; that value is not filled in" % (", ".join(docs), pattern))
        continue

    def fill(m):
        out = m.group(0)
        start = m.start(0)

        for i in range(len(values), 0, -1):
            a, b = m.start(i) - start, m.end(i) - start
            out = out[:a] + str(values[i - 1]) + out[b:]

        return out

    for path in docs:
        news[path] = regex.sub(fill, news[path])


# Units follow the README style: no space between a number and a unit symbol (0.6s,
# 400ms, 4Hz); spelled-out units keep it ("0.6 seconds").
# The option table: "| `NAME` | value | meaning |" rows.
def table_row(m):
    value = define(m.group(1))

    if value is None:
        print("note: `%s` is in an option table but not defined in %s" % (m.group(1), config_h))
        return m.group(0)

    return "| `%s` | %s |" % (m.group(1), value)


for path in docs:
    # Only the option table: rows whose first cell is a bare `NAME`.
    news[path] = re.sub(r"^\| `([A-Z][A-Z0-9_]*)` \| ([^|]*?) \|", table_row, news[path], flags=re.M)

    if news[path] != texts[path]:
        open(path, "w").write(news[path])
        print("updated the config.h values in " + path)
