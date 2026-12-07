"""Robot Kol 2 - RL ortamı (adım 13a): kıskacı hedef noktaya götürmeyi öğren.
Fizik yok: kolun ileri kinematiği (kinematik.py) üzerinde çalışır."""
import os
import sys

import gymnasium as gym
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pi"))
import kinematik as k  # noqa: E402

ARALIKLAR = np.array([k.TABAN_ARALIK, k.UST_ARALIK, k.TAHRIK_ARALIK])   # (3, 2): her eklemin en az / en çok açısı
ADIM_DERECE = 3.0       # bir adımda bir eklem en fazla bu kadar döner
YAKIN_MM = 3.0          # hedefe bu kadar yaklaşınca başarı
EN_FAZLA_ADIM = 200     # bir denemenin (bölümün) en uzun süresi
OLCEK_MM = 200.0        # mm'leri gözlemde ~[-1, 1] aralığına indirmek için

class KolOrtam(gym.Env):
    def __init__(self):
        self.action_space = gym.spaces.Box(-1.0, 1.0, shape=(3,), dtype=np.float32)
        self.observation_space = gym.spaces.Box(-2.0, 2.0, shape=(9,), dtype=np.float32)

    def _gecerli_rastgele_aci(self):
        """Kolun kurulabildiği rastgele bir duruş: (açılar, kıskaç noktası)."""
        while True:
            aci = self.np_random.uniform(ARALIKLAR[:, 0], ARALIKLAR[:, 1])
            uc = k.tutma_noktasi_3b(*aci)
            if uc is not None:
                return aci, np.array(uc)

    def _gozlem(self):
        bolum = (self.aci - ARALIKLAR[:, 0]) / (ARALIKLAR[:, 1] - ARALIKLAR[:, 0]) * 2 - 1   # açılar -> [-1, 1]
        return np.concatenate([bolum, self.hedef / OLCEK_MM, (self.hedef - self.uc) / OLCEK_MM]).astype(np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        _, self.hedef = self._gecerli_rastgele_aci()        # hedef: kolun ulaşabildiği bir nokta
        self.aci, self.uc = self._gecerli_rastgele_aci()    # başlangıç: başka rastgele bir duruş
        self.mesafe = np.linalg.norm(self.hedef - self.uc)
        self.adim = 0
        return self._gozlem(), {}

    def step(self, eylem):
        self.adim += 1
        yeni = np.clip(self.aci + np.clip(eylem, -1, 1) * ADIM_DERECE, ARALIKLAR[:, 0], ARALIKLAR[:, 1])
        uc = k.tutma_noktasi_3b(*yeni)
        if uc is None:                       # kol bu açılarda kurulamıyor: kıpırdama, ceza
            odul = -1.0
        else:
            self.aci, self.uc = yeni, np.array(uc)
            yeni_mesafe = np.linalg.norm(self.hedef - self.uc)
            odul = (self.mesafe - yeni_mesafe) / 10.0     # yaklaştıkça +, uzaklaştıkça -
            self.mesafe = yeni_mesafe
        odul -= 0.01                         # her adımın küçük bir bedeli: oyalanma
        basari = self.mesafe < YAKIN_MM
        if basari:
            odul += 10.0
        sure_doldu = self.adim >= EN_FAZLA_ADIM
        return self._gozlem(), odul, basari, sure_doldu, {"mesafe": self.mesafe, "basari": basari}

    
    