/*
 * pca9685.c
 *
 *  Created on: Nov 28, 2026
 *      Author: USER
 */

#include "pca9685.h"

#define PCA_ADRES     (0x40 << 1)
#define PCA_MODE1     0x00
#define PCA_PRESCALE  0xFE

static I2C_HandleTypeDef *pca_i2c;

static HAL_StatusTypeDef pca_yaz(uint8_t reg, uint8_t deger)
{
  uint8_t veri[2] = { reg, deger };
  return HAL_I2C_Master_Transmit(pca_i2c, PCA_ADRES, veri, 2, 10);
}

HAL_StatusTypeDef pca_baslat(I2C_HandleTypeDef *hi2c)
{
  HAL_StatusTypeDef durum;
  uint8_t okunan = 0;

  pca_i2c = hi2c;                              /* hattı hatırla */

  durum = pca_yaz(PCA_MODE1, 0x10);            /* uyu */
  if (durum != HAL_OK) return durum;
  durum = pca_yaz(PCA_PRESCALE, 121);          /* 50 Hz */
  if (durum != HAL_OK) return durum;
  durum = pca_yaz(PCA_MODE1, 0x20);            /* uyan, AI açık */
  if (durum != HAL_OK) return durum;
  HAL_Delay(1);

  durum = HAL_I2C_Mem_Read(pca_i2c, PCA_ADRES, PCA_PRESCALE,
                           I2C_MEMADD_SIZE_8BIT, &okunan, 1, 10);
  if (durum != HAL_OK) return durum;
  if (okunan != 121) return HAL_ERROR;         /* cevap var ama yanlış */

  return HAL_OK;
}

HAL_StatusTypeDef pca_kanal_yaz(uint8_t kanal, uint16_t on, uint16_t off)
{
  uint8_t veri[5];

  if (kanal > 15 || on > 4095 || off > 4095) return HAL_ERROR;

  veri[0] = 0x06 + 4 * kanal;                  /* kanalın ON_L register'ı */
  veri[1] = on & 0xFF;
  veri[2] = on >> 8;
  veri[3] = off & 0xFF;
  veri[4] = off >> 8;
  return HAL_I2C_Master_Transmit(pca_i2c, PCA_ADRES, veri, 5, 10);
}
