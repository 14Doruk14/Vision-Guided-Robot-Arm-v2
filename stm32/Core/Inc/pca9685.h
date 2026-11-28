/*
 * pca9685.h
 *
 *  Created on: Nov 28, 2026
 *      Author: USER
 */

#ifndef INC_PCA9685_H_
#define INC_PCA9685_H_

#include "stm32f4xx_hal.h"

HAL_StatusTypeDef pca_baslat(I2C_HandleTypeDef *hi2c);
HAL_StatusTypeDef pca_kanal_yaz(uint8_t kanal, uint16_t on, uint16_t off);

#endif /* INC_PCA9685_H_ */
