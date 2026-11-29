/*
 * servo_pwm.c
 *
 *  Created on: Nov 29, 2026
 *      Author: USER
 */
#include "servo_pwm.h"

static TIM_HandleTypeDef *servo_tim = NULL;

static const uint32_t KANALLAR[SERVO_KANAL_SAYISI] = {
  TIM_CHANNEL_1, TIM_CHANNEL_2, TIM_CHANNEL_3, TIM_CHANNEL_4
};

HAL_StatusTypeDef servo_baslat(TIM_HandleTypeDef *htim)
{
  if (htim == NULL) return HAL_ERROR;
  servo_tim = htim;

  for (uint8_t i = 0; i < SERVO_KANAL_SAYISI; i++) {
    __HAL_TIM_SET_COMPARE(servo_tim, KANALLAR[i], 0);   /* darbe yok: servo gevşek */
    if (HAL_TIM_PWM_Start(servo_tim, KANALLAR[i]) != HAL_OK) return HAL_ERROR;
  }
  return HAL_OK;
}


HAL_StatusTypeDef servo_yaz(uint8_t kanal, uint16_t us)
{
  if (servo_tim == NULL) return HAL_ERROR;                 /* baslat çağrılmadı */
  if (kanal >= SERVO_KANAL_SAYISI) return HAL_ERROR;       /* 0–3 dışı */
  if (us < SERVO_US_MIN || us > SERVO_US_MAX) return HAL_ERROR;

  __HAL_TIM_SET_COMPARE(servo_tim, KANALLAR[kanal], us);
  return HAL_OK;
}

void servo_birak(void)
{
  if (servo_tim == NULL) return;
  for (uint8_t i = 0; i < SERVO_KANAL_SAYISI; i++)
    __HAL_TIM_SET_COMPARE(servo_tim, KANALLAR[i], 0);   /* darbe yok: servo gevşer */
}
