import gymnasium as gym
from gymnasium import spaces
import numpy as np
import osmnx as ox
import random
import networkx as nx
import math
import csv

class DroneRoutingEnv(gym.Env):
    def __init__(self):
        super(DroneRoutingEnv, self).__init__()
        print("İHA Sürü Zekası (V2.0 FİNAL - Yönsüz Graf & Dinamik Rota) Kuruluyor...")
        
        # 1. YÖNSÜZ GRAF: Arabalar için olan tek yön kısıtlamalarını İHA'lar için kaldır.
        G_directed = ox.load_graphml("kadikoy_yol_agi.graphml")
        self.G = G_directed.to_undirected() 
        self.nodes = list(self.G.nodes())
        
        self.num_drones = 3
        self.num_targets = 10
        self.action_space = spaces.MultiDiscrete([self.num_targets]*self.num_drones)
        
        low = np.full(50, -180.0, dtype=np.float32)
        high = np.full(50, 1000.0, dtype=np.float32)
        self.observation_space = spaces.Box(low, high, dtype=np.float32)
        self.base_node = self.nodes[0]
        
        # Heterojen Sürü (Farklı Batarya ve Tüketim Kapasiteleri)
        self.drone_specs = [
            {"type": "Hızlı (Çevik)", "max_bat": 300.0, "consume_rate": 0.8},
            {"type": "Dengeli (Standart)", "max_bat": 500.0, "consume_rate": 1.0},
            {"type": "Ağır (Kargo)", "max_bat": 800.0, "consume_rate": 1.4}
        ]
        
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.drone_nodes = [self.base_node] * self.num_drones
        self.drone_batteries = [spec["max_bat"] for spec in self.drone_specs]
        self.drone_states = ["GOREVDE"] * self.num_drones
        
        self.drone_distances = [0.0] * self.num_drones
        self.drone_cleared_targets = [0] * self.num_drones
        self.drone_energy_consumed = [0.0] * self.num_drones
        self.drone_obstacles_avoided = [0] * self.num_drones
        
        # DİNAMİK ROTA İÇİN GÜVENLİ HARİTA KOPYASI
        self.safe_G = self.G.copy()
        self.blocked_nodes = set() 
        self.active_obstacles_map = [] 
        
        self.targets = []
        target_nodes = random.sample(self.nodes[1:], self.num_targets)
        for node in target_nodes:
            self.targets.append({
                "node": node,
                "severity": random.randint(1, 10),
                "local_wind": random.uniform(0.0, 8.0),
                "active": 1.0,
                "claimed_by": -1 
            })
            
        return self._get_obs(), {}

    def step(self, action):
        reward = 0.0
        
        for i in range(self.num_drones):
            spec = self.drone_specs[i]
            
            # Şarj İstasyonu Mantığı
            if self.drone_states[i] == "SARJ_OLUYOR":
                self.drone_batteries[i] += spec["max_bat"] * 0.20 
                if self.drone_batteries[i] >= spec["max_bat"]:
                    self.drone_batteries[i] = spec["max_bat"]
                    self.drone_states[i] = "GOREVDE"
                continue 
                
            current = self.drone_nodes[i]
            
            # Batarya Acil Durum Dönüşü (%20)
            if self.drone_batteries[i] < spec["max_bat"] * 0.20 and self.drone_states[i] == "GOREVDE":
                self.drone_states[i] = "DONUYOR"
                for t in self.targets:
                    if t["claimed_by"] == i and t["active"] == 1.0:
                        t["claimed_by"] = -1
            
            # Hedef Seçimi (Donuyorsa üsse git, Görevdeyse enkaz bul)
            if self.drone_states[i] == "DONUYOR":
                target_node = self.base_node
            else:
                target_idx = action[i]
                target = self.targets[target_idx]
                
                if target["active"] == 0.0 or (target["claimed_by"] != -1 and target["claimed_by"] != i):
                    best_target = None
                    min_dist = 999999.0
                    for t in self.targets:
                        if t["active"] == 1.0 and (t["claimed_by"] == -1 or t["claimed_by"] == i):
                            dist = self.calculate_dist_meters(current, t["node"])
                            if dist < min_dist:
                                min_dist = dist
                                best_target = t
                    if best_target: target = best_target
                
                if target["active"] == 1.0: target["claimed_by"] = i
                target_node = target["node"]

            # --- DİNAMİK ROTA YÖNETİMİ VE ENGEL AŞMA ---
            if current != target_node:
                try:
                    # Güvenli haritada en kısa yolu bul
                    path = nx.shortest_path(self.safe_G, source=current, target=target_node)
                    
                    if len(path) > 1:
                        next_node = path[1]
                        
                        # ENGEL ÇIKMA İHTİMALİ (Sıklık %2'ye düşürüldü)
                        if random.random() < 0.02 and self.drone_states[i] == "GOREVDE" and next_node != target_node:
                            
                            # 1. Düğümü (waypoint) yasaklı bölge ilan et
                            self.blocked_nodes.add(next_node)
                            self.drone_obstacles_avoided[i] += 1
                            self.active_obstacles_map.append({
                                "lat": self.G.nodes[next_node]['y'],
                                "lon": self.G.nodes[next_node]['x']
                            })
                            
                            # 2. Yasaklı bölgeyi güvenli haritadan tamamen sil
                            if next_node in self.safe_G:
                                self.safe_G.remove_node(next_node)
                            
                            # 3. YENİ ROTAYI ANINDA HESAPLA (Fiziksel olarak başka yola sap)
                            try:
                                new_path = nx.shortest_path(self.safe_G, source=current, target=target_node)
                                if len(new_path) > 1:
                                    next_node = new_path[1] # Yeni rotaya saptı
                                else:
                                    next_node = current 
                            except nx.NetworkXNoPath:
                                # ÇÖZÜM 1: Hedef tamamen enkaz altında kaldıysa İPTAL ET (Kilitlenmeyi Önler)
                                next_node = current 
                                target["active"] = 0.0 
                                target["claimed_by"] = -1 
                                print(f"🚨 SİSTEM UYARISI: Drone {i+1}, hedef rotasının tamamen kapandığını tespit etti. Görev iptal edildi!")
                        
                        # 4. GERÇEK HAREKET VE BATARYA DÜŞÜŞÜ
                        if next_node != current:
                            step_dist = self.calculate_dist_meters(current, next_node)
                            self.drone_distances[i] += step_dist
                            self.drone_nodes[i] = next_node
                            
                except nx.NetworkXNoPath:
                    # ÇÖZÜM 2: En baştan hedefe giden hiçbir yol kalmadıysa İPTAL ET
                    target["active"] = 0.0
                    target["claimed_by"] = -1
                    print(f"🚨 SİSTEM UYARISI: Drone {i+1}, hedefe ulaşılamayacağını tespit etti. Görev iptal edildi!")
            
            # Enerji ve Rüzgar Hesabı
            wind = next((t["local_wind"] for t in self.targets if t["node"] == target_node), 0.0) if self.drone_states[i] == "GOREVDE" else 0.0
            battery_drop = (1.0 + (wind * 0.15)) * spec["consume_rate"]
            self.drone_batteries[i] -= battery_drop
            self.drone_energy_consumed[i] += battery_drop
            
            # Üsse dönünce şarja geç
            if self.drone_states[i] == "DONUYOR" and self.drone_nodes[i] == self.base_node:
                self.drone_states[i] = "SARJ_OLUYOR"
                
            # Hedefe ulaşıldı
            if self.drone_states[i] == "GOREVDE" and self.drone_nodes[i] == target_node:
                for t in self.targets:
                    if t["node"] == target_node and t["active"] == 1.0:
                        reward += t["severity"] * 100.0
                        self.drone_cleared_targets[i] += 1
                        t["active"] = 0.0
                        t["claimed_by"] = -1 
        
        terminated = all(t["active"] == 0.0 for t in self.targets)
        if terminated: self.save_performance_report()
            
        return self._get_obs(), reward, terminated, False, {}

    def calculate_dist_meters(self, node1, node2):
        dy = self.G.nodes[node1]['y'] - self.G.nodes[node2]['y']
        dx = self.G.nodes[node1]['x'] - self.G.nodes[node2]['x']
        return math.sqrt(dx**2 + dy**2) * 111000

    def save_performance_report(self):
        with open('analiz_raporu.csv', mode='a', newline='') as file:
            writer = csv.writer(file)
            for i in range(self.num_drones):
                writer.writerow([i+1, self.drone_cleared_targets[i], round(self.drone_distances[i], 2), round(self.drone_energy_consumed[i], 2), self.drone_obstacles_avoided[i]])

    def _get_obs(self):
        obs = []
        for i in range(self.num_drones):
            obs.append(self.G.nodes[self.drone_nodes[i]]['y'])
            obs.append(self.G.nodes[self.drone_nodes[i]]['x'])
            obs.append((self.drone_batteries[i] / self.drone_specs[i]["max_bat"]) * 100.0) 
        for target in self.targets:
            obs.append(self.G.nodes[target["node"]]['y'])
            obs.append(self.G.nodes[target["node"]]['x'])
            obs.append(target["severity"])
            obs.append(target["active"])
        obs.append(0.0)
        return np.array(obs, dtype=np.float32)