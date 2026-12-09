"""Ajani egitir.  Calistir:  python src\\train.py"""
from sumo_rl import SumoEnvironment
from stable_baselines3 import DQN

from ayarlar import ORTAM

env = SumoEnvironment(**ORTAM)
model = DQN("MlpPolicy", env, learning_rate=1e-3,
            exploration_fraction=0.3, verbose=1)
model.learn(total_timesteps=50_000)
model.save("models/dqn_kavsak")
env.close()
print("Egitim bitti!")
