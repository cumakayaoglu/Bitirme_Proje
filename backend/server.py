from fastapi import FastAPI, WebSocket
import uvicorn
import asyncio
import json
from stable_baselines3 import PPO
from drone_env import DroneRoutingEnv

app = FastAPI()
env = DroneRoutingEnv()

try:
    model = PPO.load("drone_ai_model")
except:
    model = None

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    obs, _ = env.reset()
    
    try:
        while True:
            if model:
                action, _ = model.predict(obs, deterministic=True)
            else:
                action = env.action_space.sample()

            obs, reward, terminated, _, _ = env.step(action)
            
            drones_data = []
            for i in range(env.num_drones):
                battery_pct = max(0.0, round((env.drone_batteries[i] / env.drone_specs[i]["max_bat"]) * 100, 1))
                
                drones_data.append({
                    "drone_id": i+1,
                    "lat": env.G.nodes[env.drone_nodes[i]]['y'],
                    "lon": env.G.nodes[env.drone_nodes[i]]['x'],
                    "battery": battery_pct,
                    "state": env.drone_states[i], 
                    "type": env.drone_specs[i]["type"],
                    "obstacles": env.drone_obstacles_avoided[i]
                })
            
            targets_data = [{"id": idx, "lat": env.G.nodes[t["node"]]['y'], "lon": env.G.nodes[t["node"]]['x'], "severity": t["severity"], "claimer": t["claimed_by"]} for idx, t in enumerate(env.targets) if t["active"] == 1.0]
            
            # YENİ: Engelleri de gönderiyoruz
            payload = {
                "drones": drones_data, 
                "targets": targets_data,
                "obstacles_map": env.active_obstacles_map 
            }
            
            await websocket.send_text(json.dumps(payload))
            
            if terminated:
                print("\n" + "="*50)
                print("📋 KOMPLEKS MİMARİ OPERASYON SONUCU")
                print("="*50)
                for i in range(env.num_drones):
                    print(f"🚁 Drone {i+1} [{env.drone_specs[i]['type']}] | Görev: {env.drone_cleared_targets[i]} | Engel Aşımı: {env.drone_obstacles_avoided[i]}")
                await asyncio.sleep(4)
                obs, _ = env.reset()
            else:
                await asyncio.sleep(0.4)
    except: pass

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)