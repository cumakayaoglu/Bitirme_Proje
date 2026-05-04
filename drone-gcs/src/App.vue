<template>
  <div id="app-container">
    <div class="sidebar">
      <h2>Afet Koordinasyon</h2>
      
      <div class="env-card">
        <h3>🌍 Çevre Şartları</h3>
        <p>🌩️ <strong>Mikro-Klima Sistemi Aktif</strong></p>
        <p style="font-size: 12px; opacity: 0.8;">Her enkaz bölgesinin kendi yerel rüzgar şiddeti (veri tepsisinde) mevcuttur. Batarya tüketimi bu lokal verilere göre hesaplanmaktadır.</p>
      </div>

      <div 
        v-for="drone in drones" 
        :key="drone.drone_id" 
        class="drone-card"
        :class="{ 'danger': drone.battery < 20 }"
      >
        <h3>🚁 Drone {{ drone.drone_id }}</h3>
        <p>🔋 Batarya: <strong>%{{ drone.battery }}</strong></p>
        <p>🎯 Hedef: <strong>{{ drone.target_severity }}</strong></p>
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

onMounted(() => {
  map = L.map('map').setView([40.99, 29.02], 14)
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap'
  }).addTo(map)

  const ws = new WebSocket('ws://localhost:8000/ws')
  
  ws.onmessage = (event) => {
    const payload = JSON.parse(event.data)
    drones.value = payload.drones
    
    payload.drones.forEach(drone => {
      if (!markers[drone.drone_id]) {
        markers[drone.drone_id] = L.marker([drone.lat, drone.lon]).addTo(map)
          .bindTooltip(`Drone ${drone.drone_id}`, { permanent: true, direction: 'right' })
      } else {
        markers[drone.drone_id].setLatLng([drone.lat, drone.lon])
      }
    })

    targetCircles.forEach(circle => map.removeLayer(circle))
    targetCircles = []

    payload.targets.forEach(target => {
        let circle = L.circle([target.lat, target.lon], {
            color: 'red',
            fillColor: '#f03',
            fillOpacity: 0.5,
            radius: target.severity * 12
        })
        .bindTooltip(`
            <div style="text-align:center;">
                <b>🚨 Enkaz Bölgesi ${target.id}</b><br>
                Şiddet Seviyesi: <b style="color:red;">${target.severity}</b><br>
                Lokal Rüzgar: <b>${target.wind} km/s</b><br>
                Yönlendirilen: <b>${target.claimer}</b>
            </div>
        `, { permanent: false, direction: 'top' })
        .addTo(map)
        
        targetCircles.push(circle)
    })
  }
})
</script>

<style>
body { margin: 0; padding: 0; }
#app-container { display: flex; height: 100vh; font-family: sans-serif; }
.sidebar { width: 320px; background: #2c3e50; color: white; padding: 20px; box-sizing: border-box; overflow-y: auto;}
.env-card { background: #d35400; margin-bottom: 20px; padding: 15px; border-radius: 8px; }
.drone-card { background: #34495e; margin: 10px 0; padding: 15px; border-radius: 8px; transition: 0.3s;}
.drone-card.danger { background: #c0392b; }
#map { flex: 1; height: 100%; z-index: 1; }
</style>