# RC2040-ROMWBW User Guide

RC2040-ROMWBW runs [RomWBW](https://github.com/wwarthen/RomWBW) (a Z80 monitor, CP/M 80, CP/M 3, ZPM3 and a collection of programs) on a Raspberry Pi Pico (RP2040) or Pico 2 (RP2350). It emulates a Z80, a 512 KB ROM / RAM banked memory card like the RC2014 one, a serial port (SIO or ACIA), two IDE/CF disks backed by files on an SD card, and extras: an 8-bit port, a beeper, speech, NeoPixels and an optional small display.

It is designed for the Pico-WBW PCB kit from Extreme Kits and also works with the RC2040 PCB. This guide is written from the current source code. See [BUILDING.md](BUILDING.md) for building and flashing, and the project [README](../README.md) for background.

## Contents

1. [Quick start](#1-quick-start)
2. [SD card layout](#2-sd-card-layout)
3. [Configuration file (rc2040.ini)](#3-configuration-file-rc2040ini)
4. [Console and serial ports](#4-console-and-serial-ports)
5. [Buttons and LEDs](#5-buttons-and-leds)
6. [Memory and banking](#6-memory-and-banking)
7. [The ROM image and flash](#7-the-rom-image-and-flash)
8. [Disks](#8-disks)
9. [I/O port map](#9-io-port-map)
10. [Sound and speech](#10-sound-and-speech)
11. [Display, NeoPixels and the 8-bit port](#11-display-neopixels-and-the-8-bit-port)
12. [Fast File Serial transfer (FFS)](#12-fast-file-serial-transfer-ffs)
13. [GPIO pin map](#13-gpio-pin-map)
14. [Debugging](#14-debugging)
15. [Troubleshooting](#15-troubleshooting)
16. [Known quirks](#16-known-quirks)

## 1. Quick start

1. **Build or obtain the firmware.** Build `RomWBW.uf2` as described in [BUILDING.md](BUILDING.md) and flash it by holding BOOTSEL while plugging in the Pico. Use the Pico build on a Pico and the Pico 2 build on a Pico 2.
2. **Prepare the SD card.** Format it as FAT32. Copy the `romwbw` folder from the `sd-card` folder to the **root** of the card, so the files end up in `/romwbw`. Unzip any `.zip` disk images first.
3. **Choose a ROM and a disk.** The sample `rc2040.ini` expects the ROM file and the disk files in the `romwbw` folder itself, but they are shipped in the `ROMS` and `DISKS` sub folders. Either copy the ones you want up into `romwbw`, or edit the ini to include the sub folder, for example `romfile = "ROMS/RCZ80_std_picoFP.rom";`. See [SD card layout](#2-sd-card-layout).
4. **Wire the SD card** (see the [GPIO pin map](#13-gpio-pin-map)).
5. **Connect a terminal** at **115200 baud, 8 data bits, no parity, 1 stop bit**. The serial port used (USB or UART) is chosen by a switch, see [Console and serial ports](#4-console-and-serial-ports).
6. **Power up.** The first start loads the ROM from the SD card into the Pico's flash, which takes a little while. Then RomWBW starts and shows its boot menu.

## 2. SD card layout

All files are read from, and written to, one directory on the card: **`/romwbw`**. Every file name and sub directory used by the emulator is relative to it. The directory name is the `SD_BASE_DIR` define in `RomWBW.c`.

```
/romwbw
  rc2040.ini                 configuration (see section 3)
  RCZ80_std_picoFP.rom       ROM image, 512 KB
  CPMIDE.id                  1 KB drive identity file (512 or 1K format)
  diskdefs                   disk definitions (needed for FFS)
  hd512_infocom.img          disk image for IDE 0
  hd512_games.img            disk image for IDE 1
  RomCkSum                   created automatically (see section 7)
```

The repository's `sd-card/romwbw` folder contains:

| Item | Contents |
|---|---|
| `rc2040.ini` | Example configuration for a Pico with the RomWBW kit. |
| `ROMS/` | Three ROM images, see below. |
| `DISKS/512/` | `CPMIDE.id`, `diskdefs`, `hd512_games.img` and `hd512_infocom.img` for 512-byte format disks. |
| `DISKS/1K/` | `CPMIDE.id`, `diskdefs` and a zipped combined `hd1k_combo` image for 1K format disks. |

Rules:

- **Use the `.id` file and `diskdefs` from the same folder as the images** (512 or 1K). The format of both disks must match the `.id` file.
- Only one 1K image can be loaded at a time. Adding two causes both to be corrupt.
- `diskdefs` must be at the top of `/romwbw` if you use FFS.

The three ROM images:

| ROM file | For |
|---|---|
| `RCZ80_std_pico.rom` | A Pico on an RC2040 kit |
| `RCZ80_std_picoFP.rom` | A Pico on a RomWBW kit (FP = front panel) |
| `RCZ80_std_pico2FP.rom` | A Pico 2 on a RomWBW kit |

The ROMs are built from RomWBW using the configuration files in the `Compiling-custom-ROMWBW` folder. The shipped `.asm` files include a front panel (FP) variant and an LCD variant for the display.

If the `/romwbw` directory does not exist the firmware stops with `SD DIR /romwbw NOT FOUND` (see [Troubleshooting](#15-troubleshooting)).

## 3. Configuration file (rc2040.ini)

`rc2040.ini` is a classic ini file in the `/romwbw` directory. Section names are in square brackets. Lines starting with `#` are ignored. Values may be quoted. Trailing `;` and `//` comments are accepted in the sample file.

### Sample

```ini
[IDE]
ide = 1 ;
idefilei = "CPMIDE.id";
idefile = "hd512_infocom.img";
idefile1 = "hd512_games.img";

[ROM]
romfile = "RCZ80_std_picoFP.rom";
romsize=0x80000; //512k

[CONSOLE]
port = 1;

[EMULATION]
serialtype = 1;
inidesc="ROMWBW SIO CPM RP2040 ";

[PORT]
leds = 0x30;

[SPEED]
overclock = 250;
core_voltage = 1.20;
sd_clock = 25;
```

### Option reference

| Section | Key | Default | Meaning |
|---|---|---|---|
| `IDE` | `ide` | 1 | 1 enables the IDE/CF disks, 0 disables them. |
| `IDE` | `iscf` | 0 | 0 = separate `.id` and `.img` files. 1 = CF-format image with its header inside the file. |
| `IDE` | `idefilei` | (none) | The `.id` identity file (used when `iscf` is 0). |
| `IDE` | `idefile` | (none) | Disk image for IDE 0. |
| `IDE` | `idefile1` | (none) | Disk image for IDE 1 (optional). |
| `ROM` | `romfile` | `XXXXXXXXXX.BIN` | ROM image file name. The default does not exist, so set this. |
| `ROM` | `romsize` | `0x2000` | Bytes of the ROM file to load into flash. Use `0x80000` (512 KB) for RomWBW. |
| `ROM` | `jumpto` | 0 | Start address for the Z80 after reset. 0 means the normal reset vector. |
| `CONSOLE` | `port` | see note | 0 = UART, 1 = USB. **The switch overrides this**, see [Console and serial ports](#4-console-and-serial-ports). |
| `EMULATION` | `serialtype` | 0 | 0 = ACIA (6850), 1 = SIO/2. The sample uses 1. |
| `EMULATION` | `inidesc` | `Default ini` | Text printed at start-up so you can tell which ini is loaded. |
| `SPEED` | `overclock` | 250 | Target system clock in MHz. 0 uses the 250 MHz default. |
| `SPEED` | `core_voltage` | 1.20 | Core regulator voltage in volts. Supported RP2040-compatible values are 0.85–1.30 V in 0.05 V steps. |
| `SPEED` | `sd_clock` | build default (25 MHz) | SD card SPI clock in MHz, from 1 to 50. Applied after the config file is read; the card first mounts at the build default. Lower it if you see SD read errors. |
| `DEBUG` | `trace` | 0 | Trace flags, see [Debugging](#14-debugging). |
| `DEBUG` | `watch` | 0 | Memory address. When the Z80 reads this address, the registers are printed. 0 disables it. |
| `PORT` | `pioa` | 0 | I/O port of the 8-bit port. A value of 256 or more switches the port off. |
| `PORT` | `leds` | 0x30 | Output latch for four LEDs on GPIO2–GPIO5. Bits 0–3 drive GPIO2–GPIO5; upper bits are ignored. |
| `PORT` | `spo256` | 0x28 | SP0256-AL2 data port. |
| `PORT` | `spo256freq` | 0x2A | SP0256-AL2 frequency port. |
| `PORT` | `cts256` | 0x2B | CTS256A-AL2 speech port. |
| `PORT` | `beep` | 0x29 | Beeper port. |
| `PORT` | `Neo` | 0x40 | First of the 8 NeoPixel ports. |
| `PORT` | `DisplayReg` | 0xDA | Display register port (only when built with `WithDisplay`). |
| `PORT` | `DisplayData` | 0xDB | Display data port (only when built with `WithDisplay`). |

Numbers can be decimal or hexadecimal (`0x4000`).

**Notes**

- The ROM address select keys (`a13`, `a14`, `a15`) and `ramonly` are not used. RomWBW does not need ROM position selection.
- `ROM:ovjump` is read but has no effect in this version.
- If there is no `rc2040.ini`, the defaults name a ROM that does not exist, and the firmware reports that no serial port was selected and stops.

## 4. Console and serial ports

| | |
|---|---|
| Settings | 115200 baud, 8 data bits, no parity, 1 stop bit |
| UART pins | GPIO0 (TX) and GPIO1 (RX) |
| USB | The Pico's USB serial (CDC) port |

**Which port is the console?** A switch decides, read at start-up:

| Switch GPIO | State | Console |
|---|---|---|
| GPIO13 (GPIO11 when built with `WithDisplay`) | High (open, internal pull-up) | USB |
| | Low | UART |

This switch is read after the ini file, so it **overrides** `CONSOLE:port`. On a board with no switch fitted the pin is pulled high, so the console is USB. The Pico-WBW kit has this switch on the back of the board.

- Until the ini file has been read, start-up messages go to both USB and UART. Debug messages continue to go to USB afterwards.
- With the USB console the emulator waits for a terminal to connect for up to 3 seconds and then carries on.
- The ROM and the serial type must agree: an SIO ROM needs `serialtype = 1` and an ACIA ROM needs `serialtype = 0`.

**SIO A and B.** With SIO selected, RomWBW can use two serial ports. SIO A is mapped to the console port chosen above and SIO B is mapped to the other one (USB or UART). You can change this from the RomWBW boot menu.

## 5. Buttons and LEDs

The three buttons are read as active low with internal pull-ups. They are always set up, with no switch-board detection.

| Item | GPIO | Behaviour |
|---|---|---|
| RESET button | 7 | Prints a reset banner and the Z80 registers, then resets the Z80. The ROM and RAM are **not** reloaded from the SD card. |
| AUX button | 8 | Switches the AUX LED on, then starts file transfer mode (FFS) on a Pico 2. On a Pico it prints `Sorry FFS not compiled in`. |
| DUMP button | 9 | Prints the 64 KB of memory as hex on the console. See [Known quirks](#16-known-quirks) about `DUMP.BIN`. |
| AUX LED | 6 | On while the AUX button action runs. |
| Disk LED | 10 | Flashes with the Pico's on-board LED during start-up, lights while the disk sound plays, and flashes continuously (with the on-board LED) if the SD card cannot be initialised. |

The A13, A14 and A15 ROM address switches of the RC2040 are not used with RomWBW.

## 6. Memory and banking

RomWBW uses the memory model of the RC2014 512 KB RAM / 512 KB ROM card.

- **Before banking is enabled**, all of the Z80's 64 KB reads the first 16 KB ROM page (repeated four times). Writes are ignored. This is how the Z80 starts after reset.
- **Banking** divides the Z80 address space into four 16 KB areas. Four page registers choose which bank appears in each area, and a fifth register enables banking.
- **Banks 0 to 31** are the ROM pages, 16 KB each (512 KB, read from flash). Writing to ROM is ignored.
- **Banks 32 and above** are RAM pages, 16 KB each. Bank 32 is the first RAM page.

| Page register port | Controls |
|---|---|
| 0x78 | Bank for Z80 addresses 0000 to 3FFF |
| 0x79 | Bank for 4000 to 7FFF |
| 0x7A | Bank for 8000 to BFFF |
| 0x7B | Bank for C000 to FFFF |
| 0x7C | Banking enable. Any non-zero value enables it. |

The top address bit of these ports is ignored, so 0xF8 to 0xFC reach the same registers.

**RAM size.** The Pico has 264 KB of RAM in total, so the Pico build has **10 RAM pages (160 KB)**. This is enough with RomWBW's RAM disks turned off and allows CP/M 3 and ZPM3. The Pico 2 build has **20 RAM pages (320 KB)**. Accessing a RAM bank that does not exist prints `Ram bank read fail` or `Ram bank write fail` on the console.

A ROM-side description of the bank layout used by the supplied ROMs is in [MemoryMap.md](../MemoryMap.md).

## 7. The ROM image and flash

The 512 KB ROM image is kept in the Pico's flash, at an offset of 1 MB, so the Z80 reads it directly. At start-up the firmware checks whether the flash copy still matches the file named by `romfile`:

1. It calculates a checksum of the ROM area in flash and compares it with the checksum stored in the `RomCkSum` file on the SD card.
2. It compares the first 1 KB of the ROM file on the card with the flash.
3. If either differs, it says `ROM doesn't match ... reloading ROM`, copies the ROM file from the SD card into flash and writes a new `RomCkSum`.

This means you can change the ROM by changing `romfile` in the ini, or by replacing the file. To force a reload, **delete `RomCkSum`** from `/romwbw`. A reload takes a noticeable time at the start of that boot.

## 8. Disks

The emulated IDE controller (ports 0x10 to 0x17) works on files on the SD card. **Two disks** are supported, IDE 0 and IDE 1, set by `idefile` and `idefile1`. They are similar to the RC2014 SD card interface. The size in the `.id` file is overwritten, so two disks of different sizes can be used and still report correctly to the RomWBW BIOS.

| Format | `iscf` | Files |
|---|---|---|
| IMG | 0 | One `.id` file (`idefilei`) plus `.img` files |
| CF | 1 | Image files with the header inside |

- Both disks must be the same format (512 or 1K), and both must match the `.id` file and `diskdefs`.
- Only one 1K disk can be used at a time.
- Disk access plays a floppy disk sound and lights the disk LED.
- If the `.id` file or an image cannot be opened, the firmware prints an error such as `Error IDE ident file Open Fail` or `Error IDE Data Open Fail` and disables the IDE.

More about the `.id` file is at [the ID file structure notes](https://github.com/ExtremeElectronics/Pico-SD--IDE-interface--for-Rc2014/tree/main/ID-File-Structure). The `Support Programs` folder has Python programs to read and write `.id` files (see `Support Programs/readme.md`), and `sd-card/romwbw/DISKS/ID File details.txt` describes the file.

## 9. I/O port map

Ports are 8 bits wide. Reading a port that nothing uses returns `0x78`.

| Port | Device | Notes |
|---|---|---|
| 0x00 | 8-bit port | On the Pico-WBW PCB it is shared with the front panel switches and LEDs. |
| 0x10 to 0x17 | IDE / CF disk | Present when `ide = 1`. |
| 0x28 | SP0256-AL2 speech | Write an allophone number, or 0 to stop. Reads non-zero while busy. |
| 0x29 | Beeper | Write a MIDI note (1 to 127). 0 or 128 and above silences it. |
| 0x2A | SP0256 frequency | MIDI note (0 to 127) that sets the speech frequency. Default 91. |
| 0x2B | CTS256A-AL2 speech | Text-to-speech. See [section 10](#10-sound-and-speech). |
| 0x30 | LED output latch | Write bits 0–3 to drive GPIO2–GPIO5; reads return the latched low nibble. Configurable with `PORT:leds`. |
| 0x40 to 0x47 | NeoPixels | See [section 11](#11-display-neopixels-and-the-8-bit-port). |
| 0x78 to 0x7C | Memory page registers | See [section 6](#6-memory-and-banking). |
| 0x80 to 0x87 | SIO/2 serial | Used when `serialtype = 1`. |
| 0x80 to 0xBF | ACIA (6850) serial | Used when `serialtype = 0`. |
| 0xBA | QUART probe | Reads return 0xCC. |
| 0xDA | Display register | Only when built with `WithDisplay`. |
| 0xDB | Display data | Only when built with `WithDisplay`. |
| 0xFD | Trace low byte | Write to set the trace flags at run time. |
| 0xFE | Trace high byte | Write to set the trace flags at run time. |

Port numbers that can be changed in the ini file are listed in [section 3](#3-configuration-file-rc2040ini).

Code for a 16C550 UART at 0xA0 to 0xA7 exists but is not switched on by any ini option.

## 10. Sound and speech

Sound is output on **GPIO14 and GPIO15**. GPIO15 is the inverse of GPIO14, so a speaker or piezo can go directly across the two pins. The Pico-WBW kit has a built-in speaker. (A build with `DevBoard` uses GPIO20 and GPIO21 instead.)

**Beeper (port 0x29).** A background tone generator. Write a MIDI note number from 1 to 127 to play it. Write 0, or a value of 128 or more, to stop.

**SP0256-AL2 (port 0x28).** An emulation of the speech chip. Write an allophone number to play it, or 0 to stop. Reading the port gives a non-zero value while the chip is still playing. Port 0x2A sets the playback frequency as a MIDI note number (default 91).

**CTS256A-AL2 text-to-speech (port 0x2B).** Write text characters to the port to have them spoken. Writing 254 switches on speaking of the console output, and 253 switches it off. Reading the port returns the data-ready flag.

See the [SP0256-AL2 emulation notes](https://github.com/ExtremeElectronics/SP0256-AL2-Pico-Emulation-Detail) for more about the speech chip.

**Disk sound.** Reading and writing the disk plays a short floppy drive sound on the same speaker.

## 11. Display, NeoPixels and the 8-bit port

**Display (optional, `WithDisplay` builds only).** A small SSD1306 OLED (128 x 32, I2C address 0x3C) on I2C0 (SDA GPIO12, SCL GPIO13, 200 kHz) shows an emulated character LCD. The LCD is written through ports 0xDA (register) and 0xDB (data) and has CGRAM and DDRAM like an HD44780-style LCD. The `RCZ80_std_pico2FPLCD.asm` ROM configuration in `Compiling-custom-ROMWBW` is the LCD variant. A logo is shown at start-up and a "no disk" picture is shown if the SD card fails.

**NeoPixels.** WS2812 or WS2811 LEDs (RGB). The data pin is GPIO28 on the RomWBW PCB (`RCROMWBW`) and GPIO22 otherwise. For RGBW LEDs set `RGBW` to 1 in `RomWBW.c` and rebuild. The ports are 64 to 71 (0x40 to 0x47). Set a colour with red on port 69, green on port 70 and blue on port 71, then write the LED number to port 67. Up to 128 pixels are supported. NeoPixel support is marked as untested in the README.

**8-bit port (port 0x00).** Eight GPIO pins can be driven from the Z80:

- `OUT (0), value` makes the pins outputs and sets them to `value`.
- `IN A, (0)` makes the pins inputs and returns their state.

The port is always initialised unless the ini sets `pioa` to 256 or more. Bit 0 is the first pin in the table in the [GPIO pin map](#13-gpio-pin-map). On the Pico-WBW PCB this port is the front panel with its LEDs and switches.

**LED output latch (port 0x30 by default).** `OUT (0x30), value` latches the low four bits to GPIO2, GPIO3, GPIO4 and GPIO5, respectively; `IN A, (0x30)` reads back those four output bits. These pins overlap the 8-bit port on both supported pin maps. Writes through port `0x00` also update the LEDs, so the most recent write to either port determines their levels. A PIOA read restores the LED output levels after sampling the port pins. Change the latch port with `PORT:leds` if `0x30` conflicts with another configured device port.

## 12. Fast File Serial transfer (FFS)

FFS lets a PC copy files to and from the CP/M disk image on the SD card without stopping the emulation. **It is only available on the Pico 2 (RP2350)**, because the CP/M tools need 64 KB of RAM that a Pico does not have spare. It is untested at the moment, and only the first 4 slices of IDE 0 are accessible.

1. Put `diskdefs` in `/romwbw` on the SD card.
2. Press the **AUX** button. The USB serial port is freed for file transfer and the AUX LED comes on.
3. Run the transfer programs from the [RC20XX-file-transfer-programs](https://github.com/ExtremeElectronics/RC20XX-file-transfer-programs) project (Python 3) on the PC.
4. Run `EXIT-RC20xx.py` to return to the emulation.

CP/M does not notice files added behind its back. If you changed the drive you are logged into, switch to another drive and back to see the changes.

## 13. GPIO pin map

GPIO numbers, not physical pin numbers.

| GPIO | Function |
|---|---|
| 0 | UART TX |
| 1 | UART RX |
| 2, 3, 4, 5 | 8-bit port bits and LED latch outputs (see below) |
| 6 | AUX LED |
| 7 | RESET button |
| 8 | AUX button |
| 9 | DUMP button |
| 10 | Disk LED |
| 11 | Console select switch (when built with `WithDisplay`) |
| 12 | Display I2C SDA (`WithDisplay`) |
| 13 | Console select switch (no display) or display I2C SCL (`WithDisplay`) |
| 14, 15 | Sound (15 is inverted from 14). GPIO20 and 21 with `DevBoard` |
| 16 | SD card MISO |
| 17 | SD card CS |
| 18 | SD card SCK |
| 19 | SD card MOSI |
| 20, 21, 22, 26, 27 | 8-bit port bits (see below), GPIO22 is also the NeoPixel pin without `RCROMWBW` |
| 25 | Pico on-board LED (flashes at start-up) |
| 28 | NeoPixel data (with `RCROMWBW`) |

**8-bit port bit order** (bit 0 first):

| Build | Bit 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| `RCROMWBW` (default) | GPIO26 | GPIO22 | GPIO21 | GPIO20 | GPIO5 | GPIO4 | GPIO3 | GPIO2 |
| Without `RCROMWBW` | GPIO2 | GPIO3 | GPIO4 | GPIO5 | GPIO20 | GPIO21 | GPIO26 | GPIO27 |

The SD card uses SPI0. Its pin configuration is in `sd_hw_config.c`. The 8-bit port pins are `PIOAp[]` in `RomWBW.c`.

## 14. Debugging

Trace output goes to the console. Set the trace flags in the ini file (`DEBUG`, `trace`), or at run time by writing the low byte to port 0xFD and the high byte to port 0xFE. Add the values together to enable several.

| Value | Flag |
|---|---|
| 0x000001 | `TRACE_MEM` - memory reads and writes |
| 0x000002 | `TRACE_IO` - I/O port reads and writes |
| 0x000004 | `TRACE_ROM` - ROM reads |
| 0x000008 | `TRACE_UNK` - accesses to unknown ports |
| 0x000010 | `TRACE_CPU` - Z80 instructions (slow) |
| 0x000080 | `TRACE_SIO` - SIO serial |
| 0x000400 | `TRACE_IRQ` - interrupts |
| 0x002000 | `TRACE_IDE` - IDE disk |
| 0x400000 | `TRACE_ACIA` - ACIA serial |
| 0x800000 | `TRACE_BANK` - memory page register writes and bank accesses |
| 0x000020, 0x000040, 0x000100, 0x000200, 0x000800, 0x001000, 0x004000, 0x008000, 0x010000, 0x020000, 0x040000, 0x080000, 0x100000, 0x200000 | `TRACE_512`, `TRACE_RTC`, `TRACE_CTC`, `TRACE_CPLD`, `TRACE_UART`, `TRACE_Z84C15`, `TRACE_SPI`, `TRACE_SD`, `TRACE_PPIDE`, `TRACE_COPRO`, `TRACE_COPRO_IO`, `TRACE_TMS9918A`, `TRACE_FDC`, `TRACE_PS2` - inherited from the original emulator, see the source for what each one prints |

Tracing slows the emulation, `TRACE_CPU` and `TRACE_MEM` most of all. `DEBUG:watch` prints the Z80 registers whenever the given address is read.

Debug messages go to the USB serial port even when the UART is the console.

## 15. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `SD INIT FAIL`, disk LED flashes forever | The SD card was not found. Check the wiring on GPIO16 to GPIO19, that the card is FAT32, and the card seating. Some cards are happier at a lower SPI speed. |
| `SD DIR /romwbw NOT FOUND` | The card works but has no `romwbw` directory in its root. Copy the `romwbw` folder to the root. |
| `##ABORT## Serial default NOT selected` | There is no `rc2040.ini`, so the console was never chosen. Add the ini file. |
| Error naming `XXXXXXXXXX.BIN`, or a file open error | `rc2040.ini` is missing, or `romfile` names a file that is not in `/romwbw`. |
| Nothing on the terminal | The console switch (GPIO13, or GPIO11 with the display) decides USB or UART, not the ini. Check the switch position and the terminal port. |
| ROM does not start or looks wrong | Check `romsize` is `0x80000`, that the ROM matches the chip (Pico or Pico 2) and PCB, then delete `RomCkSum` to force a reload. |
| ROM reloads at every start | The checksum in `RomCkSum` or the first 1 KB of the ROM file does not match the flash after each load. Possible causes are a read-only card or a `romsize` that does not match the ROM file. |
| `Error IDE ident file Open Fail` or `Error IDE Data Open Fail` | The message ends with a FatFs error number. 4 or 5: the `.id` or `.img` name in the ini is wrong, or the file is not in `/romwbw`. 7 or 10: access denied or write-protected card. 1: an SD card read error, try a lower `SPEED:sd_clock` in `rc2040.ini` (for example `sd_clock = 12;`), check the SD wiring, or try another card. |
| Disks show as corrupt | The `.id` file, `diskdefs` and images are not all the same format (512 or 1K), or two 1K images were loaded. |
| Pressing AUX says `Sorry FFS not compiled in` | FFS is only built for the Pico 2. |
| `Ram bank read fail` | RomWBW is using more RAM banks than the build has. Use the ROM built for your chip. |

## 16. Known quirks

These are in the current code. They are listed so you know about them, not as fixes.

- **`DUMP.BIN` is not written.** The README says the DUMP button saves memory to a `.BIN` file on the SD card as well as the console. The code only writes the file when the SD mount result is non-zero, which is never the case once the card is working, so only the console dump happens.
- **The console switch overrides the ini.** The README says the serial port can be overridden in `rc2040.ini`. In the current code the switch is read after the ini and wins.
- **Display switch pin.** The comment at the top of `RomWBW.c` says the USB/UART switch moves to GPIO12 with the display. The code uses GPIO11 (GPIO12 is the display SDA pin).
- **`ROM:ovjump`** is read from the ini but is not used.
