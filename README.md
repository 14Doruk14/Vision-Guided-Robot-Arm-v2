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
- `pi/` – Raspberry Pi / PC side (Python)
  - `kinematik.py` – arm geometry, forward kinematics (`ileri`), gripper point (`tutma_noktasi`), inverse kinematics (`ters`). Pure functions: numbers in, numbers out
  - `adim5_cizim.py` – interactive drawing of the arm with two sliders
  - `adim5_harita.py` – map of valid joint-angle pairs and the gripper's reachable area
- `YOL_HARITASI.md` – roadmap and progress (Turkish)
- `kol_eklemleri.png` – which servo moves which part of the arm

## Status
- [x] Step 1: single servo over I2C
- [x] Step 2: four servos, joint limits, smooth synchronized motion
- [ ] Step 3: UART commands between Pi and STM32
- [x] Step 4a (tested against the fake STM32): `pi/adim4_klavye.py` is a terminal (curses) tool for driving the arm joint by joint during calibration. Q/A, W/S, E/D, R/F move base, shoulder, elbow and gripper by 1° or 5° (keys 1/5), each key press becoming a 200 ms smooth `M` command; targets are clamped to the joint limits on the Pi side as well as on the STM32, H sends the arm home and X releases the servos. It starts from the arm's current angles (`S`) so the first key press never makes it jump, and discards key-repeat events queued during a move (`curses.flushinp`) so the arm stops as soon as the key is released. Next to the servo angles it shows the model angles from `servo_esleme.py` and the predicted gripper point M (x, y, z), which is what steps 6a and 7c will compare against measurements.
  ```bash
  python3 pi/adim4_klavye.py                     # real arm on /dev/ttyAMA0
  python3 pi/adim4_klavye.py /tmp/sahte_stm32    # with pi/sahte_stm32.py running
  ```
- [x] Step 5: forward kinematics. The drive linkage (35/80/35/80 mm) is a parallelogram, so the forearm stays parallel to the short drive crank; the passive chain that levels the gripper is solved with circle intersections. 86 % of the scanned angle pairs are assemblable; the only limit is the upper arm beyond 133°.
- [x] Step 7a: planar inverse kinematics. Closed-form two-link solution as the first guess, then Newton iterations with a numerical Jacobian (about 3 iterations, 0.01 mm). Round trip succeeds for 2999 of 3000 random poses.
- [x] Step 7b: 3D inverse kinematics. Base angle = atan2(y, x), then the planar solver at distance √(x²+y²). Round trip 2000/2000.
- [x] Step 12b (part): ROS 2 package `ros2/kol_ros`. URDF (xacro) of the arm with the closed loops cut at points 3, R and 6; the `eklem_yayinci` node turns 3 servo angles into all 9 joint angles with `ileri()`, so RViz shows the passive chain correctly (gripper tip TF matches the kinematics within 0.03 mm). One launch opens RViz and rqt sliders limited to the model's angle ranges:
  ```bash
  ros2 launch kol_ros kol_rviz.launch.py
  ```
- [x] Step 3d / 12a (simulated): `pi/kol_seri.py` talks to the STM32 over UART (`Kol.git`, `durum`, `eve`, `birak`, errors as `KolHatasi`); `pi/sahte_stm32.py` emulates the board on a Linux pty with the same commands, limits and timing. ROS 2 node `kol_surucu` takes `/kol/hedef` (model angles), converts them with `pi/servo_esleme.py` (assumed mapping until calibration), sends them from a worker thread and publishes `/joint_states` during the move by reproducing the STM32's smoothstep ramp. Tested end to end with the fake board:
  ```bash
  ros2 launch kol_ros kol_surucu.launch.py            # fake STM32
  ros2 launch kol_ros kol_surucu.launch.py sahte:=false port:=/dev/ttyAMA0   # real arm
  ros2 topic pub --once /kol/hedef std_msgs/msg/Float64MultiArray "{data: [40.0, 70.0, 160.0, 50.0]}"
  ```
- [x] Gazebo scene (`ros2/kol_ros/worlds`): `dunya_olustur.py` generates an 8×8 chessboard (25 mm squares, assumed until the real board is chosen), red cubes, blue cylinders and a top camera matching the Raspberry Pi Camera Module 3 (66° HFOV, 1280×720), plus the same world without objects. The launch starts Gazebo directly with `gz sim` and bridges `/kamera` to ROS; `goruntu_kaydet` saves one frame to PNG:
  ```bash
  ros2 launch kol_ros kol_gazebo.launch.py                                  # with objects
  ros2 launch kol_ros kol_gazebo.launch.py dunya:=kol_dunya_bos.sdf arayuz:=false
  ros2 run kol_ros goruntu_kaydet --ros-args -p dosya:=bos_tahta.png
  ```
