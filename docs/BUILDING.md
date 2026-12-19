# Building RC2040-ROMWBW

This guide covers building RC2040-ROMWBW for the Raspberry Pi Pico (RP2040) and Pico 2 (RP2350), the CMake options, and the source-level switches. It is written from the current code (`CMakeLists.txt`, `makeboth.sh` and `RomWBW.c`).

See also: [User guide](USER-GUIDE.md).

> The steps below were written from reading the build files. Check them with a test build on your own machine.

## 1. Prerequisites

On Debian/Ubuntu/Raspberry Pi OS:

```shell
sudo apt update
sudo apt install cmake gcc-arm-none-eabi libnewlib-arm-none-eabi build-essential libstdc++-arm-none-eabi-newlib
git clone -b master https://github.com/raspberrypi/pico-sdk.git
cd pico-sdk && git submodule update --init
export PICO_SDK_PATH=/path/to/pico-sdk
```

`pico_sdk_import.cmake` is already in the repository.

## 2. Build

Use a separate build directory for each chip. CMake remembers `PICO_PLATFORM`, so reusing one directory for both chips gives confusing results.

### Both chips with the script

```shell
cd RC2040-ROMWBW
export PICO_SDK_PATH=/path/to/pico-sdk
git submodule update --init --recursive
./makeboth.sh
```

`makeboth.sh` creates `Build2040` (`PICO_PLATFORM=rp2040`) and `Build2350` (`PICO_PLATFORM=rp2350`) and runs `make -j7` in each. The script contains a hard-coded SDK path (`/home/pico-sdk`), so edit it to match your machine.

### By hand

```shell
cd RC2040-ROMWBW
git submodule update --init --recursive

# Raspberry Pi Pico (RP2040)
mkdir Build2040 && cd Build2040
cmake -DPICO_PLATFORM=rp2040 .. && make -j4
cd ..

# Raspberry Pi Pico 2 (RP2350)
mkdir Build2350 && cd Build2350
cmake -DPICO_PLATFORM=rp2350 .. && make -j4
```

Output in each build directory: `RomWBW.uf2` (the file to flash), plus `RomWBW.bin`, `RomWBW.hex`, `RomWBW.elf` and the map and disassembly files.

At the end of linking the build prints a memory usage summary (`--print-memory-usage` is set in `CMakeLists.txt`).

## 3. Flashing

1. Hold the **BOOTSEL** button on the Pico while plugging it into USB.
2. Copy `RomWBW.uf2` onto the `RPI-RP2` (Pico) or `RP2350` (Pico 2) drive that appears.
3. The board reboots into RC2040-ROMWBW.

Because the firmware sets `PICO_STDIO_USB_ENABLE_RESET_VIA_BAUD_RATE=1`, opening the USB serial port at 1200 baud reboots the Pico into the bootloader, so you do not need to press BOOTSEL again for later updates.

