import gymnasium as gym
from gymnasium import spaces
import numpy as np
import osmnx as ox
import random
import networkx as nx

class DroneRoutingEnv(gym.Env):
    def __init__(self):
        super(DroneRoutingEnv, self).__init__()
        
        print("Sürü Zekası (MİKRO-KLİMA VE MATEMATİKSEL KANIT) Kuruluyor...")
        self.G = ox.load_graphml("kadikoy_yol_agi.graphml")
        self.nodes = list(self.G.nodes())
        
        self.num_drones = 3
        self.num_targets = 10
        self.action_space = spaces.MultiDiscrete([self.num_targets, self.num_targets, self.num_targets])
        
        low = np.full(50, -180.0, dtype=np.float32)
        high = np.full(50, 1000.0, dtype=np.float32)
        self.observation_space = spaces.Box(low, high, dtype=np.float32)
        self.base_node = self.nodes[0]
        
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.drone_nodes = [self.base_node, self.base_node, self.base_node]
        self.drone_batteries = [500.0, 500.0, 500.0] 
        
        # --- MATEMATİKSEL KANIT İÇİN TAKİP DEĞİŞKENLERİ ---
        self.drone_distances = [0.0, 0.0, 0.0] # Kaç metre uçtular?
        self.drone_cleared_targets = [0, 0, 0] # Kaç enkaz kurtardılar?
        
        self.targets = []
        target_nodes = random.sample(self.nodes[1:], self.num_targets)
        for node in target_nodes:
            severity = random.randint(1, 10)
            local_wind = random.uniform(0.0, 8.0) # SİHİR 1: Her bölgenin kendi rüzgarı var!
            
            self.targets.append({
                "node": node,
                "severity": severity,
                "local_wind": local_wind,
                "active": 1.0,
                "claimed_by": -1 
            })
            
        return self._get_obs(), {}

    def step(self, action):
        reward = 0.0
        
        for i in range(self.num_drones):
            if self.drone_batteries[i] <= 0:
                continue 
                
            target_idx = action[i]
            target = self.targets[target_idx]
            current = self.drone_nodes[i]
            
            if target["active"] == 0.0 or (target["claimed_by"] != -1 and target["claimed_by"] != i):
                best_target = None
                min_dist = 999999.0
                for t in self.targets:
                    if t["active"] == 1.0 and (t["claimed_by"] == -1 or t["claimed_by"] == i):
                        dy = self.G.nodes[t["node"]]['y'] - self.G.nodes[current]['y']
                        dx = self.G.nodes[t["node"]]['x'] - self.G.nodes[current]['x']
                        dist = (dx**2 + dy**2)**0.5
                        if dist < min_dist:
                            min_dist = dist
                            best_target = t
                
                if best_target is not None:
                    target = best_target
            
            if target["active"] == 1.0:
                target["claimed_by"] = i

            # ŞOFÖR (DIJKSTRA) VE MESAFE HESABI
            if current != target["node"]:
                try:
                    path = nx.shortest_path(self.G, source=current, target=target["node"])
                    if len(path) > 1:
                        next_node = path[1]
                        
                        # SİHİR 2: İki düğüm arası fiziki mesafeyi (Metre) hesapla ve kaydet
                        dy = self.G.nodes[next_node]['y'] - self.G.nodes[current]['y']
                        dx = self.G.nodes[next_node]['x'] - self.G.nodes[current]['x']
                        step_dist_meters = ((dx**2 + dy**2)**0.5) * 111000 # Dereceyi metreye çevir
                        self.drone_distances[i] += step_dist_meters
                        
                        self.drone_nodes[i] = next_node
                except nx.NetworkXNoPath:
                    pass
            
            # SİHİR 3: Batarya artık GİTTİĞİ BÖLGENİN rüzgarına göre düşüyor!
            battery_drop = 1.0 + (target["local_wind"] * 0.15)
            self.drone_batteries[i] -= battery_drop
            
            if self.drone_batteries[i] <= 0:
                reward -= 500.0
                
            # Hedefe ulaşıldıysa
            if self.drone_nodes[i] == target["node"] and target["active"] == 1.0:
                reward += target["severity"] * 100.0
                self.drone_cleared_targets[i] += 1 # Başarıyı kaydet
                target["active"] = 0.0
                target["claimed_by"] = -1 
        
        all_targets_cleared = all(t["active"] == 0.0 for t in self.targets)
        all_drones_dead = all(b <= 0 for b in self.drone_batteries)
        
        terminated = all_targets_cleared or all_drones_dead
        
        return self._get_obs(), reward, terminated, False, {}

    def _get_obs(self):
        obs = []
        for i in range(self.num_drones):
            obs.append(self.G.nodes[self.drone_nodes[i]]['y'])
            obs.append(self.G.nodes[self.drone_nodes[i]]['x'])
            obs.append(self.drone_batteries[i])
            
        for target in self.targets:
            obs.append(self.G.nodes[target["node"]]['y'])
            obs.append(self.G.nodes[target["node"]]['x'])
            obs.append(target["severity"])
            obs.append(target["active"])
            
        obs.append(0.0) # Genel rüzgarı sildik, sabit sıfır yolluyoruz ki veri boyutu bozulmasın
        return np.array(obs, dtype=np.float32)