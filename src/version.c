#include "platform.h"
#include "version.h"

// The firmware build passes the next build number as -DFW_VERSION_BUILD, and `make` writes
// it to version_build.inc only once the image is built; the host tests and the editor
// take the file's.
#ifndef FW_VERSION_BUILD
#include "version_build.inc"
#endif

#if FW_VERSION_BUILD > 127
#error FW_VERSION_BUILD must be 0-127
#endif

// Major, minor, patch and build, as the identity reply and the settings dump send them.
const CODE uint8_t fw_version[4] = { FW_VERSION_MAJOR, FW_VERSION_MINOR, FW_VERSION_PATCH, FW_VERSION_BUILD };
