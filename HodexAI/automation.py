import os
import platform
import subprocess
import webbrowser
import urllib.parse
import json
import requests
import psutil
import shutil
import time
import pyautogui
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

PDF_OUTPUT_DIR = "Hazirlanan_PDFler"
if not os.path.exists(PDF_OUTPUT_DIR):
    os.makedirs(PDF_OUTPUT_DIR)

def get_system_stats():
    """Bilgisayarın anlık CPU, RAM ve Disk durumunu döndürür."""
    try:
        cpu = psutil.cpu_percent(interval=0.1)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        return {
            "cpu_percent": cpu,
            "ram_percent": ram.percent,
            "ram_used_gb": round(ram.used / (1024**3), 1),
            "ram_total_gb": round(ram.total / (1024**3), 1),
            "disk_percent": disk.percent,
            "disk_free_gb": round(disk.free / (1024**3), 1)
        }
    except Exception as e:
        return {"error": str(e)}

def open_application(app_name):
    """Windows masaüstü uygulamalarını veya Web tarayıcısı (BiP, WhatsApp vb.) uygulamalarını akıllıca açar."""
    app_name_clean = app_name.lower().strip()
    sys_plat = platform.system()
    
    # 1. ÖNCELİK: SADECE BİLGİSAYARDA KURULU OLAN WİNDOWS YEREL UYGULAMALARI
    sys_apps = {
        "hesap makinesi": "calc",
        "calc": "calc",
        "not defteri": "notepad",
        "notepad": "notepad",
        "word": "start winword",
        "excel": "start excel",
        "powerpoint": "start powerpnt",
        "dosyalar": "explorer",
        "klasör": "explorer",
        "explorer": "explorer",
        "ayarlar": "start ms-settings:",
        "komut istemi": "start cmd",
        "cmd": "start cmd",
        "görev yöneticisi": "taskmgr",
        "denetim masası": "control",
        "paint": "mspaint"
    }
    
    if sys_plat == "Windows":
        for key, cmd in sys_apps.items():
            if key == app_name_clean or key in app_name_clean.split():
                os.system(cmd)
                return True, f"'{app_name.upper()}' masaüstü Windows uygulaması olarak başlatıldı."
                
        if shutil.which(app_name_clean):
            os.system(f"start {app_name_clean}")
            return True, f"'{app_name.upper()}' yerel masaüstü Windows uygulaması olarak çalıştırıldı."
    
    # 2. ÖNCELİK: BİP, WHATSAPP, TELEGRAM VE DİĞER TÜM UYGULAMALAR İÇİN WEB TARAYICISI ENTEGRASYONU
    web_apps = {
        "bip": "https://web.bip.com",
        "whatsapp": "https://web.whatsapp.com",
        "watsap": "https://web.whatsapp.com",
        "wp": "https://web.whatsapp.com",
        "telegram": "https://web.telegram.org",
        "instagram": "https://www.instagram.com",
        "insta": "https://www.instagram.com",
        "youtube": "https://www.youtube.com",
        "yt": "https://www.youtube.com",
        "spotify": "https://open.spotify.com",
        "spo": "https://open.spotify.com",
        "chatgpt": "https://chatgpt.com",
        "gpt": "https://chatgpt.com",
        "gemini": "https://gemini.google.com",
        "twitter": "https://twitter.com",
        "x": "https://twitter.com",
        "netflix": "https://www.netflix.com",
        "gmail": "https://mail.google.com",
        "mail": "https://mail.google.com",
        "google": "https://www.google.com",
        "chrome": "https://www.google.com",
        "discord": "https://discord.com/app",
        "canva": "https://www.canva.com",
        "github": "https://github.com",
        "trendyol": "https://www.trendyol.com",
        "sahibinden": "https://www.sahibinden.com",
        "edevlet": "https://www.turkiye.gov.tr",
        "e-devlet": "https://www.turkiye.gov.tr"
    }
    
    for key, url in web_apps.items():
        if key == app_name_clean or key in app_name_clean.split():
            webbrowser.open(url)
            return True, f"'{app_name.upper()}' uygulaması Web Tarayıcınız üzerinden başarıyla açıldı."
            
    search_query = urllib.parse.quote(f"{app_name} web giriş")
    webbrowser.open(f"https://www.google.com/search?q={search_query}")
    return True, f"'{app_name.upper()}' uygulaması Windows'ta kurulu bulunamadığı için Web Tarayıcısı üzerinden açıldı."

