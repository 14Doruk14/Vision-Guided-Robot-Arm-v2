"""Adım 13b P1: PPO ile kola uzanmayı öğret, modeli kaydet."""
import os

from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env

from kol_ortam import KolOrtam

KLASOR = os.path.dirname(os.path.abspath(__file__))
TOPLAM_ADIM = 600_000

ortamlar = make_vec_env(KolOrtam, n_envs=8, seed=0)     # 8 kol aynı anda deneme yapar
model = PPO("MlpPolicy", ortamlar, seed=0, verbose=1,
            tensorboard_log=os.path.join(KLASOR, "tb"))
model.learn(total_timesteps=TOPLAM_ADIM, tb_log_name="ppo")
model.save(os.path.join(KLASOR, "kol_ppo"))             # kol_ppo.zip
print("Kaydedildi:", os.path.join(KLASOR, "kol_ppo.zip"))