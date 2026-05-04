import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def v2_kompleks_analiz_ciz():
    try:
        # 1. Veriyi Oku (V2.0 formatı: Engel Aşımı dahil)
        column_names = ['Drone_ID', 'Gorev_Sayisi', 'Mesafe_Metre', 'Enerji_Tuketimi', 'Engel_Asimi']
        df = pd.read_csv('analiz_raporu.csv', names=column_names)
        
        if df.empty:
            print("Hata: Veri bulunamadı. Önce simülasyonu çalıştırın.")
            return

        # Sadece en son simülasyon turunu (Son 3 satırı) al
        son_tur = df.tail(3).copy()
        
        # 2. V2.0 Heterojen Sürü Etiketlerini Ekle
        drone_tipleri = ['1 - Hızlı (Çevik)', '2 - Dengeli (Standart)', '3 - Ağır (Kargo)']
        son_tur['Drone_Tipi'] = drone_tipleri
        
        # 3. İleri Düzey Metrik Hesaplamaları
        # Drone 3 (Ağır) 1 metrede daha çok enerji harcamalı, bunu kanıtlıyoruz.
        son_tur['Metre_Basi_Enerji'] = son_tur['Enerji_Tuketimi'] / son_tur['Mesafe_Metre']

        # 4. GÖRSEL TASARIM (Dashboard Stili)
        sns.set_theme(style="whitegrid", rc={"axes.edgecolor": "#2c3e50", "grid.color": "#e5e5e5"})
        fig, axes = plt.subplots(2, 2, figsize=(18, 12))
        fig.suptitle('İHA SÜRÜ ZEKASI V2.0: OTONOM KARAR VE HETEROJEN PERFORMANS KANITLARI', 
                     fontsize=22, fontweight='bold', color='#1a252f', y=0.96)

        colors = ['#3498db', '#e67e22', '#e74c3c'] # Hızlı(Mavi), Dengeli(Turuncu), Ağır(Kırmızı)

        # --- GRAFİK 1: Dinamik Rota ve Engel Kaçınma ---
        # Engelden gerçekten kaçtığını ispatlar
        ax1 = axes[0, 0]
        width = 0.35
        x = np.arange(len(son_tur))
        
        ax1.bar(x - width/2, son_tur['Gorev_Sayisi'], width, label='Tamamlanan Görev', color='#2ecc71')
        ax1.bar(x + width/2, son_tur['Engel_Asimi'], width, label='Aşılan Dinamik Engel (Rota Değişimi)', color='#34495e')
        
        ax1.set_xticks(x)
        ax1.set_xticklabels(son_tur['Drone_Tipi'], fontsize=12, fontweight='bold')
        ax1.set_title('Operasyonel Çeviklik ve Engel Yönetimi', fontsize=16, fontweight='bold')
        ax1.set_ylabel('Adet', fontsize=12)
        ax1.legend(fontsize=12)

        # --- GRAFİK 2: Heterojen Sürü Kanıtı (Metre Başına Maliyet) ---
        # Ağır dronun neden daha çok enerji yaktığını ispatlar
        sns.barplot(ax=axes[0, 1], x='Drone_Tipi', y='Metre_Basi_Enerji', data=son_tur, palette=colors)
        axes[0, 1].set_title('Fiziksel Model İspatı: Metre Başına Enerji Tüketimi', fontsize=16, fontweight='bold')
        axes[0, 1].set_ylabel('Enerji Birimi / 1 Metre', fontsize=12)
        axes[0, 1].set_xlabel('')
        # Çubukların üzerine değerleri yaz
        for i, v in enumerate(son_tur['Metre_Basi_Enerji']):
            axes[0, 1].text(i, v + 0.001, f"{v:.4f}", ha='center', fontweight='bold', fontsize=12)

        # --- GRAFİK 3: Rüzgar ve Mesafe Korelasyonu ---
        sns.scatterplot(ax=axes[1, 0], x='Mesafe_Metre', y='Enerji_Tuketimi', hue='Drone_Tipi', 
                        size='Gorev_Sayisi', sizes=(200, 600), data=son_tur, palette=colors)
        axes[1, 0].set_title('Mesafe, Enerji ve Görev Yükü Korelasyonu', fontsize=16, fontweight='bold')
        axes[1, 0].set_xlabel('Toplam Uçuş Mesafesi (Metre)', fontsize=12)
        axes[1, 0].set_ylabel('Toplam Harcanan Enerji', fontsize=12)
        axes[1, 0].legend(title='Drone Tipi', fontsize=11, title_fontsize=12)

        # --- GRAFİK 4: Sürü İş Yükü (Donut Chart) ---
        # Kim ne kadar yük taşıdı?
        axes[1, 1].pie(son_tur['Gorev_Sayisi'], labels=son_tur['Drone_Tipi'], autopct='%1.1f%%', 
                       startangle=140, colors=colors, textprops={'fontsize': 14, 'weight': 'bold'}, 
                       wedgeprops={'edgecolor': 'white', 'linewidth': 3})
        # Ortayı delerek Donut yap
        centre_circle = plt.Circle((0,0),0.60,fc='white')
        axes[1, 1].add_artist(centre_circle)
        axes[1, 1].set_title('Sürü Zekası Toplam Hedef Paylaşımı', fontsize=16, fontweight='bold')

        plt.tight_layout(pad=3.0)
        plt.savefig('V2_operasyon_raporu.png', dpi=300, bbox_inches='tight')
        print("\n✅ [BAŞARILI] Mükemmel V2.0 raporu 'V2_operasyon_raporu.png' olarak oluşturuldu!")
        plt.show()

    except Exception as e:
        print(f"Hata oluştu: {e}")

if __name__ == "__main__":
    v2_kompleks_analiz_ciz()