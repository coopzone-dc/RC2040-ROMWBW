#ifndef RC2040_SD_HW_CONFIG_H
#define RC2040_SD_HW_CONFIG_H

#include <stdint.h>

/* Set the SD SPI clock in MHz and return the actual clock in Hz, or 0 when
 * the requested value is outside the supported 1-50 MHz range. */
uint32_t sd_set_clock_mhz(uint32_t mhz);

#endif
