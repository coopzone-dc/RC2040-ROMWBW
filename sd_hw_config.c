/* SD card hardware configuration for RC2040-ROMWBW.
 * The wiring is SPI0: MISO=GPIO16, CS=GPIO17, SCK=GPIO18, MOSI=GPIO19.
 * The SD driver owns initialization of the SPI peripheral and GPIO pins.
 */
#include "hw_config.h"

#ifndef SD_CLK_FAST_MHZ
#define SD_CLK_FAST_MHZ 25
#endif

static spi_t sd_spi = {
    .hw_inst = spi0,
    .miso_gpio = 16,
    .mosi_gpio = 19,
    .sck_gpio = 18,
    .baud_rate = SD_CLK_FAST_MHZ * 1000u * 1000u,
};

static sd_spi_if_t sd_spi_if = {
    .spi = &sd_spi,
    .ss_gpio = 17,
};

static sd_card_t sd_card = {
    .type = SD_IF_SPI,
    .spi_if_p = &sd_spi_if,
};

size_t sd_get_num(void) {
    return 1;
}

sd_card_t *sd_get_by_num(size_t num) {
    return (num == 0) ? &sd_card : NULL;
}
