<template>
  <div id="app-container">
    <div class="sidebar">
      <h2>Afet Koordinasyon V2.0</h2>
      
      <div class="env-card">
        <h3>🌍 Operasyon Şartları</h3>
        <p>🌩️ <strong>Mikro-Klima:</strong> Aktif</p>
        <p>🚧 <strong>Dinamik Engel Yön:</strong> Aktif</p>
        <p>🔋 <strong>Otonom Şarj İstas:</strong> Aktif</p>
      </div>

      <div 
        v-for="drone in drones" 
        :key="drone.drone_id" 
        class="drone-card"
        :class="{ 
          'danger': drone.battery < 20 && drone.state === 'GOREVDE',
          'returning': drone.state === 'DONUYOR',
          'charging': drone.state === 'SARJ_OLUYOR'
        }"
      >
        <h3>
          🚁 Drone {{ drone.drone_id }} 
          <span class="badge">{{ drone.type }}</span>
        </h3>
        <p>Durum: <strong>{{ drone.state }}</strong></p>
        <p>🔋 Batarya: <strong>%{{ drone.battery }}</strong></p>
        <p>🚧 Aşılan Engel: <strong>{{ drone.obstacles }} adet</strong></p>
      </div>
    </div>

    <div id="map"></div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

const drones = ref([])
let map = null
let markers = {} 
let targetCircles = []
let obstacleMarkers = [] // YENİ: Haritadaki engeller

onMounted(() => {
  map = L.map('map').setView([40.99, 29.02], 14)
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© OSMap' }).addTo(map)

  const ws = new WebSocket('ws://localhost:8000/ws')
  
  ws.onmessage = (event) => {
    const payload = JSON.parse(event.data)
    drones.value = payload.drones
    
    // Dronelar
    payload.drones.forEach(drone => {
      if (!markers[drone.drone_id]) {
        markers[drone.drone_id] = L.marker([drone.lat, drone.lon]).addTo(map)
          .bindTooltip(`Drone ${drone.drone_id}`, { permanent: true, direction: 'right' })
      } else {
        markers[drone.drone_id].setLatLng([drone.lat, drone.lon])
      }
    })

    // Hedefleri Temizle ve Çiz
    targetCircles.forEach(c => map.removeLayer(c))
    targetCircles = []
    payload.targets.forEach(t => {
        let circle = L.circle([t.lat, t.lon], { color: 'red', fillColor: '#f03', fillOpacity: 0.5, radius: t.severity * 12 }).addTo(map)
        targetCircles.push(circle)
    })

    // YENİ: Engelleri Temizle ve Çiz
    obstacleMarkers.forEach(m => map.removeLayer(m))
    obstacleMarkers = []
    if (payload.obstacles_map) {
      payload.obstacles_map.forEach(obs => {
          let marker = L.circleMarker([obs.lat, obs.lon], {
              color: 'black',
              fillColor: 'black',
              fillOpacity: 1.0,
              radius: 4
          }).bindTooltip("🚧 Kapalı Yol / Enkaz", { direction: 'top' }).addTo(map)
          obstacleMarkers.push(marker)
      })
    }
  }
})
</script>

<style>
body { margin: 0; padding: 0; }
#app-container { display: flex; height: 100vh; font-family: sans-serif; }
.sidebar { width: 340px; background: #2c3e50; color: white; padding: 20px; box-sizing: border-box; overflow-y: auto;}
.env-card { background: #d35400; margin-bottom: 20px; padding: 15px; border-radius: 8px; }
.drone-card { background: #34495e; margin: 10px 0; padding: 15px; border-radius: 8px; transition: 0.3s;}
.badge { background: #e67e22; color: white; padding: 3px 8px; border-radius: 12px; font-size: 11px; float: right; font-weight: bold;}
.drone-card.returning { border-left: 8px solid #f1c40f; } 
.drone-card.charging { border-left: 8px solid #2ecc71; background: #27ae60;} 
.drone-card.danger { border-left: 8px solid #e74c3c; } 
#map { flex: 1; height: 100%; z-index: 1; }
</style>