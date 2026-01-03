import streamlit as st
from youtube_transcript_api import YouTubeTranscriptApi
from google import genai
import os
import re
from dotenv import load_dotenv

# .env dosyasını yükle (Yerel çalışma için)
load_dotenv()

# --- API ANAHTARI KONTROLÜ ---
# Önce Streamlit Secrets'a bak, yoksa çevre değişkenine (.env) bak
if "GEMINI_API_KEY" in st.secrets:
    API_KEY = st.secrets["GEMINI_API_KEY"]
else:
    API_KEY = os.getenv("GEMINI_API_KEY")

# Gemini istemcisini başlat
client = genai.Client(api_key=API_KEY)

# Sayfa Yapılandırması
st.set_page_config(page_title="🏋️ Calisthenics Özetleyici", page_icon="📝", layout="centered")

# --- FONKSİYONLAR ---

def get_transcript(video_url):
    """YouTube videosundan altyazıları çeker."""
    ytt_api = YouTubeTranscriptApi()
    try:
        # Video ID ayıklama
        if "v=" in video_url:
            video_id = video_url.split("v=")[1].split("&")[0]
        elif "youtu.be/" in video_url:
            video_id = video_url.split("youtu.be/")[1]
        else:
            video_id = video_url
        
        # Altyazıları çek (Türkçe ve İngilizce dillerini dene)
        transcript_list = ytt_api.fetch(video_id, languages=['tr', 'en'])
        full_text = " ".join([snippet.text for snippet in transcript_list])
        return full_text
    except Exception as e:
        return f"Hata: Altyazılar alınamadı. (Detay: {str(e)})"

def summarize_with_gemini(text):
    """Gemini API kullanarak metni özetler."""
    prompt = f"""
    Sen spor bilimleri ve calisthenics konusunda uzman bir içerik editörüsün. Aşağıdaki YouTube videosu transkriptini, 
    konuya hakim birine içeriği aktarıyormuş gibi bilgilendirici ve akıcı bir dille özetle.
    
    Önemli teknik detayları, antrenman metodolojilerini veya form ipuçlarını atlama. 
    Kesinlikle liste yapısı, madde işaretleri, kalın yazılar veya başlıklar kullanma. 
    Sadece birbirine bağlanan, mantıklı bir akışı olan paragraflar kullan. 
    
    Metin: {text}
    """
    try:
        # Model ismini güncelledim (gemini-2.5-flash şu an en hızlısı)
        response = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Özetleme hatası oluştu: {str(e)}"

# --- ARAYÜZ (UI) ---
st.title("🏋️ Calisthenics Video Özetleyici")
st.markdown("YouTube video linkini girin, uzman gözüyle hazırlanmış özetinizi saniyeler içinde alın.")

# Kullanıcı girişi
url = st.text_input("YouTube Video URL", placeholder="https://www.youtube.com/watch?v=...")

if st.button("Özeti Oluştur"):
    if url:
        with st.spinner("📚 Önce altyazılar okunuyor, ardından Gemini analiz ediyor..."):
            # 1. Altyazıları Çek
            raw_text = get_transcript(url)
            
            if "Hata:" in raw_text:
                st.error(raw_text)
            else:
                # 2. Özetle
                summary = summarize_with_gemini(raw_text)
                
                # 3. Sonucu Göster
                st.success("Özet Hazır!")
                st.markdown("---")
                st.write(summary)
                st.markdown("---")
                
                # 4. İndirme Butonu
                st.download_button(
                    label="📄 Özeti İndir (.txt)",
                    data=summary,
                    file_name="video_ozeti.txt",
                    mime="text/plain"
                )
    else:
        st.warning("Lütfen geçerli bir YouTube linki yapıştırın.")

# Alt bilgi
st.caption("Not: Video altyazılarının (CC) açık olması gerekmektedir.")