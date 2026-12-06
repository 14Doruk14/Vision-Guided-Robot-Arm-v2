"""Servo açısı (STM32, 0-180°) <-> model açısı (kinematik.py).
model = YON * (servo - SERVO_SIFIR) + MODEL_SIFIR
DİKKAT: sabitler VARSAYIM; 6a'da gerçek kolda ölçülüp değiştirilecek. Kıskaç olduğu gibi geçer (6b)."""

#              YON   SERVO_SIFIR  MODEL_SIFIR
ESLEME = [(1.0, 90.0, 0.0),      # taban:  servo 90 -> kol tam ileri
          (1.0, 90.0, 90.0),     # omuz:   servo 90 -> üst kol dik
          (1.0, 75.0, 180.0)]    # dirsek: servo 75 -> ön kol yatay


def servodan_modele(servo):
    """(taban, omuz, dirsek, kiskac) servo derecesi -> (taban, ust, tahrik) model derecesi + kiskac."""
    model = [y * (s - s0) + m0 for s, (y, s0, m0) in zip(servo, ESLEME)]
    return model + [servo[3]]


def modelden_servoya(model):
    """(taban, ust, tahrik, kiskac) model derecesi -> 4 servo derecesi (STM32'ye gidecek)."""
    servo = [(m - m0) / y + s0 for m, (y, s0, m0) in zip(model, ESLEME)]
    return servo + [model[3]]