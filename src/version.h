#ifndef VERSION_H
#define VERSION_H

#include "platform.h"

// Firmware version (semantic versioning): major, minor and patch, set by hand, 0-127 each
// (MIDI sends each as one 7-bit byte). The build number is in version_build.inc.
#define FW_VERSION_MAJOR 1
#define FW_VERSION_MINOR 8
#define FW_VERSION_PATCH 0

#if FW_VERSION_MAJOR > 127 || FW_VERSION_MINOR > 127 || FW_VERSION_PATCH > 127
#error FW_VERSION_MAJOR, FW_VERSION_MINOR and FW_VERSION_PATCH must be 0-127
#endif

// The build number (0-127) is in src/version_build.inc, which `make` increments each time
// it builds the firmware image successfully. It is compiled only into version.c (built at link time),
// so bumping it does not make the other objects out of date.
// fw_version[] = { major, minor, patch, build }, as MIDI sends them.
extern const CODE uint8_t fw_version[4];

#endif
