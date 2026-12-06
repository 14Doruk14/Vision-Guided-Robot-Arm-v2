import cv2
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from sensor_msgs.msg import Image


class GoruntuKaydet(Node):
    """/kamera'dan BİR görüntü alır, dosyaya yazar ve kapanır."""
    def __init__(self):
        super().__init__("goruntu_kaydet")
        self.dosya = self.declare_parameter("dosya", "kamera.png").value
        self.kopru = CvBridge()
        self.bitti = False
        self.create_subscription(Image, "kamera", self.geldi, 1)

    def geldi(self, msg):
        if self.bitti:
            return
        resim = self.kopru.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        cv2.imwrite(self.dosya, resim)
        self.get_logger().info(f"{msg.width}x{msg.height} görüntü -> {self.dosya}")
        self.bitti = True


def main():
    rclpy.init()
    dugum = GoruntuKaydet()
    while rclpy.ok() and not dugum.bitti:
        rclpy.spin_once(dugum, timeout_sec=0.5)
    dugum.destroy_node()
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()