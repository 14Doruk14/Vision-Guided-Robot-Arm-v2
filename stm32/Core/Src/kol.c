/*
 * kol.c
 *
 *  Created on: Nov 28, 2026
 *      Author: USER
 */

#include "kol.h"
#include "servo_pwm.h"

#define DARBE_0     500      /* 0°   = 0,5 ms */
#define DARBE_180   2500     /* 180° = 2,5 ms */

/*                                    TABAN   OMUZ  DIRSEK  KISKAC */
static const float ACI_MIN[EKLEM_SAYISI] = {   5.0f,  50.0f,  55.0f,  25.0f };
static const float ACI_MAX[EKLEM_SAYISI] = { 175.0f, 145.0f, 110.0f,  85.0f };

static const uint8_t KANAL[EKLEM_SAYISI] = { 0, 1, 2, 3 };   /* eklem → TIM1 kanalı (CH1..CH4) */
static float simdiki[EKLEM_SAYISI];      /* son gönderilen açılar = kolun yeri */
static uint8_t baslatildi = 0;           /* kol_baslat çağrıldı mı? */

static int aci_gecerli(uint8_t eklem, float aci)
{
  return (aci >= ACI_MIN[eklem] && aci <= ACI_MAX[eklem]);
}

HAL_StatusTypeDef kol_aci_yaz(uint8_t eklem, float aci)
{
  uint16_t darbe;
  HAL_StatusTypeDef durum;

  if (eklem >= EKLEM_SAYISI) return HAL_ERROR;
  if (!aci_gecerli(eklem, aci)) return HAL_ERROR;

  darbe = (uint16_t)(DARBE_0 + aci * (DARBE_180 - DARBE_0) / 180.0f + 0.5f);
  durum = servo_yaz(KANAL[eklem], darbe);
  if (durum == HAL_OK) simdiki[eklem] = aci;     /* gerçekten gönderildiyse hatırla */
  return durum;
}

HAL_StatusTypeDef kol_baslat(const float ev[EKLEM_SAYISI])
{
  HAL_StatusTypeDef durum;

  for (uint8_t i = 0; i < EKLEM_SAYISI; i++)     /* 1) önce hepsini kontrol et */
    if (!aci_gecerli(i, ev[i])) return HAL_ERROR;

  for (uint8_t i = 0; i < EKLEM_SAYISI; i++) {   /* 2) sonra hepsini gönder */
    durum = kol_aci_yaz(i, ev[i]);
    if (durum != HAL_OK) return durum;
  }
  baslatildi = 1;
  return HAL_OK;
}

HAL_StatusTypeDef kol_git(const float hedef[EKLEM_SAYISI], uint16_t sure_ms)
{
  float bas[EKLEM_SAYISI];
  uint16_t adim_sayisi = sure_ms / ADIM_MS;
  HAL_StatusTypeDef durum;

  if (!baslatildi) return HAL_ERROR;
  for (uint8_t i = 0; i < EKLEM_SAYISI; i++)
    if (!aci_gecerli(i, hedef[i])) return HAL_ERROR;

  if (adim_sayisi == 0) adim_sayisi = 1;
  for (uint8_t i = 0; i < EKLEM_SAYISI; i++) bas[i] = simdiki[i];

  for (uint16_t k = 1; k <= adim_sayisi; k++) {
    float t = (float)k / adim_sayisi;               /* zaman: 0 → 1 */
    float s = t * t * (3.0f - 2.0f * t);            /* smoothstep: 3t² − 2t³ */
    for (uint8_t i = 0; i < EKLEM_SAYISI; i++) {
      float a = (k == adim_sayisi) ? hedef[i] : bas[i] + (hedef[i] - bas[i]) * s;
      durum = kol_aci_yaz(i, a);
      if (durum != HAL_OK) return durum;
    }
    HAL_Delay(ADIM_MS);
  }
  return HAL_OK;
}

void kol_simdiki(float aci[EKLEM_SAYISI])
{
  for (uint8_t i = 0; i < EKLEM_SAYISI; i++)
    aci[i] = simdiki[i];
}

void kol_birak(void)
{
  servo_birak();
}
