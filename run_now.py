import traceback
from youtube_manager import YouTubeManager
from ai_engine import AIEngine
import config
import os

def force_start():
    print("\n🔥 MANUEL BAŞLATMA MODU AKTİF!")
    print("-----------------------------------")
    
    try:
        # 1. Hazırlık
        print("1️⃣  Sistemler Kontrol Ediliyor...")
        if not os.path.exists(config.CLIENT_SECRETS_FILE):
            raise FileNotFoundError(f"HATA: '{config.CLIENT_SECRETS_FILE}' dosyası bulunamadı! Google Cloud'dan indirip klasöre at.")
            
        yt_manager = YouTubeManager() # İlk çalışmada tarayıcı açıp izin isteyecek
        ai_bot = AIEngine()
        
        # 2. Trend Bulma
        print("\n2️⃣  YouTube Trendleri Taranıyor...")
        # İstersen manuel bir konu da verebilirsin. Otomatik için aşağıyı kullan:
        trend_topic = yt_manager.get_top_trend(region_code="TR") 
        # Test için manuel konu istersen üsttekini sil, şunu aç: 
        # trend_topic = "Yapay Zeka Geleceği" 
        
        print(f"   🎯 Hedef Konu: {trend_topic}")
        
        # 3. İçerik Üretimi
        print("\n3️⃣  Yapay Zeka İçerik Üretiyor (GPT-4 + SDXL + SVD)...")
        script_data = ai_bot.generate_script_and_prompts(trend_topic)
        
        print(f"   📝 Başlık Seçildi: {script_data['title']}")
        print("   🎥 Video render ediliyor (GPU'nuzun gücüne göre 2-5 dk sürebilir)...")
        
        video_path = ai_bot.create_content(script_data)
        print(f"   ✅ Video Hazır: {video_path}")
        
        # 4. Yükleme
        print("\n4️⃣  YouTube'a Yükleniyor...")
        yt_manager.upload_video(
            file_path=video_path, 
            title=script_data["title"], 
            description=script_data["description"],
            tags=script_data["tags"]
        )
        
        print("\n🎉 TEBRİKLER! İLK VİDEON YAYINDA!")
        print("Kanalını kontrol edebilirsin.")
        
    except Exception as e:
        print(f"\n❌ BİR HATA OLUŞTU:")
        print(e)
        traceback.print_exc()

if __name__ == "__main__":
    force_start()