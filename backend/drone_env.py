import gymnasium as gym
from gymnasium import spaces
import numpy as np
import networkx as nx
import osmnx as ox

class DroneRoutingEnv(gym.Env):
    def __init__(self):
        super(DroneRoutingEnv, self).__init__()
        
        print("Eğitim Ortamı Kuruluyor: Harita Yükleniyor...")
        self.G = ox.load_graphml("kadikoy_yol_agi.graphml")
        self.nodes = list(self.G.nodes())
        
        # ACTION SPACE (Eylem Uzayı):
        # Drone'un gidebileceği maksimum komşu sokak sayısı. 
        # Bir kavşakta en fazla 4 yol ayrımı olduğunu varsayıyoruz (0: İleri, 1: Sağa, 2: Sola, 3: Geri)
        self.action_space = spaces.Discrete(4)
        
        # OBSERVATION SPACE (Durum Uzayı):
        # Yapay zekanın o an gördüğü veriler: [Drone_Enlem, Drone_Boylam, Kalan_Batarya, Hedef_Enlem, Hedef_Boylam]
        # Değerlerin minimum ve maksimum sınırlarını belirliyoruz.
        low = np.array([-90.0, -180.0, 0.0, -90.0, -180.0], dtype=np.float32)
        high = np.array([90.0, 180.0, 100.0, 90.0, 180.0], dtype=np.float32)
        self.observation_space = spaces.Box(low, high, dtype=np.float32)
        
        # Başlangıç ve Hedef Noktaları (Şimdilik sabit, ileride rastgele olacak)
        self.start_node = self.nodes[0]
        self.target_node = self.nodes[100] # Rastgele uzak bir nokta
        
        self.current_node = self.start_node
        self.battery = 100.0

    def reset(self, seed=None, options=None):
        """Eğitim başa sardığında (drone hedefe ulaştığında veya şarjı bittiğinde) her şeyi sıfırlar."""
        super().reset(seed=seed)
        self.current_node = self.start_node
        self.battery = 100.0
        
        # Başlangıç durumunu (State) geri döndür
        obs = self._get_obs()
        return obs, {}

    def step(self, action):
        """Yapay zeka bir karar (action) verdiğinde bu fonksiyon çalışır. Asıl mantık buradadır."""
        
        # 1. Action'a göre komşu düğüme (sokağa) git
        neighbors = list(self.G.neighbors(self.current_node))
        
        # Eğer yapay zekanın seçtiği yön, o kavşaktaki yol sayısından büyükse (örn: 4 seçti ama 2 yol var)
        # olduğu yerde beklet veya rastgele birine sok (Basitlik için modunu alıyoruz)
        if len(neighbors) > 0:
            next_node = neighbors[action % len(neighbors)]
        else:
            next_node = self.current_node
            
        self.current_node = next_node
        
        # 2. Bataryayı düşür (Her hareket bir maliyettir)
        self.battery -= 1.0
        
        # 3. ÖDÜL VE CEZA MEKANİZMASI (REWARD)
        reward = 0
        terminated = False
        truncated = False
        
        # Ceza: Boşuna hareket ettiği her adım için ufak bir ceza (-0.1) verelim ki en kısa yolu bulsun.
        reward -= 0.1 
        
        if self.current_node == self.target_node:
            # Ödül: Hedefe ulaştı!
            reward += 1000.0
            terminated = True
            print("BAŞARI: Model hedefe ulaştı!")
            
        elif self.battery <= 0:
            # Ceza: Bataryası bitti!
            reward -= 500.0
            terminated = True
            
        # Yeni durumu (State) hesapla
        obs = self._get_obs()
        
        return obs, reward, terminated, truncated, {}

    def _get_obs(self):
        """Yapay zekanın gözünden o anki dünyayı array olarak döndürür."""
        drone_lat = self.G.nodes[self.current_node]['y']
        drone_lon = self.G.nodes[self.current_node]['x']
        target_lat = self.G.nodes[self.target_node]['y']
        target_lon = self.G.nodes[self.target_node]['x']
        
        return np.array([drone_lat, drone_lon, self.battery, target_lat, target_lon], dtype=np.float32)