import queue
import threading
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray

from kol_ros.eklem_yayinci import EKLEMLER, eklem_acilari   # bu import pi/ klasörünü de yola ekler
from kol_seri import Kol, KolHatasi                          # noqa: E402 (pi/)
from servo_esleme import modelden_servoya, servodan_modele   # noqa: E402 (pi/)


class KolSurucu(Node):
    def __init__(self):
        super().__init__("kol_surucu")
        port = self.declare_parameter("port", "/dev/ttyAMA0").value
        self.sure_ms = self.declare_parameter("sure_ms", 1000).value
        self.kol = Kol(port)
        self.model = servodan_modele(self.kol.durum())   # kol şu an nerede (model açısı)
        self.hareket = None                              # (başlangıç, hedef, t0, süre) ya da None
        self.kuyruk = queue.Queue()
        threading.Thread(target=self.calisan, daemon=True).start()
        self.create_subscription(Float64MultiArray, "kol/hedef", self.hedef_geldi, 10)
        self.yayin = self.create_publisher(JointState, "joint_states", 10)
        self.create_timer(0.05, self.yayinla)
        self.get_logger().info(f"{port} bağlı, kol: {[round(a, 1) for a in self.model]}")

    def hedef_geldi(self, msg):
        """/kol/hedef: [taban, ust, tahrik, kiskac] model derecesi."""
        if len(msg.data) != 4:
            self.get_logger().warn(f"4 açı bekleniyordu, {len(msg.data)} geldi")
            return
        self.kuyruk.put(list(msg.data))

    def calisan(self):
        """Ayrı iş parçacığı: kuyruktaki hedefleri sırayla STM32'ye gönderir (git() hareket bitene kadar bekler)."""
        while True:
            hedef = self.kuyruk.get()
            if eklem_acilari(*hedef[:3]) is None:
                self.get_logger().warn(f"kol bu açılarda kurulamıyor: {hedef}")
                continue
            self.hareket = (list(self.model), hedef, time.monotonic(), self.sure_ms / 1000)
            try:
                self.kol.git(modelden_servoya(hedef), self.sure_ms)
                self.model = hedef
            except KolHatasi as hata:
                self.get_logger().error(str(hata))
                self.model = servodan_modele(self.kol.durum())
            self.hareket = None

    def anlik(self):
        """Şu anki model açıları: hareket sürüyorsa STM32'nin rampasını (smoothstep) taklit ederek tahmin."""
        h = self.hareket
        if h is None:
            return self.model
        bas, hedef, t0, sure = h
        t = min(1.0, (time.monotonic() - t0) / sure)
        s = t * t * (3 - 2 * t)
        return [b + (son - b) * s for b, son in zip(bas, hedef)]

    def yayinla(self):
        q = eklem_acilari(*self.anlik()[:3])
        if q is None:
            return
        m = JointState()
        m.header.stamp = self.get_clock().now().to_msg()
        m.name = EKLEMLER
        m.position = q
        self.yayin.publish(m)

def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        dugum = KolSurucu()
    except (OSError, KolHatasi) as hata:
        print("kol_surucu: kola bağlanılamadı:", hata)
        rclpy.try_shutdown()
        return
    try:
        rclpy.spin(dugum)
    except KeyboardInterrupt:
        pass
    finally:
        dugum.kol.kapat()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()