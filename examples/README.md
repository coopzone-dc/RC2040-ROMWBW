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
