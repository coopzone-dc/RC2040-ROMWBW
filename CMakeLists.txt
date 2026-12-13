
# Select your processor. or use the command line 

# cmake -DPICO_PLATFORM=rp2040 ..
# or
# cmake -DPICO_PLATFORM=rp2040 ..

#  set(PICO_PLATFORM rp2350)
#  set(PICO_PLATFORM rp2040)

string(APPEND CMAKE_EXE_LINKER_FLAGS "-Wl,--print-memory-usage")

  cmake_minimum_required(VERSION 3.13)

  include(pico_sdk_import.cmake)

  project(RomWBW C CXX ASM)
  set(CMAKE_C_STANDARD 11)
  set(CMAKE_CXX_STANDARD 17)

  pico_sdk_init()

  add_subdirectory(lib/no-OS-FatFS-SD-SDIO-SPI-RPi-Pico/src build_sd_fatfs)

  add_subdirectory(libz80)
  link_directories(libz80)

  add_subdirectory(display)

  add_executable(RomWBW
	RomWBW.c 
	 sd_hw_config.c
        ide.c 
        z80dis.c 
        acia.c
        dictionary.c
	iniparser.c

   #cpm tools
        cpmfs.c
        device_sdfs.c
        cpmcp.c
        cpmls.c
   #encoding
        base64endecode.c

   #FFS
        serialfile.c

  )

  # Preserve this project's FatFs options (including relative paths) while using
  # the FatFs R0.15 source bundled with the SDIO/SPI driver.
  target_include_directories(RomWBW BEFORE PRIVATE ${CMAKE_CURRENT_LIST_DIR}/fatfs_config)

  # neopixel
  pico_generate_pio_header(RomWBW  ${CMAKE_CURRENT_LIST_DIR}/ws2812.pio)

  # Add the standard library and FatFS/SPI to the build
  target_link_libraries(RomWBW 
    pico_multicore
    hardware_gpio 
    hardware_pwm
    hardware_vreg
    pico_stdlib
    hardware_pio 
    hardware_dma 
    hardware_irq
    hardware_flash
    hardware_spi
    no-OS-FatFS-SD-SDIO-SPI-RPi-Pico
    libz80
    display	
  )

  pico_enable_stdio_usb(RomWBW 1)
#  pico_enable_stdio_uart(RomWBW 1)

  pico_add_extra_outputs(RomWBW)

# reset on baudreate change
  add_compile_definitions(PICO_STDIO_USB_ENABLE_RESET_VIA_BAUD_RATE=1)

# bootloader on double reset.
  add_compile_definitions(PICO_STDIO_USB_ENABLE_RESET_VIA_VENDOR_INTERFACE=0)

# SD card SPI clock in MHz, used after the card is initialised.
# Default 25MHz (the normal SPI mode limit). Override with e.g. cmake -DSD_CLK_FAST=12 ..
  set(SD_CLK_FAST 25 CACHE STRING "SD card SPI clock in MHz after initialisation")
  if(NOT SD_CLK_FAST MATCHES "^[0-9]+$")
    message(FATAL_ERROR "SD_CLK_FAST must be a whole number of MHz, got '${SD_CLK_FAST}'")
  endif()
  add_compile_definitions(SD_CLK_FAST_MHZ=${SD_CLK_FAST})

