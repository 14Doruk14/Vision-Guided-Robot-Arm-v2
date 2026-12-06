"""Robot Kol 2 - Gazebo dünyası üretici: satranç tahtası, küp/silindirler, tepe kamera.
Ölçüler metre. Tahta ve kamera ölçüleri VARSAYIM; evde gerçek düzenekten ölçülecek."""
import math
import os
import sys

KARE = 0.025                 # bir kare kenarı
KARE_SAYISI = 8
TAHTA_X0 = 0.045             # tahtanın kola yakın kenarı (taban yarıçapı kadar ileride)
TAHTA_KALINLIK = 0.003
KAMERA = (TAHTA_X0 + KARE * KARE_SAYISI / 2, 0.0, 0.45)   # tahtanın ortasının 45 cm üstü
KAMERA_GORUS = math.radians(66)                             # Camera Module 3 yatay görüş açısı
NESNELER = [  # (ad, tür, kare sütunu, kare satırı, ölçü)
    ("kup1", "kup", 2, 3, 0.020), ("kup2", "kup", 5, 1, 0.030), ("kup3", "kup", 1, 6, 0.020),
    ("silindir1", "silindir", 4, 5, 0.030), ("silindir2", "silindir", 6, 6, 0.030),
]
RENK = {"siyah": "0.05 0.05 0.05 1", "beyaz": "0.95 0.95 0.95 1",
        "kup": "0.85 0.1 0.1 1", "silindir": "0.1 0.3 0.9 1"}


def malzeme(renk):
    return f"<material><ambient>{RENK[renk]}</ambient><diffuse>{RENK[renk]}</diffuse></material>"


def kare_merkezi(sutun, satir):
    """Karenin (x, y) merkezi: sütun kola doğru değil, yanlara (y); satır ileri (x)."""
    return (TAHTA_X0 + (satir + 0.5) * KARE, (sutun + 0.5 - KARE_SAYISI / 2) * KARE)

def tahta():
    parcalar = []
    for satir in range(KARE_SAYISI):
        for sutun in range(KARE_SAYISI):
            x, y = kare_merkezi(sutun, satir)
            renk = "siyah" if (satir + sutun) % 2 == 0 else "beyaz"
            parcalar.append(f"""
        <visual name="kare_{satir}_{sutun}">
          <pose>{x:.4f} {y:.4f} {TAHTA_KALINLIK / 2} 0 0 0</pose>
          <geometry><box><size>{KARE} {KARE} {TAHTA_KALINLIK}</size></box></geometry>
          {malzeme(renk)}
        </visual>""")
    return f"""
    <model name="tahta">
      <static>true</static>
      <link name="link">{''.join(parcalar)}
      </link>
    </model>"""


def nesne(ad, tur, sutun, satir, olcu):
    x, y = kare_merkezi(sutun, satir)
    if tur == "kup":
        geo = f"<box><size>{olcu} {olcu} {olcu}</size></box>"
    else:
        geo = f"<cylinder><radius>{olcu / 2}</radius><length>{olcu}</length></cylinder>"
    return f"""
    <model name="{ad}">
      <static>true</static>
      <pose>{x:.4f} {y:.4f} {TAHTA_KALINLIK + olcu / 2:.4f} 0 0 0</pose>
      <link name="link">
        <visual name="gorunum"><geometry>{geo}</geometry>{malzeme(tur)}</visual>
        <collision name="carpisma"><geometry>{geo}</geometry></collision>
      </link>
    </model>"""

def kamera():
    x, y, z = KAMERA
    return f"""
    <model name="tepe_kamera">
      <static>true</static>
      <pose>{x:.4f} {y:.4f} {z:.4f} 0 {math.pi / 2:.6f} 0</pose>
      <link name="link">
        <sensor name="kamera" type="camera">
          <camera>
            <horizontal_fov>{KAMERA_GORUS:.4f}</horizontal_fov>
            <image><width>1280</width><height>720</height></image>
            <clip><near>0.05</near><far>5</far></clip>
          </camera>
          <always_on>1</always_on>
          <update_rate>10</update_rate>
          <topic>kamera</topic>
        </sensor>
      </link>
    </model>"""


def dunya(nesneli=True):
    return f"""<?xml version="1.0" ?>
<sdf version="1.8">
  <world name="kol_dunya">
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>
    <light name="gunes" type="directional">
      <pose>0 0 2 0 0 0</pose>
      <direction>-0.3 0.2 -1</direction>
      <diffuse>0.9 0.9 0.9 1</diffuse>
      <cast_shadows>true</cast_shadows>
    </light>
    <model name="masa">
      <static>true</static>
      <link name="link">
        <collision name="carpisma"><geometry><plane><normal>0 0 1</normal><size>2 2</size></plane></geometry></collision>
        <visual name="gorunum"><geometry><plane><normal>0 0 1</normal><size>2 2</size></plane></geometry>
          <material><ambient>0.55 0.4 0.25 1</ambient><diffuse>0.55 0.4 0.25 1</diffuse></material></visual>
      </link>
    </model>{tahta()}{''.join(nesne(*n) for n in NESNELER) if nesneli else ''}{kamera()}
  </world>
</sdf>
"""


if __name__ == "__main__":
    klasor = os.path.dirname(os.path.abspath(__file__))
    for ad, nesneli in (("kol_dunya.sdf", True), ("kol_dunya_bos.sdf", False)):
        yol = os.path.join(klasor, ad)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(dunya(nesneli))
        print(yol, "yazıldı")