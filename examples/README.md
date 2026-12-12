# CP/M LED counter

`LEDCOUNT.ASM` is a Z80 program for CP/M on this RC2040-ROMWBW build. It
outputs the values 0 through 15 to the four-bit LED latch, then repeats, with
one second between values.

Build it with `z80asm`:

```sh
z80asm -o LEDCOUNT.COM LEDCOUNT.ASM
```

Copy `LEDCOUNT.COM` to a CP/M drive and run `LEDCOUNT`. The program uses the
RomWBW HBIOS system timer to measure each second and expects the LED latch at
I/O port `30h`. If the latch port is changed in the firmware, update
`LED_PORT` in `LEDCOUNT.ASM` to match.

An active HBIOS timer is required. If HBIOS reports that no timer is available,
the program prints an error through CP/M BDOS and exits.

## Convert a COM file for CP/M LOAD

`bin2hex.py` converts a binary CP/M `.COM` file into Intel HEX records. It
assumes the COM binary loads at address `0100h` and writes a `.HEX` file beside
the input by default:

```sh
python3 bin2hex.py MYPROG.COM
```

Copy `MYPROG.HEX` to a CP/M drive, then run `LOAD MYPROG`. CP/M `LOAD` converts
the HEX file back into `MYPROG.COM`; run it with `MYPROG`. An alternate output
path can be supplied as the second argument. `--address` changes the start
address for binaries that are not standard CP/M COM files.
