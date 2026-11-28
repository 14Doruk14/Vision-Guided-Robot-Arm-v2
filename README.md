# Robot Arm 2

A camera-guided robot arm that finds cubes and cylinders on a chessboard, classifies them, and sorts them into separate boxes.
This is a clean, from-scratch rewrite of the project, built step by step.

```
Camera ──► Raspberry Pi 5 (Python) ──UART──► STM32F407 (C) ──I2C──► PCA9685 ──► 4 servos
           vision, kinematics,            commands, limits,
           task planning                  smooth motion
```

## Hardware
- STM32F407G-DISC1 (STM32CubeIDE, HAL, C)
- PCA9685 16-channel PWM driver (I2C, 0x40, 50 Hz)
- EEZYbotARM MK1-style parallel-link arm, 4 × SG90 servos, 5 V 5 A servo supply
- Raspberry Pi 5 + Camera Module 3

## Layout
- `stm32/` – STM32CubeIDE project
  - `Core/Src/pca9685.c` – PCA9685 driver (init, channel write, error checks)
  - `Core/Src/kol.c` – joint layer: degrees → pulse, joint limits, synchronized smoothstep ramp
- `pi/` – Raspberry Pi side (coming)
- `YOL_HARITASI.md` – roadmap and progress (Turkish)
- `kol_eklemleri.png` – which servo moves which part of the arm

## Status
- [x] Step 1: single servo over I2C
- [x] Step 2: four servos, joint limits, smooth synchronized motion
- [ ] Step 3: UART commands between Pi and STM32
- [ ] Steps 4–13: keyboard control, kinematics, calibration, IK, camera, detection, task, ROS 2, RL
