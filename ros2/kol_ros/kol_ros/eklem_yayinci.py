import math
import os
import sys
import rclpy
from rcl_interfaces.msg import FloatingPointRange, ParameterDescriptor
from rclpy.signals import SignalHandlerOptions
from rclpy.node import Node
from sensor_msgs.msg import JointState

# kinematik.py RobotKol2/pi'de: bu dosyanın gerçek yerinden (kısayolları çözerek) 3 klasör yukarı, sonra pi
_BURASI = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(_BURASI, "..", "..", "..", "pi")))
import kinematik as k  # noqa: E402

EKLEMLER = ["taban_eklem", "ust_kol_eklem", "tahrik_kolu_eklem", "tahrik_cubugu_eklem",
            "on_kol_eklem", "pasif_cubuk_eklem", "ucgen_eklem", "ust_cubuk_eklem", "tabla_eklem"]


def _yon(a, b):
    """a'dan b'ye giden çizginin yataydan açısı (radyan)."""
    return math.atan2(b[1] - a[1], b[0] - a[0])


def eklem_acilari(taban_deg, ust_deg, tahrik_deg):
    """3 servo açısından URDF'teki 9 eklemin açıları (radyan, EKLEMLER sırasıyla); kol kurulamıyorsa None."""
    p = k.ileri(ust_deg, tahrik_deg)
    if p is None:
        return None
    u, t = math.radians(ust_deg), math.radians(tahrik_deg)
    a57, a53 = _yon(p[5], p[7]), _yon(p[5], p[3])
    return [math.radians(taban_deg), u, t,
            _yon(p["V"], p["R"]) - t,
            a57 - u,
            _yon(p[2], p[3]),
            a53 - u,
            _yon(p[4], p[6]) - a53,
            _yon(p[7], p[6]) - a57]


class EklemYayinci(Node):
    def __init__(self):
        super().__init__("eklem_yayinci")
        self._aci_parametresi("taban", 0.0, k.TABAN_ARALIK)
        self._aci_parametresi("ust", 90.0, k.UST_ARALIK)
        self._aci_parametresi("tahrik", 180.0, k.TAHRIK_ARALIK)
        self.yayin = self.create_publisher(JointState, "joint_states", 10)
        self.create_timer(0.05, self.yayinla)

    def _aci_parametresi(self, ad, baslangic, aralik):
        """Derece cinsinden açı parametresi; aralığı olduğu için rqt'de kaydırıcı olarak görünür."""
        sinir = FloatingPointRange(from_value=aralik[0], to_value=aralik[1], step=0.0)
        self.declare_parameter(ad, baslangic, ParameterDescriptor(floating_point_range=[sinir]))
        
    def yayinla(self):
        aci = [self.get_parameter(ad).value for ad in ("taban", "ust", "tahrik")]
        q = eklem_acilari(*aci)
        if q is None:
            self.get_logger().warn(f"kol bu açılarda kurulamıyor: {aci}", throttle_duration_sec=2.0)
            return
        m = JointState()
        m.header.stamp = self.get_clock().now().to_msg()
        m.name = EKLEMLER
        m.position = q
        self.yayin.publish(m)

def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    try:
        rclpy.spin(EklemYayinci())
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()