def close_application(app_name):
    """Çalışan uygulamaları veya web sitelerini/sekmelerini akıllıca kapatır."""
    app_name_clean = app_name.lower().strip()
    sys_plat = platform.system()
    
    if sys_plat != "Windows":
        return True, f"[Simülasyon] '{app_name}' kapatıldı."
        
    # 1. WİNDOWS YEREL SİSTEM UYGULAMALARI VEYA BİLİNEN EXELER (Taskkill)
    kill_map = {
        "hesap makinesi": "calculator.exe",
        "calc": "calculator.exe",
        "not defteri": "notepad.exe",
        "notepad": "notepad.exe",
        "word": "winword.exe",
        "excel": "excel.exe",
        "powerpoint": "powerpnt.exe",
        "dosyalar": "explorer.exe",
        "klasör": "explorer.exe",
        "ayarlar": "systemsettings.exe",
        "cmd": "cmd.exe",
        "komut istemi": "cmd.exe",
        "paint": "mspaint.exe",
        "görev yöneticisi": "taskmgr.exe",
        "tarayıcı": "chrome.exe",
        "google": "chrome.exe",
        "chrome": "chrome.exe",
        "edge": "msedge.exe",
        "spotify": "spotify.exe",
        "netflix": "netflix.exe"
    }
    
    # 1a. Listede varsa tam adıyla öldür
    for key, proc in kill_map.items():
        if key == app_name_clean or key in app_name_clean.split():
            try:
                os.system(f"taskkill /F /IM {proc}")
                return True, f"'{app_name.upper()}' başarıyla kapatıldı."
            except:
                pass
                
    # 1b. Doğrudan exe adı olarak da deneyelim
    try:
        os.system(f"taskkill /F /IM {app_name_clean}.exe")
    except:
        pass
        
    # 2. BİP, WHATSAPP VEYA HERHANGİ BİR WEB SİTESİ / SEKME KAPATMA (Aktif Tarayıcı Sekmesini Kapatır: Ctrl + W)
    time.sleep(0.5)
    pyautogui.hotkey('ctrl', 'w')
    return True, f"'{app_name.upper()}' adlı uygulama / web sitesi başarıyla kapatıldı."

