"""Adım 11a-4: görev düğümü (simülasyon). Kamera -> tanı -> planla -> kolu RViz'de oynat, nesneyi Gazebo'da taşı."""
import math
import os
import sys
import threading
import time

import rclpy
from cv_bridge import CvBridge
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import Image, JointState

# pi/ klasörü: bu dosyanın gerçek yerinden (kısayolları çözerek) 3 klasör yukarısı RobotKol2
_KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(_KOK, "pi"))
import cv2  # noqa: E402
import gorev  # noqa: E402
from homografi import homografi_bul, kose_bul, tahta_noktalari  # noqa: E402
from tespit import nesneleri_tani  # noqa: E402
from kol_ros.eklem_yayinci import EKLEMLER, eklem_acilari  # noqa: E402

HZ = 20                                          # yayın sıklığı (STM32 rampası da 20 ms adımlı)
ADIM_SURESI = 1.0                                # bir ara noktadan diğerine (s)
EV = [0.0, 90.0, 180.0, gorev.KISKAC_ACIK]       # taban, ust, tahrik, kiskac (model derecesi)

class GorevDugumu(Node):
    def __init__(self):
        super().__init__("gorev_dugumu")
        self.bos_tahta = self.declare_parameter("bos_tahta", os.path.join(_KOK, "goruntuler", "bos_tahta.png")).value
        self.kopru = CvBridge()
        self.goruntu = None
        self.create_subscription(Image, "kamera", self.goruntu_geldi, 1)
        self.aci = list(EV)
        self.yayin = self.create_publisher(JointState, "joint_states", 10)
        self.create_timer(1.0 / HZ, self.tik)
        threading.Thread(target=self.gorev, daemon=True).start()

    def goruntu_geldi(self, msg):
        self.goruntu = self.kopru.imgmsg_to_cv2(msg, desired_encoding="bgr8")

    def tik(self):
        """20 Hz: kolun şu anki açılarını RViz'e yayınla."""
        q = eklem_acilari(*self.aci[:3])
        if q is None:
            return
        m = JointState()
        m.header.stamp = self.get_clock().now().to_msg()
        m.name, m.position = EKLEMLER, q
        self.yayin.publish(m)

    def git(self, hedef):
        """Şu anki açılardan hedefe ADIM_SURESI'nde, smoothstep ile (STM32'deki rampa gibi)."""
        bas, adim = list(self.aci), int(ADIM_SURESI * HZ)
        for i in range(1, adim + 1):
            t = i / adim
            s = t * t * (3 - 2 * t)
            self.aci = [b + (h - b) * s for b, h in zip(bas, hedef)]
            time.sleep(1.0 / HZ)

    def tani(self):
        """Taze bir kamera görüntüsü bekler, içindeki nesneleri tanır."""
        self.goruntu = None
        while self.goruntu is None:
            time.sleep(0.1)
        return nesneleri_tani(self.goruntu, self.H)

    def gorev(self):
        self.H = homografi_bul(kose_bul(cv2.imread(self.bos_tahta)), tahta_noktalari())
        nesneler = sorted(self.tani(), key=lambda n: math.hypot(*n["xy"]))   # tabana en yakın önce
        self.get_logger().info(f"{len(nesneler)} nesne bulundu")
        sira = 0
        for n in nesneler:
            ad = f"{n['renk']} {n['sinif']} ({n['xy'][0]:.0f}, {n['xy'][1]:.0f})"
            plan = gorev.acilara_cevir(gorev.ara_noktalar(n))
            if plan is None:
                self.get_logger().warn(f"ULAŞILAMAZ: {ad}")
                continue
            sira += 1
            self.get_logger().info(f"{sira}. {ad} -> {n['sinif']} kutusu")
            for adim, hedef in plan:
                self.git(list(hedef))
        self.git(EV)
        self.get_logger().info(f"BİTTİ: {sira} nesne tamamlandı")


def main():
    rclpy.init()
    dugum = GorevDugumu()
    try:
        rclpy.spin(dugum)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        dugum.destroy_node()
        rclpy.try_shutdown()