- [x] Step 9a (simulated): `pi/homografi.py` `kose_bul()` finds the inner chessboard corners on the empty board (`findChessboardCorners` + `cornerSubPix`). On the Gazebo image all 49 corners are found; neighbouring corners are 55.07 px apart (54.98–55.23), i.e. 0.454 mm per pixel. With objects on the board the corners are hidden, so calibration is done with the table empty. `python pi/adim9_kose.py goruntuler/bos_tahta.png` draws them.
- [x] Step 9b (simulated): pixel ↔ board mm homography. `tahta_noktalari()` gives each inner corner's board position in the same order as `kose_bul()`, `homografi_bul()` fits the 3×3 matrix with `findHomography` (49 points, least squares), `piksel_mm()` / `mm_piksel()` convert in both directions. Corner round-trip error: 0.032 mm mean, 0.050 mm max. Check: the known positions of the 5 objects, mapped back to pixels, land on their bases in the Gazebo image (`python pi/adim9_homografi.py` → `goruntuler/homografi_kontrol.png`). The homography is only valid on the board plane (z = 0): object tops are closer to the camera and appear shifted away from the image centre, which step 10 has to correct.
- [x] Step 10a (simulated): `pi/tespit.py` `nesne_maskesi()` separates objects from the board by HSV saturation (S > 100): the black/white board and shadows are ~0, the table ~77, coloured objects 160+. The mask does not depend on the hue, so shape and colour are classified separately later (a red cylinder is still a cylinder). Opening then closing with a 5×5 elliptical kernel removes speckle noise and fills small holes; the elliptical kernel affects shapes the same way at any rotation. Empty board: 0 blobs, board with objects: 5 blobs (`python pi/adim10_maske.py`).
- [x] Step 10b (simulated): object positions in board mm. `nesneleri_bul()` takes each blob's outer contour (`findContours`) and its area and centroid from image moments (m00, m10/m00, m01/m00); blobs under 300 px² are ignored. Mapped through the homography, the raw centroids are 1.3–4.0 mm off, because the camera sees the objects' tops 20–30 mm above the board. `yukseklik_duzelt()` corrects for this with similar triangles: p = K + (xy − K)·(H_c − h)/H_c, where K is the point on the board directly below the camera and H_c = 447 mm its height, which brings the error down to 0.6–2.2 mm. The rest comes from the visible side faces pulling the centroid towards the camera, so `ust_yuz_merkezi()` uses only the bright top face (pixels inside the contour with V > 180): **0.01–0.08 mm** for all 5 objects (`python pi/adim10_nesneler.py` prints raw / corrected / top-face errors and writes `goruntuler/nesneler.png`). The brightness threshold is tuned to the Gazebo lighting and will be re-tuned on the real camera; the object height h will come from classification (10c).
- [x] Step 10c (simulated): shape, colour and height from the image alone. `sinifla()` measures how much of its minimum-area bounding rectangle the top face fills: ~1.00 for a square, π/4 ≈ 0.785 for a circle (threshold 0.89). Because the rectangle rotates with the object, this is rotation-invariant (a square drawn at 0°/30°/45° gives 1.000/0.973/0.988), unlike the circularity 4πA/P², which drops to 0.680 for a rotated square because of the pixel staircase on its perimeter. `renk_adi()` takes the median hue of the top face (median, not mean: red sits at both ends of the hue circle, and the mean of 1 and 178 would be green). `yukseklik_tahmini()` recovers the height from the apparent top-face size: a top at height h looks larger by H_c/(H_c − h), and since our objects are as tall as they are wide, h = H_c·s/(H_c + s); this removes the last hand-entered value. A harder test world (`kol_dunya_10c.sdf`: a red cylinder, a blue cube and a cube rotated by 30° added) gives 8/8 correct shape + colour, heights within ~0.5 mm and positions within 0.12 mm (`python pi/adim10_siniflandir.py` → `goruntuler/siniflandirma.png`). Touching objects would merge into one blob; thresholds will be re-tuned on the real camera.
- [x] Step 11a (simulated): the full sorting task runs in ROS 2 with one command. `nesneleri_tani()` returns shape, colour, height and position for every object; `gorev.py` turns an object into six waypoints (above, down, close, lift, over its tray, release) and converts them with the 3D IK, all or nothing, so an object with any unreachable waypoint is skipped rather than half-picked. `kol_ros/gorev_dugumu.py` runs the task in a worker thread while the ROS executor keeps receiving camera frames and publishing `/joint_states` at 20 Hz; moves between waypoints use the same smoothstep ramp as the STM32 firmware. The arm is shown in RViz; the Gazebo objects are carried with the `set_pose` service (while gripped, an object is placed at the forward-kinematics gripper point every tick, on release it goes to the next free slot of its tray). At the end the camera looks again and counts what is still on the board. In `kol_dunya_10c.sdf` the result is 4 objects in the correct trays (the red cylinder goes to the cylinder tray despite its colour) and 4 left on the board, all of them beyond the arm's reach (r > ~150 mm).
  ```bash
  ros2 launch kol_ros kol_gorev.launch.py      # Gazebo + camera + RViz + task
  ```
- [x] Step 13a (reinforcement learning, pulled forward): `rl/kol_ortam.py` is a Gymnasium environment built on our own forward kinematics (no physics). Action: change of the three joint angles, at most 3° per step; observation: normalised angles, target and target−gripper vector (9 values). Reward: distance gained / 10, −0.01 per step, −1 for an unassemblable pose (the arm stays put), +10 within 3 mm; episodes are cut at 200 steps. `check_env` passes. Baseline `python rl/adim13_rastgele.py` (random agent, seeds 0–99): 0/100 successes, mean final distance 156.6 mm, mean return −1.87. Next: PPO training (13b) on the same 100 seeds.
- [ ] Next (simulation first, while away from the hardware): URDF + RViz, driver node with a fake STM32, Gazebo scene with chessboard and camera, detection, full pick-and-place in simulation; then calibration and tests on the real arm
