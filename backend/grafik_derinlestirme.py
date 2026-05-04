import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def derin_analiz_raporu():
    try:
        column_names = ['Drone_ID', 'Gorev_Sayisi', 'Mesafe_Metre', 'Enerji_Tuketimi']
        df = pd.read_csv('analiz_raporu.csv', names=column_names)
        
        # Sadece son simülasyonu alıyoruz
        son_tur = df.tail(3).copy()
        
        # YENİ METRİK: Enerji Verimliliği (Mesafe / Enerji)
        # 1 birim enerji ile kaç metre gidebildi?
        son_tur['Verimlilik_Skoru'] = son_tur['Mesafe_Metre'] / son_tur['Enerji_Tuketimi']
        
        # YENİ METRİK: Birim Maliyet (Enerji / Mesafe)
        # 1 metre gitmek için ne kadar enerji harcadı? (Rüzgarın kanıtı)
        son_tur['Birim_Maliyet'] = son_tur['Enerji_Tuketimi'] / (son_tur['Mesafe_Metre'] / 100)

        sns.set_theme(style="white")
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('YAPAY ZEKA OPERASYONEL KARAR VE VERİMLİLİK KANITLARI', fontsize=20, fontweight='bold', color='#2c3e50')

        # --- 1. GÖREV DAĞILIMI (ADALET ANALİZİ) ---
        # Yapay zekanın işi nasıl paylaştırdığını gösterir
        sns.barplot(ax=axes[0, 0], x='Drone_ID', y='Gorev_Sayisi', data=son_tur, palette='Blues_d')
        axes[0, 0].set_title('Sürü İçi Görev Paylaşımı (Adalet Denetimi)', fontsize=14)
        axes[0, 0].set_ylabel('Kurtarılan Enkaz Sayısı')

        # --- 2. ENERJİ VERİMLİLİĞİ (OPTIMIZASYON KANITI) ---
        # "Yapay zeka en kısa yolu mu seçti yoksa en az enerji harcayacağı yolu mu?"
        sns.lineplot(ax=axes[0, 1], x='Drone_ID', y='Verimlilik_Skoru', data=son_tur, marker='o', color='green', linewidth=3)
        axes[0, 1].set_title('Enerji Verimlilik Endeksi (Mesafe/Enerji)', fontsize=14)
        axes[0, 1].set_ylabel('Metre / 1 Birim Enerji')

        # --- 3. MİKRO-KLİMA DİRENCİ (FİZİKSEL MODEL KANITI) ---
        # Birim mesafedeki enerji tüketimi. Çubuklar farklıysa rüzgarın etkisi ispatlanır.
        sns.barplot(ax=axes[1, 0], x='Drone_ID', y='Birim_Maliyet', data=son_tur, palette='Reds_d')
        axes[1, 0].set_title('Birim Mesafe Maliyeti (Rüzgar Direnci Analizi)', fontsize=14)
        axes[1, 0].set_ylabel('100 Metre Başına Enerji Kaybı')

        # --- 4. OPERASYONEL TAMAMLAMA (PASTA GRAFİĞİ) ---
        colors = ['#ff9999','#66b3ff','#99ff99']
        axes[1, 1].pie(son_tur['Gorev_Sayisi'], labels=[f'Drone {int(i)}' for i in son_tur['Drone_ID']], 
                       autopct='%1.1f%%', explode=[0.05]*3, shadow=True, startangle=140, colors=colors)
        axes[1, 1].set_title('Toplam Sürü İş Yükü Oranı', fontsize=14)

        plt.tight_layout(pad=4.0)
        plt.savefig('yapay_zeka_kanit_raporu_detayli.png', dpi=300)
        print("\n[ANALİZ TAMAMLANDI] Detaylı rapor 'yapay_zeka_kanit_raporu_detayli.png' olarak kaydedildi.")
        plt.show()

    except Exception as e:
        print(f"Hata: {e}")

if __name__ == "__main__":
    derin_analiz_raporu()