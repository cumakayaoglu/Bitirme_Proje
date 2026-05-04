from fastapi import FastAPI, WebSocket
import uvicorn
import asyncio
import json
from stable_baselines3 import PPO
from drone_env import DroneRoutingEnv

app = FastAPI()

print("1. Aşama: Harita ve Yapay Zeka Beyni Yükleniyor...")
# Daha önce yazdığımız simülasyon ortamını içeri alıyoruz
env = DroneRoutingEnv()

try:
    # Eğittiğimiz beyni yüklüyoruz
    model = PPO.load("drone_ai_model")
    print("2. Aşama: Yapay Zeka Beyni başarıyla yüklendi ve uçuşa hazır!")
except Exception as e:
    print("HATA: drone_ai_model.zip dosyası bulunamadı. Lütfen modelin klasörde olduğuna emin olun.")
    exit()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("Arayüz bağlandı! Yapay Zeka (AI) direksiyona geçiyor...")
    
    # Simülasyonu başa sar (Drone'u başlangıç noktasına koy)
    obs, info = env.reset()
    
    try:
        while True:
            # SİHİR BURADA GERÇEKLEŞİYOR!
            # Modele soruyoruz: "Elimizdeki şu anki duruma (obs) göre sence hangi yöne gitmeliyim?"
            action, _states = model.predict(obs, deterministic=True)
            
            # Yapay zekanın seçtiği kararı (action) haritada uyguluyoruz
            obs, reward, terminated, truncated, info = env.step(action.item())
            
            # Drone'un yeni gerçek koordinatlarını ortamdan alıyoruz
            lat = env.G.nodes[env.current_node]['y']
            lon = env.G.nodes[env.current_node]['x']
            battery = env.battery
            
            # Veriyi Vue.js arayüzümüze paketleyip gönderiyoruz
            data = {
                "drone_id": 1,
                "lat": lat,
                "lon": lon,
                "battery": round(battery, 1)
            }
            await websocket.send_text(json.dumps(data))
            
            # Eğer drone hedefe ulaştıysa veya şarjı bittiyse (terminated)
            if terminated or truncated:
                if battery <= 0:
                    print("Simülasyon Bitti: Batarya tükendi! Sistem başa sarılıyor...")
                else:
                    print("Simülasyon Bitti: HEDEFE ULAŞILDI! Sistem başa sarılıyor...")
                
                await asyncio.sleep(2) # Kullanıcı sonucu görsün diye 2 saniye bekle
                obs, info = env.reset() # Her şeyi sıfırla ve yeniden başla
            else:
                await asyncio.sleep(0.5) # Hareketlerin haritada akıcı görünmesi için 0.5 saniye bekle
            
    except Exception as e:
        print("Arayüz bağlantısı koptu.")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)