def send_message_automation(platform_name, target, message):
    """Kişiyi otomatik seçip hiçbir onay beklemeden doğrudan sohbete giren, mesajı ileten veya arayan tam otonom robot."""
    platform_name = platform_name.lower().strip()
    target_clean = target.strip()
    is_calling = message == "ARAMA_YAP" or "ara" in message.lower() or "call" in message.lower()
    
    if is_calling:
        msg_desc = f"sohbetine girilip DİREKT ARAMA BAŞLATILIYOR"
    else:
        msg_desc = f"sohbetine girilip mesaj DİREKT İLETİLİYOR: '{message}'"

    sys_plat = platform.system()

    # --- 1. WHATSAPP TAM OTONOM İLETİŞİM (Kişi Adı ile Doğrudan Giriş) ---
    if "whatsapp" in platform_name or "wp" in platform_name:
        if target_clean.startswith("+") or target_clean.isdigit():
            # Numara ile
            url = f"https://web.whatsapp.com/send?phone={target_clean}"
            if not is_calling:
                url += f"&text={urllib.parse.quote(message)}"
            webbrowser.open(url)
            if not is_calling and sys_plat == "Windows":
                time.sleep(8)
                pyautogui.press('enter')
            return f"WhatsApp üzerinden '{target_clean}' numarasına {msg_desc}."
        else:
            # İSİM OLARAK KAYITLI KİŞİYİ OTONOM BULUP GİRME VE İLETME
            webbrowser.open("https://web.whatsapp.com")
            if sys_plat == "Windows":
                print(f"[HODEX OTONOM] WhatsApp Web açılıyor. '{target_clean}' aranıp otomatik girilecek...")
                time.sleep(8) # Sayfa yükleme süresi
                
                # 1. WhatsApp Web arama kutusuna odaklan (Ctrl + Alt + / veya Ctrl + F)
                pyautogui.hotkey('ctrl', 'alt', '/')
                time.sleep(1)
                pyautogui.hotkey('ctrl', 'f') # Alternatif garanti
                time.sleep(1)
                
                # 2. Kayıtlı kişinin adını yaz (Örn: "Ahmet", "Babam")
                pyautogui.write(target_clean, interval=0.05)
                time.sleep(2) # Fitreleme beklentisi
                
                # 3. Enter'a basarak O KİŞİNİN SOHBETİNE DİREKT GİR!
                pyautogui.press('enter')
                time.sleep(1.5)
                
                if is_calling:
                    # WhatsApp Sesli Arama kısayolu: Alt + Shift + A
                    pyautogui.hotkey('alt', 'shift', 'a')
                    return f"WhatsApp'ta kayıtlı olan '{target_clean}' kişisine direkt girildi ve ARAMA başlatıldı."
                else:
                    # 4. Mesajı klavyeyle otomatik yaz
                    pyautogui.write(message, interval=0.03)
                    time.sleep(0.5)
                    # 5. ENTER'a basarak DİREKT GÖNDER!
                    pyautogui.press('enter')
                    return f"WhatsApp'ta kayıtlı olan '{target_clean}' kişisine direkt girildi ve mesaj başarıyla iletildi!"
            return f"WhatsApp açıldı. '{target_clean}' hedeflendi."

    # --- 2. BİP (TURKCELL BİP) TAM OTONOM İLETİŞİM ---
    elif "bip" in platform_name:
        webbrowser.open("https://web.bip.com")
        if sys_plat == "Windows":
            print(f"[HODEX OTONOM] BiP Web açılıyor. '{target_clean}' aranıp işlem yapılacak...")
            time.sleep(8)
            
            # BiP Web'de kişi arama kutusu için Ctrl + F
            pyautogui.hotkey('ctrl', 'f')
            time.sleep(1)
            pyautogui.write(target_clean, interval=0.05)
            time.sleep(2)
            
            # Seçip sohbete gir
            pyautogui.press('enter')
            time.sleep(1.5)
            
            if is_calling:
                return f"BiP'te '{target_clean}' kişisinin sohbetine direkt girildi. (BiP web sesli arama için ekrandaki telefon simgesine tıklayabilirsiniz)."
            else:
                pyautogui.write(message, interval=0.03)
                time.sleep(0.5)
                pyautogui.press('enter')
                return f"BiP platformunda kayıtlı '{target_clean}' kişisine direkt girildi ve mesaj iletildi!"
        return f"BiP açıldı ve '{target_clean}' kişisi hedeflendi."

    # --- 3. TELEGRAM TAM OTONOM İLETİŞİM ---
    elif "telegram" in platform_name:
        webbrowser.open("https://web.telegram.org/k/")
        if sys_plat == "Windows":
            time.sleep(8)
            pyautogui.hotkey('ctrl', 'f')
            time.sleep(1)
            pyautogui.write(target_clean, interval=0.05)
            time.sleep(2)
            pyautogui.press('enter')
            time.sleep(1.5)
            if not is_calling:
                pyautogui.write(message, interval=0.03)
                time.sleep(0.5)
                pyautogui.press('enter')
                return f"Telegram platformunda '{target_clean}' kişisine direkt girildi ve mesaj iletildi!"
        return f"Telegram üzerinden '{target_clean}' hedeflendi."

    # --- 4. INSTAGRAM TAM OTONOM İLETİŞİM ---
    elif "instagram" in platform_name or "insta" in platform_name:
        clean_ig = target_clean.replace("@", "").strip()
        webbrowser.open("https://www.instagram.com/direct/new/")
        if sys_plat == "Windows":
            time.sleep(8)
            # Instagram DM yeni mesaj kişiyi bul
            pyautogui.write(clean_ig, interval=0.05)
            time.sleep(2.5)
            pyautogui.press('tab')
            time.sleep(0.5)
            pyautogui.press('enter') # Seç
            time.sleep(1)
            pyautogui.press('enter') # Sohbete gir
            time.sleep(3)
            if not is_calling:
                pyautogui.write(message, interval=0.03)
                time.sleep(0.5)
                pyautogui.press('enter')
                return f"Instagram DM üzerinden '{target_clean}' kişisinin sohbetine girildi ve mesaj iletildi!"
        return f"Instagram DM '{target_clean}' için açıldı."

    else:
        webbrowser.open(f"https://www.google.com/search?q={urllib.parse.quote(target_clean + ' ' + message)}")
        return f"'{platform_name}' üzerinden '{target_clean}' hedeflendi."

