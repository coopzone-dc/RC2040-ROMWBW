# CP/M LED counter

`LEDCOUNT.Z80` is a Z80 program for CP/M on this RC2040-ROMWBW build. It
outputs the values 0 through 15 to the four-bit LED latch, then repeats with a
visible pause between values.

Build it with `z80asm`:

```sh
z80asm -o LEDCOUNT.COM LEDCOUNT.Z80
```

Copy `LEDCOUNT.COM` to a CP/M drive and run `LEDCOUNT`. It writes directly to
the LED latch at I/O port `30h`. Its nested software delay is approximate and
depends on emulation speed; increase the initial value loaded into `D` in
`LEDCOUNT.Z80` if you want a longer pause. If the latch port changes in the
firmware, update `LED_PORT` to match.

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
