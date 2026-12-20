#pragma once

// Copy this block into an ignored src/secrets.h and edit it there.
#if __has_include("secrets.h")
#include "secrets.h"
#else
constexpr char SSID[] = "";
constexpr char WIFI_PASSWORD[] = "";
constexpr char BROKER[] = "";
constexpr uint16_t PORT = 1883;
constexpr char USERNAME[] = "";
constexpr char PASSWORD[] = "";
#endif
