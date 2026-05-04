from stable_baselines3.common.env_checker import check_env
from drone_env import DroneRoutingEnv

env = DroneRoutingEnv()
# Bu fonksiyon Gymnasium standartlarına uyup uymadığımızı test eder
check_env(env, warn=True)
print("\n--- TEST BAŞARILI: Yapay Zeka Ortamı Eğitime Hazır! ---")