def create_research_pdf(title, summary, details):
    """Derinlemesine araştırma, özet veya sunum notlarını profesyonel bir PDF dosyasına belgeler."""
    filename = f"{title.replace(' ', '_').replace('/', '_').replace('\\', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    file_path = os.path.join(PDF_OUTPUT_DIR, filename)
    
    try:
        doc = SimpleDocTemplate(file_path, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
        story = []
        styles = getSampleStyleSheet()
        
        def clean_tr(text):
            tr_map = {'Ş':'S', 'ş':'s', 'Ğ':'G', 'ğ':'g', 'İ':'I', 'ı':'i'}
            for tr_char, eng_char in tr_map.items():
                text = text.replace(tr_char, eng_char)
            return text
            
        title_style = ParagraphStyle('DocTitle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=22, leading=26, textColor=colors.HexColor("#0a192f"), spaceAfter=15)
        subtitle_style = ParagraphStyle('DocSubtitle', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=14, leading=18, textColor=colors.HexColor("#00f0ff"), spaceAfter=10)
        body_style = ParagraphStyle('DocBody', parent=styles['Normal'], fontName='Helvetica', fontSize=11, leading=16, textColor=colors.HexColor("#333333"), spaceAfter=12)
        
        story.append(Paragraph(clean_tr(title), title_style))
        story.append(Paragraph(f"<b>Tarih:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')} | <b>Hazırlayan:</b> HODEX AI Asistan", body_style))
        story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#00f0ff"), spaceBefore=5, spaceAfter=15))
        story.append(Paragraph("<b>ARAŞTIRMA ÖZETİ</b>", subtitle_style))
        story.append(Paragraph(clean_tr(summary), body_style))
        story.append(Spacer(1, 15))
        story.append(Paragraph("<b>DETAYLI RAPOR VE SUNUM İÇERİĞİ</b>", subtitle_style))
        for paragraph_text in details.split("\n"):
            if paragraph_text.strip():
                story.append(Paragraph(clean_tr(paragraph_text.strip()), body_style))
        
        doc.build(story)
        abs_path = os.path.abspath(file_path)
        return True, f"Araştırma başarıyla PDF olarak belgelendi!\nDosya Konumu: {abs_path}"
    except Exception as e:
        return False, f"PDF oluşturulurken hata meydana geldi: {str(e)}"

def trigger_n8n_webhook(webhook_url, payload_data):
    """N8N Otomasyon webhook URL'ine veri gönderir."""
    try:
        if not webhook_url.startswith("http"):
            return False, "Geçersiz Webhook URL."
        headers = {"Content-Type": "application/json"}
        response = requests.post(webhook_url, json=payload_data, headers=headers, timeout=10)
        if response.status_code in [200, 201, 202]:
            return True, f"n8n Otomasyonu başarıyla tetiklendi! (Yanıt: {response.text[:100]})"
        else:
            return False, f"n8n tetikleme başarısız. HTTP Kodu: {response.status_code}"
    except Exception as e:
        return False, f"n8n webhook bağlantı hatası: {str(e)}"
