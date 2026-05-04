<template>
  <div class="gcs-container">
    <div class="header">
      <h1>SenseAI - Yerel Kontrol İstasyonu (GCS)</h1>
      <span class="status">Durum: Çevrimdışı Simülasyon Bekleniyor...</span>
    </div>
    <div id="map"></div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

onMounted(() => {
  // Haritayı başlatıyoruz
  const map = L.map('map').setView([40.9845, 29.0250], 16)

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: 'SenseAI Afet Lojistik Sistemi'
  }).addTo(map)

  // Drone işaretçisini (marker) oluşturup bir değişkene atıyoruz 
  // ki sonradan yerini değiştirebilelim.
  const droneMarker = L.marker([40.9845, 29.0250]).addTo(map)
  droneMarker.bindPopup('<b>Drone 1</b><br>Batarya: %100').openPopup()

  // --- SİHRİN BAŞLADIĞI YER: WEBSOCKET BAĞLANTISI ---
  
  // Python sunucumuza bağlanıyoruz
  const ws = new WebSocket("ws://localhost:8000/ws")

  // Python'dan her yeni veri geldiğinde bu fonksiyon çalışır
  ws.onmessage = (event) => {
    const data = JSON.parse(event.data)
    
    // Gelen yeni koordinatlara göre drone'un yerini güncelle
    droneMarker.setLatLng([data.lat, data.lon])
    
    // Harita kamerası drone'u takip etsin
    map.panTo([data.lat, data.lon])
    
    // Batarya yüzdesini ekranda güncelle
    droneMarker.setPopupContent(`<b>Drone 1</b><br>Batarya: %${data.battery}`)
  }

  // Bağlantı başarılı olduğunda üstteki yazıyı yeşil yapıp değiştiriyoruz
  ws.onopen = () => {
    const statusEl = document.querySelector('.status') as HTMLElement
    if(statusEl) {
      statusEl.textContent = "Durum: Canlı Telemetri Akışı Aktif"
      statusEl.style.color = "#2ecc71" // Yeşil
    }
  }
})
</script>

<style>
body, html { margin: 0; padding: 0; width: 100%; height: 100%; font-family: Arial, sans-serif; background-color: #1e1e1e; color: white; }
.gcs-container { display: flex; flex-direction: column; height: 100vh; }
.header { background-color: #2c3e50; padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; border-bottom: 3px solid #3498db; }
.header h1 { margin: 0; font-size: 20px; }
.status { font-size: 14px; color: #e74c3c; font-weight: bold; }
#map { flex-grow: 1; width: 100%; z-index: 1; }
</style>