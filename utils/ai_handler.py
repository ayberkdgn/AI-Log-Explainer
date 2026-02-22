import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

# API Yapılandırması
genai.configure(api_key="AIzaSyANX5VNHh4uAvS4ZIAmwX94VzyrYNwdicQ") 
# Mevcut satırı şununla değiştirin:
model = genai.GenerativeModel('gemini-flash-latest')

def get_ai_explanation(log_message):
    prompt = f"""
    Sen uzman bir yazılım mühendisisin. Aşağıdaki hata logunu analiz et:
    Hata: {log_message}
    
    Lütfen şu formatta cevap ver:
    1. Hatanın Özeti: (Kısa ve net)
    2. Olası Nedenler: (Madde madde)
    3. Çözüm Önerisi: (Adım adım ve örnek kod varsa ekleyerek)
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"AI Analizi sırasında bir hata oluştu: {str(e)}"