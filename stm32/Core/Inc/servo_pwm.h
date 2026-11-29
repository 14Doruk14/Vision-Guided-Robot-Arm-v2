/*
 * servo_pwm.h
 *
 *  Created on: Nov 29, 2026
 *      Author: USER
 */

#ifndef SERVO_PWM_H
#define SERVO_PWM_H

#include "stm32f4xx_hal.h"

#define SERVO_KANAL_SAYISI 4
#define SERVO_US_MIN 500      /* 0,5 ms = 0°   */
#define SERVO_US_MAX 2500     /* 2,5 ms = 180° */

HAL_StatusTypeDef servo_baslat(TIM_HandleTypeDef *htim);
HAL_StatusTypeDef servo_yaz(uint8_t kanal, uint16_t us);
void servo_birak(void);
#endif
