# RC2040-ROMWBW code to allow ROMWBW to run on a PI PiPico Or PIPico2

This is one of four projects for the pico, RunCPM, RC2040 and Apple1 are the others, sof far. They all use the same PCB so you can switch between them by just uploading the .uf2 file for the one you want.

The root SD-CARD refers to a folder called /romwbw/, this so all the four projects can keep there files on one SD-Card.

## ROMWBW
Romwbw is a monitor and collection of Z80 programs and CPM/80 programs. ROMWBW allows a wide range of Z80 machines and peripherals to work with CPM80, Forth, Basic and other programs. 
It is open source and available here https://github.com/wwarthen/RomWBW/tree/master 

It is completly separate from this project (apart from the config file(s) in compiling-ROMWBW) as this project is only aim is to create an environment on a Pi Pico that will allow ROMWBW to run. 

## RC2040-ROMWBW Pico Z80 & IDE emulator
The aim is Wherever possible it will be compatible with and RC2040 PCB http://extkits.co.uk/rc2040 (Works much better with the RomWBW kit)
But as ROMWBW doesn't have the ability to start at different ROM positions the three Address select lines on the RC2040 are currently redundent.

The other issue is that ROMWBW uses bank switching to page in blocks of 16k pages. Normally using 512K or RAM and 512K of ROM. This poses a problem in a micro that has a maximum of 264K of memory. 

The ROM has been moved into flash, this is done at startup and the whole of the rom image is copied from SD before the emulation is started. 
The RAM is more of a challenge. By Turning off ROMWBW's RAM disks we can just fit this into a Pico(1)'s ram. This gives 160K in the first 10 ram banks for the emulation.

The image is created from ROMWBW's source and the config used RCZ80_std_picoXXX.asm is in the Compiling-custom-ROMWBW directory
more information about the process nd versions for RC2040, Pico, Pico2(2) and RomWBW kits (FP) are there.

![Screenshot 2024-11-23 212939](https://github.com/user-attachments/assets/90fe8368-67ae-4220-b8b3-bf5141625553)

## Documentation
- [User guide](docs/USER-GUIDE.md) - SD card layout, `rc2040.ini` options, console selection, buttons, memory banking, ports, sound, display, file transfer and troubleshooting
- [Building](docs/BUILDING.md) - build options for the Pico and Pico 2

## Quick start
Copy the romwbw directory from the sd-card directory to the root of an SD card (extracting the zip), so the files end up in /romwbw on the card
Build the UF2 for your chip as described in [docs/BUILDING.md](docs/BUILDING.md) and flash the pico with it.

**Note:** this version uses GPIO16 to GPIO19 for the SD card (SPI0: MISO 16, CS 17, SCK 18, MOSI 19) and reads all its files from the `/romwbw` directory on the card. The 8-bit port bits that used GPIO16 to GPIO19 have moved to GPIO2 to GPIO5. UF2 files built from earlier versions use different pins and the root of the card, so they are not compatible with this layout.


## Serial SIO A/B
Serial ports can be changed from ROMWBW boot if using SIO 
SIO A is mapped to the default (either USB or UART)
SIO B is mapped to the other serial port.

## Notes
Inreased bank RAM so, With the latest ROMWBW. CP/M 3 and ZPM3 will now work.

There is a new RC2040.ini file ROM and disk images for ROMWBW in the sd-card directory.

## Originl project and credit to

More information regarding the CPMIDE.id file can be found here https://github.com/ExtremeElectronics/Pico-SD--IDE-interface--for-Rc2014/tree/main/ID-File-Structure including programs to read/edit the important bits.

## Credits
Thanks to:-
Extreme Electronic
EtchedPixels https://github.com/EtchedPixels Linux based Z80 emulation which the origional code was taken from.
Wayne Warthen https://github.com/wwarthen  for ROMWBW
Also
Grant Searle, Mitch Lalovic and Spencer Owen(RC2014)



