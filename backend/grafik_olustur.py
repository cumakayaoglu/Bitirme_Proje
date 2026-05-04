import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def son_operasyon_raporu_ciz():
    try:
        # 1. Veriyi Oku
        column_names = ['Drone_ID', 'Gorev_Sayisi', 'Mesafe_Metre', 'Enerji_Tuketimi']
        df = pd.read_csv('analiz_raporu.csv', names=column_names)
        
        if df.empty:
            print("Hata: Veri bulunamadı!")
            return

        # 2. SADECE SON SİMÜLASYONU AL (Son 3 satır: Drone 1, 2 ve 3)
        # Eğer CSV'de daha az veri varsa hepsini alır
        son_simulasyon = df.tail(3).copy()

        # Grafik Hazırlığı
        sns.set_theme(style="whitegrid")
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        fig.suptitle('TEKİL OPERASYON PERFORMANS ANALİZİ (SON TUR)', fontsize=16, fontweight='bold', y=1.05)

        # --- GRAFİK 1: Görev Dağılımı (Kimin elinde kaç iş var?) ---
        sns.barplot(ax=axes[0], x='Drone_ID', y='Gorev_Sayisi', data=son_simulasyon, palette='viridis')
        axes[0].set_title('Hedef Paylaşımı')
        axes[0].set_ylabel('Kurtarılan Enkaz Sayısı')
        axes[0].set_ylim(0, 10) # 10 üzerinden bakıyoruz

        # --- GRAFİK 2: Enerji Tüketimi (Rüzgara karşı direnç) ---
        sns.barplot(ax=axes[1], x='Drone_ID', y='Enerji_Tuketimi', data=son_simulasyon, palette='magma')
        axes[1].set_title('Toplam Enerji Tüketimi')
        axes[1].set_ylabel('Enerji Birimi')

        # --- GRAFİK 3: Operasyon Payı (Pasta Grafiği) ---
        axes[2].pie(son_simulasyon['Gorev_Sayisi'], 
                   labels=[f'Drone {int(i)}' for i in son_simulasyon['Drone_ID']], 
                   autopct='%1.1f%%', startangle=140, colors=sns.color_palette('pastel'))
        axes[2].set_title('İş Yükü Dağılım Oranı')

        plt.tight_layout()
        
        # Kaydet ve Göster
        plt.savefig('son_operasyon_kaniti.png', bbox_inches='tight', dpi=300)
        print("\n[BAŞARILI] Son simülasyona ait 'son_operasyon_kaniti.png' oluşturuldu.")
        plt.show()

    except Exception as e:
        print(f"Hata oluştu: {e}")

if __name__ == "__main__":
    son_operasyon_raporu_ciz()