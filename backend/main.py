import osmnx as ox
import networkx as nx

print("Kadıköy haritasının yol ağı indiriliyor ve grafa çevriliyor...")
print("Bu işlem 1-2 dakika sürebilir, lütfen bekleyin...")

# 1. Kadıköy'ün yol ağını (sadece araç yolları) OpenStreetMap'ten çekiyoruz
place_name = "Kadıköy, Istanbul, Turkey"
graph = ox.graph_from_place(place_name, network_type='drive')

# 2. İleride İNTERNETSİZ çalışabilmek için bu grafı bilgisayarımıza kaydediyoruz!
ox.save_graphml(graph, "kadikoy_yol_agi.graphml")

print("\n--- İŞLEM BAŞARILI! ---")
print("Harita yapay zekanın anlayabileceği matematiksel bir ağa dönüştürüldü.")
print(f"Toplam Düğüm (Kavşak) Sayısı: {len(graph.nodes)}")
print(f"Toplam Kenar (Yol) Sayısı: {len(graph.edges)}")