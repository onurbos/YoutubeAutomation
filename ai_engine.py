import torch
from diffusers import StableVideoDiffusionPipeline, AutoPipelineForText2Image
from diffusers.utils import export_to_video
import google.generativeai as genai
from gtts import gTTS
from moviepy.editor import *
import config
import json
import os
import gc

class AIEngine:
    def __init__(self):
        # --- GEMINI BAĞLANTISI ---
        print("🌍 Google Gemini (Ücretsiz) Bağlanıyor...")
        genai.configure(api_key=config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        
        # --- MODEL YÜKLEME AYARLARI ---
        self.local_cache_dir = os.path.join(os.getcwd(), "ai_models_cache")
        os.makedirs(self.local_cache_dir, exist_ok=True)
        
        print(f"🧠 AI Modelleri Yükleniyor... (RTX 3050 Ti - 4GB Modu)")

        # 1. Text-to-Image (SDXL Turbo)
        print("   -> SDXL Modeli hazırlanıyor...")
        self.t2i = AutoPipelineForText2Image.from_pretrained(
            "stabilityai/sdxl-turbo", 
            torch_dtype=torch.float16, 
            variant="fp16",
            cache_dir=self.local_cache_dir
        )
        # SDXL için bu ayarlar çalışır ve hafızayı rahatlatır
        self.t2i.enable_sequential_cpu_offload()
        self.t2i.enable_vae_slicing()

        # 2. Image-to-Video (SVD)
        print("   -> SVD Modeli hazırlanıyor...")
        self.svd = StableVideoDiffusionPipeline.from_pretrained(
            "stabilityai/stable-video-diffusion-img2vid-xt",
            torch_dtype=torch.float16,
            variant="fp16",
            cache_dir=self.local_cache_dir
        )
        # HATA DÜZELTME: SVD için sadece bunu kullanıyoruz.
        # Bu komut modeli parça parça RAM'den GPU'ya taşır. 4GB için hayati önem taşır.
        self.svd.enable_sequential_cpu_offload()

    def generate_script_and_prompts(self, topic):
        print(f"📝 '{topic}' için Gemini ile senaryo yazılıyor...")
        
        prompt = f"""
        Konu: '{topic}'
        Bu konu hakkında bir YouTube Shorts videosu hazırlayacağız. 
        Bana SADECE geçerli bir JSON formatında çıktı ver. Başka hiçbir açıklama yazma.
        
        Kurallar:
        1. "title": Maksimum 60 karakter, merak uyandıran başlık.
        2. "description": Videoyu özetleyen, #shorts içeren açıklama.
        3. "tags": 10-15 adet anahtar kelime listesi.
        4. "scenes": 3 sahneli görsel ve seslendirme akışı.
        
        İstenen JSON Formatı:
        {{
            "title": "...",
            "description": "...",
            "tags": ["tag1", "tag2"],
            "scenes": [
                {{"text": "...", "visual_prompt": "..."}},
                {{"text": "...", "visual_prompt": "..."}},
                {{"text": "...", "visual_prompt": "..."}}
            ]
        }}
        Dil: Türkçe (visual_prompt İngilizce olsun).
        """
        
        try:
            response = self.model.generate_content(prompt)
            text_response = response.text
            clean_json = text_response.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_json)
        except Exception as e:
            print(f"HATA: Gemini yanıtı okunamadı. Yedek senaryo.")
            return {
                "title": f"{topic}",
                "description": f"{topic} #shorts",
                "tags": ["shorts", topic],
                "scenes": [
                    {"text": f"{topic} hakkında bilinmeyenler.", "visual_prompt": f"cinematic shot of {topic}, 4k"},
                    {"text": "Detaylar çok şaşırtıcı.", "visual_prompt": f"macro shot of {topic}, detailed"},
                    {"text": "Takipte kalın.", "visual_prompt": "subscribe button neon style"}
                ]
            }

    def create_content(self, script_data):
        clips = []
        
        for i, scene in enumerate(script_data["scenes"]):
            print(f"🎬 Sahne {i+1} hazırlanıyor... (Sabırla bekleyin, işlem yavaş olabilir)")
            
            # Bellek Temizliği
            torch.cuda.empty_cache()
            gc.collect()

            # 1. Görsel
            img = self.t2i(
                prompt=scene["visual_prompt"], num_inference_steps=1, guidance_scale=0.0
            ).images[0]
            # 4GB VRAM için boyutu optimize ettik
            img = img.resize((512, 896)) 

            # 2. Video
            # decode_chunk_size=1 -> EN DÜŞÜK AYAR (4GB DOSTU)
            frames = self.svd(
                img, 
                decode_chunk_size=1,
                motion_bucket_id=127,
                fps=7,
                num_inference_steps=10, 
                generator=torch.manual_seed(42)
            ).frames[0]
            
            video_path = os.path.join(config.OUTPUT_DIR, f"clip_{i}.mp4")
            export_to_video(frames, video_path, fps=7)

            # 3. Ses
            tts = gTTS(text=scene["text"], lang="tr")
            audio_path = os.path.join(config.OUTPUT_DIR, f"audio_{i}.mp3")
            tts.save(audio_path)

            # 4. Birleştirme
            v_clip = VideoFileClip(video_path)
            a_clip = AudioFileClip(audio_path)
            v_clip = v_clip.loop(duration=a_clip.duration)
            v_clip = v_clip.set_audio(a_clip)
            clips.append(v_clip)

        print("🔨 Final render alınıyor...")
        final_video = concatenate_videoclips(clips, method="compose")
        output_filename = os.path.join(config.OUTPUT_DIR, "ready_to_upload.mp4")
        final_video.write_videofile(
            output_filename, fps=24, codec="libx264", audio_codec="aac"
        )
        
        final_video.close()
        for clip in clips:
            clip.close()

        return output_filename