**Flash layout.** The firmware lives at the start of flash. The 512 KB RomWBW ROM image is copied from the SD card into flash at an offset of 1 MB (`FLASH_TARGET_OFFSET`). The firmware must therefore stay below 1 MB, and the board needs at least 1.5 MB of flash. A UF2 normally writes only the firmware area. The ROM is checked at every start-up and reloaded from the SD card if it does not match (see the [user guide](USER-GUIDE.md#7-the-rom-image-and-flash)).

## 4. CMake options

| Option | Values | Notes |
|---|---|---|
| `-DPICO_PLATFORM` | `rp2040` (Pico) or `rp2350` (Pico 2) | The main option, and the only one `makeboth.sh` sets. If unset, the SDK default (`rp2040`) is used. |
| `-DCMAKE_BUILD_TYPE` | `Release`, `Debug`, `RelWithDebInfo`, `MinSizeRel` | If unset, the Pico SDK uses `Release`. Use `Release` for normal use, because a `Debug` build is slower. |
| `-DPICO_SDK_PATH` | path | Alternative to the `PICO_SDK_PATH` environment variable. |
| `-DPICO_SDK_FETCH_FROM_GIT=ON` | on/off | Downloads the SDK during configuration if no path is set. `PICO_SDK_FETCH_FROM_GIT_PATH` chooses where it is put. |
| `-DPICO_BOARD` | e.g. `pico`, `pico2` | Optional. The default board is `pico`. |
| `-DSD_CLK_FAST` | whole number of MHz, default `25` | Build-time fallback SD SPI clock used to mount the card and when `SPEED:sd_clock` is absent from `rc2040.ini`. Set `SPEED:sd_clock` at runtime to choose the normal data-transfer rate without rebuilding. |

Example with everything explicit:

```shell
cmake -DPICO_SDK_PATH=$HOME/pico-sdk -DPICO_PLATFORM=rp2350 -DCMAKE_BUILD_TYPE=Release ..
```

### Fixed in `CMakeLists.txt`

| Setting | Value |
|---|---|
| Language standards | C11, C++17 |
| Linker flag | `-Wl,--print-memory-usage` |
| Stdio | USB enabled. UART stdio is commented out, so debug output goes to USB only. |
| `PICO_STDIO_USB_ENABLE_RESET_VIA_BAUD_RATE` | 1 (1200 baud reset to bootloader) |
| `PICO_STDIO_USB_ENABLE_RESET_VIA_VENDOR_INTERFACE` | 0 |
| Linked libraries | `pico_multicore`, `pico_stdlib`, `hardware_gpio`, `hardware_pwm`, `hardware_pio`, `hardware_dma`, `hardware_irq`, `hardware_flash`, `hardware_spi`, `no-OS-FatFS-SD-SDIO-SPI-RPi-Pico`, `libz80` and `display` |
| Extra outputs | `.uf2`, `.bin`, `.hex`, map and disassembly (`pico_add_extra_outputs`) |

### Sub-projects

| Directory | Library | Notes |
|---|---|---|
| `libz80` | Z80 core | Compiled with `-Os`. Its hot code is placed in RAM (see section 6). |
| `lib/no-OS-FatFS-SD-SDIO-SPI-RPi-Pico` | FatFS plus SPI/SDIO drivers | This project uses SPI0 on GPIO16–19. FatFS settings are preserved in `fatfs_config/ffconf.h`, including relative paths (`FF_FS_RPATH`) used by the SD directory feature. |
| `display` | SSD1306 OLED driver | Always built and linked, even without `WithDisplay`. It pulls in `hardware_i2c`. Its `CMakeLists.txt` sets `PICO_BOARD pico_w`, but that only applies inside that folder and does not change the board for the main build. |

## 5. Source-level switches (edited at the top of `RomWBW.c`)

These are edited in the source. They are not passed to CMake.

| Switch | Default | Effect |
|---|---|---|
| `RCROMWBW` | defined | Selects the pin map for the RomWBW PCB kit (8-bit port order, NeoPixel on GPIO28). Comment it out for the RC2040 PCB kit. |
| `WithDisplay` | commented out | Adds the OLED display emulation. The serial select switch moves to GPIO11 and GPIO12/13 become the I2C pins. |
| `FFS_ENABLE` | defined automatically on RP2350 only | Fast File Serial transfer from the AUX button. It needs the extra RAM of the Pico 2. |
| `DevBoard` | not defined | Sound pins become GPIO20 and GPIO21 instead of GPIO15 and GPIO14. Define it in the source or with `-DDevBoard`. |
| `SD_BASE_DIR` | `"/romwbw"` | Directory on the SD card that every file is read from and written to. |
| SD card wiring | MISO 16, CS 17, SCK 18, MOSI 19 | Defined in `sd_hw_config.c`; SPI0 native pins. |
| `PIOAp[]` | depends on `RCROMWBW` | GPIO pins for the 8-bit port, bit 0 first. |
| `FLASH_TARGET_OFFSET` | 1 MB | Where the ROM image is stored in flash. |
| `NUM_PIXELS`, `RGBW` | 128, 0 | NeoPixel maximum count, and RGBW (1) or RGB (0) LEDs. |

Chip-dependent values are chosen automatically:

| | Pico (RP2040) | Pico 2 (RP2350) |
|---|---|---|
| RAM pages (16 KB each) | 10 (160 KB) | 20 (320 KB) |
| ROM pages (16 KB each) | 32 (512 KB, in flash) | 32 (512 KB, in flash) |
| `FFS_ENABLE` | not defined | defined |

All GPIO assignments are listed in the [user guide](USER-GUIDE.md#13-gpio-pin-map).

## 6. Performance and memory notes

- The firmware starts at 125 MHz while it reads `rc2040.ini`, then applies `SPEED:core_voltage` before switching to `SPEED:overclock` (250 MHz and 1.20 V in the sample configuration).
- The Z80 core (`libz80`) is compiled with `-Os`. Its main opcode handlers, helper functions and execute loop, plus the memory read/write callbacks in `RomWBW.c`, are placed in RAM instead of flash. They are marked with `Z80_FAST` and `__not_in_flash_func`.
- The main opcode table is also kept in RAM.
- The instruction trace hook is only attached while `TRACE_CPU` tracing is on.
- RAM is tight on the Pico (RP2040). If linking fails with a message that RAM has overflowed, reduce what is marked `Z80_FAST`.

## 7. Building the ROM image

The RomWBW ROM image itself is not built by this project. It is built from the RomWBW source with the configuration files in `Compiling-custom-ROMWBW`. See `Compiling-custom-ROMWBW/readme.md` for the steps and the variants for the RC2040, RomWBW kit, Pico and Pico 2.

## 8. Troubleshooting the build

| Symptom | Likely cause |
|---|---|
| `PICO_SDK_PATH` not set / SDK not found | Export `PICO_SDK_PATH` or pass `-DPICO_SDK_PATH=...`. |
| `makeboth.sh` cannot find the SDK | Edit the hard-coded `/home/pico-sdk` path in the script. |
| `arm-none-eabi-gcc` not found | Install `gcc-arm-none-eabi` and `libnewlib-arm-none-eabi`. |
| Wrong chip after changing `PICO_PLATFORM` | Delete the build directory and start again. CMake caches the old value. |
| Cache points at a different SDK path | Delete the shipped `build` directory, if you have one, and run CMake in a fresh directory. |
| Link error: RAM overflowed | See section 6. |
