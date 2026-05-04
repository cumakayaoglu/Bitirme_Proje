from stable_baselines3 import PPO
from drone_env import DroneRoutingEnv

print("1. Aşama: Eğitim Ortamı Hazırlanıyor...")
env = DroneRoutingEnv()

print("\n2. Aşama: Yapay Zeka Beyni (PPO Algoritması) Oluşturuluyor...")
# MlpPolicy: Standart bir yapay sinir ağı (Multi-Layer Perceptron) kullanıyoruz.
# verbose=1: Eğitim sırasında ekrana bilgileri (Ödül, Ceza, Süre) yazdır.

# Eski hali: model = PPO("MlpPolicy", env, verbose=1)
model = PPO("MlpPolicy", env, verbose=1, tensorboard_log="./yapay_zeka_loglari/")

print("\n3. Aşama: EĞİTİM BAŞLIYOR! (10.000 Adım)")
print("Bu işlem bilgisayarınızın hızına göre 1-3 dakika arası sürebilir. Lütfen bekleyin...")

# Modeli 10.000 adım boyunca eğitiyoruz (Şarjını bitirecek, kaybolacak ama sonunda öğrenecek)
model.learn(total_timesteps=100000)

print("\n4. Aşama: Eğitim Bitti! Öğrenilen Bilgiler Kaydediliyor...")
# Eğitilmiş modeli 'drone_ai_model.zip' adıyla bilgisayara kaydediyoruz
model.save("drone_ai_model")

print("\n--- BÜYÜK BAŞARI: YAPAY ZEKA MODELİ EĞİTİLDİ VE KAYDEDİLDİ! ---")