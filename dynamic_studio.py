import torch
from diffusers import StableVideoDiffusionPipeline, AutoPipelineForText2Image
from diffusers.utils import load_image, export_to_video
from gtts import gTTS
from moviepy.editor import *
import random
import os

# --- AYARLAR ---
OUTPUT_DIR = "./output_clips"
os.makedirs(OUTPUT_DIR, exist_ok=True)

class AIDirector:
    """
    Bu sınıf konuyu analiz eder ve görsel stilin ne olacağına karar verir.
    """
    def __init__(self):
        # Basit stil kütüphanesi (Bunu LLM ile daha akıllı yapabilirsin)
        self.styles = {
            "news": "documentary style, 4k, ultra realistic, news footage",
            "tech": "cyberpunk, neon lights, futuristic laboratory, 3d render, unreal engine 5",
            "horror": "dark atmosphere, foggy, cinematic lighting, scary, thriller movie scene",
            "cartoon": "pixar style, vivid colors, 3d animation, cute",
            "history": "vintage photo, sepia, 1900s style, grainy film texture"
        }

    def get_style_prompt(self, topic, category="general"):
        """Konuya uygun stili seçip promptu zenginleştirir."""
        base_style = self.styles.get(category, "cinematic, highly detailed, 8k")
        return f"{topic}, {base_style}, high quality, masterpiece"

class ProductionStudio:
    def __init__(self):
        print("🎬 Stüdyo hazırlanıyor (Modeller VRAM'e yükleniyor)...")
        
        # 1. Text-to-Image Modeli (SDXL Turbo - Hızlı resim üretimi için)
        self.t2i_pipe = AutoPipelineForText2Image.from_pretrained(
            "stabilityai/sdxl-turbo", 
            torch_dtype=torch.float16, 
            variant="fp16"
        )
        self.t2i_pipe.to("cuda")

        # 2. Image-to-Video Modeli (SVD - Resmi videoya çevirmek için)
        self.svd_pipe = StableVideoDiffusionPipeline.from_pretrained(
            "stabilityai/stable-video-diffusion-img2vid-xt", 
            torch_dtype=torch.float16, 
            variant="fp16"
        )
        self.svd_pipe.to("cuda")
        
        # CPU Offload (VRAM yetmezse devreye girer, hız düşer ama çökmez)
        # self.svd_pipe.enable_model_cpu_offload() 

    def create_scene(self, prompt, scene_id):
        print(f"🎥 Sahne {scene_id} çekiliyor: '{prompt}'")
        
        # A. Resmi Oluştur
        image = self.t2i_pipe(prompt=prompt, num_inference_steps=2, guidance_scale=0.0).images[0]
        image = image.resize((1024, 576)) # 16:9 formatı
        image_path = os.path.join(OUTPUT_DIR, f"scene_{scene_id}.png")
        image.save(image_path)
        
        # B. Resmi Videoya Dönüştür (Hareket Ekle)
        print(f"   --> Harekete geçiriliyor (SVD)...")
        frames = self.svd_pipe(image, decode_chunk_size=8, generator=torch.manual_seed(42)).frames[0]
        
        video_path = os.path.join(OUTPUT_DIR, f"scene_{scene_id}.mp4")
        export_to_video(frames, video_path, fps=7) # SVD genelde düşük FPS verir
        return video_path

    def generate_audio(self, text, filename="voiceover.mp3"):
        tts = gTTS(text=text, lang='tr')
        tts.save(filename)
        return filename

    def assemble_final_video(self, video_clips, audio_path, output_filename="final_dynamic.mp4"):
        print("✂️ Kurgu yapılıyor...")
        
        # Ses dosyasını al
        audio = AudioFileClip(audio_path)
        
        # Video kliplerini birleştir
        clips = []
        for v_path in video_clips:
            clip = VideoFileClip(v_path)
            # SVD videoları kısa olduğu için (2-3 sn), gerekirse yavaşlatma veya loop yapılabilir
            # Burada crossfade efekti ekliyoruz
            clips.append(clip.crossfadein(0.5))
            
        final_video = concatenate_videoclips(clips, method="compose")
        
        # Videoyu ses süresine göre ayarla (Loop veya kesme)
        if final_video.duration < audio.duration:
            # Video kısaysa loop yap
            loop_count = int(audio.duration / final_video.duration) + 1
            final_video = final_video.loop(n=loop_count)
            
        final_video = final_video.set_duration(audio.duration)
        final_video = final_video.set_audio(audio)
        
        final_video.write_videofile(output_filename, fps=24, codec="libx264")
        print(f"✅ Dinamik Video Hazır: {output_filename}")

# --- SENARYO AKIŞI ---
if __name__ == "__main__":
    director = AIDirector()
    studio = ProductionStudio()
    
    # Simüle edilmiş trend veri (Normalde API'den gelir)
    konu = "Yapay Zeka Robotları"
    kategori = "tech" # tech, horror, news, cartoon...
    
    senaryo_metni = "Gelecekte robotlar hayatımızın her alanında olacak. Peki ya kontrolden çıkarlarsa? İşte o zaman kaos başlar."
    
    # Sahne listesi (Normalde LLM her cümle için ayrı görsel prompt üretir)
    sahneler_promptlari = [
        director.get_style_prompt("Futuristic robot face close up, glowing red eyes", kategori),
        director.get_style_prompt("Robots walking in a destroyed city, smoke", kategori),
        director.get_style_prompt("Human holding hand with a robot, hope", kategori)
    ]
    
    # 1. Seslendirme
    ses_dosyasi = studio.generate_audio(senaryo_metni)
    
    # 2. Videoları Üret
    video_dosyalari = []
    for i, prompt in enumerate(sahneler_promptlari):
        v_path = studio.create_scene(prompt, i)
        video_dosyalari.append(v_path)
        
    # 3. Birleştir
    studio.assemble_final_video(video_dosyalari, ses_dosyasi)