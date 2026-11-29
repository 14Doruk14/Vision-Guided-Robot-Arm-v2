/*
 * kol.h
 *
 *  Created on: Nov 28, 2026
 *      Author: USER
 */

#ifndef INC_KOL_H_
#define INC_KOL_H_

#include "stm32f4xx_hal.h"

#define EKLEM_SAYISI  4

enum { TABAN = 0, OMUZ = 1, DIRSEK = 2, KISKAC = 3 };

HAL_StatusTypeDef kol_aci_yaz(uint8_t eklem, float aci);

#define ADIM_MS  20      /* rampa adımı = servo periyodu */

HAL_StatusTypeDef kol_baslat(const float ev[EKLEM_SAYISI]);
HAL_StatusTypeDef kol_git(const float hedef[EKLEM_SAYISI], uint16_t sure_ms);

void kol_simdiki(float aci[EKLEM_SAYISI]);
void kol_birak(void);

#endif /* INC_KOL_H_ */
