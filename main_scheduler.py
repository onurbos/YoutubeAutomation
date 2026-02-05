# main_scheduler.py
import schedule
import time
import traceback
from youtube_manager import YouTubeManager
from ai_engine import AIEngine
import config

def job():
    print("\n⏰ ZAMANLANMIŞ GÖREV BAŞLADI!")
    try:
        # 1. Motorları Başlat (Her seferinde taze)
        yt_manager = YouTubeManager()
        ai_bot = AIEngine()
        
        # 2. Trendi Çek
        trend = yt_manager.get_top_trend(region_code="TR")
        
        # 3. İçeriği Üret
        script_data = ai_bot.generate_script_and_prompts(trend)
        video_path = ai_bot.create_content(script_data)
        
        # 4. Yükle
        title = script_data["title"]
        desc = script_data["description"]
        tags = script_data["tags"]
        
        yt_manager.upload_video(video_path, title, desc, tags)
        
        print("✅ GÖREV BAŞARIYLA TAMAMLANDI. Bir sonraki zamana kadar uyuyor...")
        
    except Exception as e:
        print(f"❌ HATA OLUŞTU: {e}")
        traceback.print_exc()

# --- ZAMANLAMA AYARLARI ---
# Günde 2 kere çalışsın
schedule.every().day.at("11:00").do(job)
schedule.every().day.at("19:00").do(job)

# Test için hemen bir kere çalıştır (İstersen bu satırı yorum satırı yap)
# job() 

if __name__ == "__main__":
    print("🤖 AutoTuber Sistemi Devrede. Zamanlayıcı Bekleniyor...")
    while True:
        schedule.run_pending()
        time.sleep(60) # Her dakika kontrol et