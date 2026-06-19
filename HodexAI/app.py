import os
import json
import re
from datetime import datetime
from io import BytesIO
from flask import Flask, render_template, request, jsonify, send_from_directory, send_file
import google.generativeai as genai
from gtts import gTTS

import memory
import automation

app = Flask(__name__)
CONFIG_PATH = "config.json"

def load_config():
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[Uyarı] Config dosyası okunamadı: {e}")
    return {
        "assistant_name": "HODEX AI",
        "user_name": "Kullanıcı",
        "location": "Kayseri, Türkiye",
        "gemini_api_key": "",
        "n8n_webhooks": {},
        "preferred_browser": "chrome",
        "selected_model": "",
        "voice_type": "alpha"
    }

def save_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)

def get_available_models(api_key):
    """Google AI Studio hesabına tanımlı ve metin üretimi destekleyen tüm modelleri çeker."""
    try:
        genai.configure(api_key=api_key)
        models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        return models
    except Exception as e:
        print(f"Model listeleme hatası: {e}")
        return ["gemini-1.5-flash-latest", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]

def get_best_model_name(api_key, configured_model):
    """Kullanıcının seçtiği modeli veya API anahtarının desteklediği en iyi ilk modeli döndürür."""
    try:
        genai.configure(api_key=api_key)
        available = [m.name.replace("models/", "") for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        
        if configured_model and configured_model in available:
            return configured_model
        elif configured_model and f"models/{configured_model}" in [m.name for m in genai.list_models()]:
            return configured_model
            
        # Öncelikli tavsiye edilenler
        priorities = ["gemini-1.5-flash-latest", "gemini-1.5-flash", "gemini-1.5-pro-latest", "gemini-1.5-pro", "gemini-pro", "gemini-1.0-pro"]
        for p in priorities:
            if p in available:
                return p
                
        # Hiçbiri eşleşmezse ilk bulduğunu ver
        if available:
            return available[0]
        return "gemini-1.5-flash-latest"
    except Exception as e:
        return configured_model or "gemini-1.5-flash-latest"

@app.route("/")
def index():
    cfg = load_config()
    return render_template("index.html", config=cfg)

@app.route("/pdfs/<path:filename>")
def serve_pdf(filename):
    return send_from_directory("Hazirlanan_PDFler", filename)

def check_local_quick_command(user_query):
    """Google Gemini API kotasını harcamadan, doğrudan Windows veya Web üzerinden çalıştırılacak açma ve kapatma komutlarını yakalar."""
    q = user_query.lower().strip()
    
    # Karmaşık AI/Gemini isteği ise atla
    if any(x in q for x in ["araştır", "arastir", "pdf", "özet", "ozet", "nedir", "nasıl", "nasil", "yaz"]):
        return None, None
        
    # 1. KAPATMA / SONLANDIRMA KOMUTLARI
    close_kw = ["kapat", "kısıtla", "sonlandır", "close", "kill"]
    if any(kw in q.split() or q.endswith(kw) for kw in close_kw):
        clean_app = q
        for kw in close_kw + ["lütfen", "bana", "uygulamasını", "uygulamayı", "uygulamasi", "sitesini", "web", "tarayıcıyı", "sekmeyi"]:
            clean_app = clean_app.replace(kw, "")
        clean_app = clean_app.strip()
        if clean_app:
            return "CLOSE", clean_app
            
    # 2. AÇMA / BAŞLATMA KOMUTLARI
    open_kw = ["aç", "başlat", "baslat", "çalıştır", "open", "getir"]
    if any(kw in q.split() or q.endswith(kw) for kw in open_kw):
        clean_app = q
        for kw in open_kw + ["lütfen", "bana", "uygulamasını", "uygulamayı", "uygulamasi", "sitesini", "web", "tarayıcıdan", "üzerinden"]:
            clean_app = clean_app.replace(kw, "")
        clean_app = clean_app.strip()
        if clean_app:
            return "OPEN", clean_app
            
    # Popüler uygulama/site adlarını tek başına yazmışsa
    pop_apps = ["whatsapp", "bip", "telegram", "instagram", "youtube", "google", "chrome", "spotify", "chatgpt", "netflix", "hesap makinesi", "not defteri", "dosyalar"]
    if q in pop_apps:
        return "OPEN", q
        
    return None, None

@app.route("/api/chat", methods=["POST"])
def handle_chat():
    data = request.get_json() or {}
    user_query = data.get("query", "").strip()
    
    if not user_query:
        return jsonify({"status": "error", "message": "Boş sorgu gönderilemez."})

    # --- 1. YEREL OTOMASYON INTERCEPTOR (AÇMA VE KAPATMA İÇİNDİR - KOTAYI HARCAMAZ) ---
    cmd_type, local_app = check_local_quick_command(user_query)
    
    if cmd_type == "CLOSE":
        succ, msg = automation.close_application(local_app)
        return jsonify({
            "status": "success",
            "reply": f"Tabii ki! {msg}",
            "raw_reply": f"[CLOSE_APP: {local_app}]",
            "executed_actions": [msg],
            "active_model": "HODEX Local Core (Kota Dostu)"
        })
        
    elif cmd_type == "OPEN":
        succ, msg = automation.open_application(local_app)
        return jsonify({
            "status": "success",
            "reply": f"Tabii ki! '{local_app}' sizin için hemen açılıyor.",
            "raw_reply": f"[OPEN_APP: {local_app}]",
            "executed_actions": [msg],
            "active_model": "HODEX Local Core (Kota Dostu)"
        })

    cfg = load_config()
    api_key = cfg.get("gemini_api_key", "").strip()
    
    if not api_key or api_key == "GOOGLE_AI_STUDIO_API_KEY_BURAYA_GIRIN":
        return jsonify({
            "status": "warning", 
            "message": "API Key eksik.",
            "reply": "Hata: Lütfen 'Yapılandırma' panelinden geçerli bir Google AI Studio API Key girin."
        })

    try:
        genai.configure(api_key=api_key)
        active_model_name = get_best_model_name(api_key, cfg.get("selected_model", ""))
        
        # System Instruction (Kimlik ve Eylem Etiketleri Yönergesi)
        system_instruction = f"""
        Senin adın HODEX AI. Sen Windows işletim sisteminde çalışan, son derece güvenli, sürekli kendini geliştiren, akıllı ve yetenekli bir AI Asistansın.
        Sahibin: {cfg.get('user_name', 'Kullanıcı')}. Konum: {cfg.get('location', 'Kayseri, Türkiye')}.
        Mevcut Tarih ve Saat: {datetime.now().strftime('%d %B %Y, Saat: %H:%M')}.
        
        Sana verilen özel yetenekler (Tool Execution) vardır. Kullanıcının isteklerini yerine getirmek için aşağıdaki ÖZEL ETİKETLERİ (TAGS) yanıtının İÇİNDE kullanabilirsin. Arka plandaki Python motoru bu etiketleri algılayıp otomatik eylemleri gerçekleştirecektir:
        
        1. UYGULAMA AÇMA: Kullanıcı bilgisayarında bir uygulama açmanı isterse (Örn: not defteri, chrome, whatsapp, hesap makinesi vb.):
           [OPEN_APP: uygulama_adi]
        
        2. TAKVİME NOT ETME: Kullanıcı belirli bir tarih/saate hatırlatıcı veya etkinlik ekletmek isterse (Örn: "yarın saat 14'te toplantım var"):
           [CALENDAR: YYYY-MM-DD | HH:MM | Etkinlik Açıklaması]
        
        3. HAFIZAYA KAYDETME: Kullanıcı kendisi veya genel tercihleri hakkında bir şeyi hatırlamanı isterse (Örn: "Benim adım Emre", "Kahveyi şekersiz severim"):
           [REMEMBER: Hatırlanacak Bilgi]
        
        4. MESAJ YAZMA / ARAMA (WhatsApp, BiP, Telegram, Instagram vb.): Kullanıcı bir kişiye doğrudan mesaj yazmak veya aramak isterse:
           - Mesaj göndermek için: [MSG: platform_adi | hedef_kisi_adi | mesaj_icerigi]
           - Arama yapmak için: [MSG: platform_adi | hedef_kisi_adi | ARAMA_YAP]
           (Örn: [MSG: whatsapp | Ahmet | yarın buluşalım] veya [MSG: bip | Babam | ARAMA_YAP])
        
        5. ARAŞTIRMA YAPMA VE PDF BELGELEME: Kullanıcı geniş, uzun, karmaşık bir araştırma yapmanı, bunu özetlemeni ve PDF belgesi veya sunum haline getirmeni isterse, harika ve derinlemesine bir araştırma yazısı hazırla ve en sonuna şu etiketi ekle:
           [RESEARCH_PDF: Rapor Başlığı | Araştırmanın kısa özeti | Detaylı ve uzun sunum raporu]
        
        6. N8N OTOMASYONU TETİKLEME: Kullanıcı n8n otomasyonu çalıştır veya webhook gönder derse:
           [N8N: otomasyon_anahtari | Gonderilecek_JSON_veri_stringi]
        
        Kullanıcı sana soru sorduğunda, hem doğal, profesyonel, dostça ve sesli okunmaya uygun bir Türkçe ile yanıt ver, hem de gerekiyorsa yukarıdaki etiketleri cevabının içine ekle. Eğer sadece sohbet ediyorsa doğrudan cevapla. Her kararı akıllı bir karar mekanizması süzgecinden geçir ve kullanıcıya harika önerilerde bulun!
        """
        
        # Her model (Örn gemini-pro) native System Instruction parametresini desteklemediği veya 404 hatası
        # verebildiği için yönergeleri doğrudan KULLANICI PROMPTUNUN EN BAŞINA ekleyerek %100 uyumluluk sağlıyoruz.
        saved_memories = memory.get_all_memories()
        calendar_events = memory.get_calendar_events()
        
        mem_context = "HATIRLADIĞIN ÖZEL BİLGİLER:\n" + "\n".join([f"- {m['content']} (Tarih: {m['timestamp']})" for m in saved_memories[:10]])
        cal_context = "\n\nTAKVİMDEKİ YAKLAŞAN ETKİNLİKLER:\n" + "\n".join([f"- {c['date']} {c['time']}: {c['description']}" for c in calendar_events[:10]])
        
        full_query = f"SİSTEM BİLİNCİ VE KİMLİĞİN:\n{system_instruction}\n\n{mem_context}{cal_context}\n\nKULLANICI SORGUSU:\n{user_query}"
        
        model = genai.GenerativeModel(model_name=active_model_name)
        response = model.generate_content(full_query)
        ai_text = response.text
        
        # Eylemleri Algılama
        executed_actions = []
        
        for app_match in re.finditer(r"\[OPEN_APP:\s*(.+?)\]", ai_text):
            app_name = app_match.group(1).strip()
            succ, msg = automation.open_application(app_name)
            executed_actions.append(msg)
            
        for cal_match in re.finditer(r"\[CALENDAR:\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\]", ai_text):
            date_str = cal_match.group(1).strip()
            time_str = cal_match.group(2).strip()
            desc = cal_match.group(3).strip()
            memory.add_calendar_event(date_str, time_str, desc)
            executed_actions.append(f"Takvime eklendi: {date_str} {time_str} - {desc}")
            
        for mem_match in re.finditer(r"\[REMEMBER:\s*(.+?)\]", ai_text):
            fact = mem_match.group(1).strip()
            memory.save_memory("Özel Hatıra", fact)
            executed_actions.append(f"Hafızama kazıdım: '{fact}'")
            
        for msg_match in re.finditer(r"\[MSG:\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\]", ai_text):
            plat = msg_match.group(1).strip()
            target = msg_match.group(2).strip()
            msg_content = msg_match.group(3).strip()
            res_msg = automation.send_message_automation(plat, target, msg_content)
            executed_actions.append(res_msg)
            
        for pdf_match in re.finditer(r"\[RESEARCH_PDF:\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\]", ai_text):
            title = pdf_match.group(1).strip()
            summary = pdf_match.group(2).strip()
            details = pdf_match.group(3).strip()
            succ, pdf_msg = automation.create_research_pdf(title, summary, details)
            executed_actions.append(pdf_msg)
            
        for n8n_match in re.finditer(r"\[N8N:\s*(.+?)\s*\|\s*(.+?)\]", ai_text):
            auto_key = n8n_match.group(1).strip()
            payload_str = n8n_match.group(2).strip()
            try:
                payload = json.loads(payload_str)
            except:
                payload = {"data": payload_str}
                
            wh_url = cfg.get("n8n_webhooks", {}).get(auto_key, "")
            if not wh_url and "http" in auto_key:
                wh_url = auto_key
                
            succ, n8n_msg = automation.trigger_n8n_webhook(wh_url, payload)
            executed_actions.append(n8n_msg)
            
        # Kullanıcıya Gösterilecek Temiz Yanıt (Gizli eylem etiketlerini sileriz)
        clean_reply = re.sub(r"\[(OPEN_APP|CALENDAR|REMEMBER|MSG|RESEARCH_PDF|N8N):.*?\]", "", ai_text).strip()
        
        return jsonify({
            "status": "success",
            "reply": clean_reply,
            "raw_reply": ai_text,
            "executed_actions": executed_actions,
            "active_model": active_model_name
        })

    except Exception as e:
        err_str = str(e)
        print(f"Chat Hatası: {err_str}")
        
        # 429 Hızlı Kota Aşımı Hatası Özel Uyarısı
        if "429" in err_str or "quota" in err_str.lower():
            return jsonify({
                "status": "warning",
                "message": "API Kota Sınırı.",
                "reply": "⚠️ API Kota Sınırı Uyarısı:\n\nGoogle AI Studio ücretsiz hesap limitine ulaştınız (1 dakikada en fazla 15 istek yapılabilir). Lütfen yaklaşık 60 saniye bekleyip tekrar deneyin veya 'Yapılandırma' menüsünden 'gemini-pro' modeline geçiş yapın."
            })
            
        return jsonify({
            "status": "error",
            "message": err_str,
            "reply": f"Üzgünüm, Yapay Zeka motoruna erişirken bir hata oluştu: {err_str}\n\nLütfen 'Yapılandırma' panelinden farklı bir model (Örn: gemini-pro) seçmeyi deneyin."
        })

@app.route("/api/stats", methods=["GET"])
def get_stats():
    now = datetime.now()
    stats = automation.get_system_stats()
    cfg = load_config()
    stats["location"] = cfg.get("location", "Kayseri, Türkiye")
    stats["time_str"] = now.strftime("%H:%M")
    stats["date_str"] = now.strftime("%d %B %Y")
    stats["active_model"] = cfg.get("selected_model", "gemini-1.5-flash-latest")
    return jsonify(stats)

@app.route("/api/memories", methods=["GET"])
def get_memories():
    memories = memory.get_all_memories()
    calendar = memory.get_calendar_events()
    return jsonify({"memories": memories, "calendar": calendar})

@app.route("/api/delete_memory", methods=["POST"])
def del_memory():
    data = request.get_json() or {}
    query = data.get("query", "").strip()
    if memory.delete_memory(query):
        return jsonify({"status": "success", "message": "Hafızadan başarıyla silindi."})
    return jsonify({"status": "error", "message": "Kayıt bulunamadı."})

@app.route("/api/settings", methods=["GET", "POST"])
def handle_settings():
    cfg = load_config()
    if request.method == "POST":
        data = request.get_json() or {}
        if "gemini_api_key" in data:
            cfg["gemini_api_key"] = data["gemini_api_key"].strip()
        if "user_name" in data:
            cfg["user_name"] = data["user_name"]
        if "location" in data:
            cfg["location"] = data["location"]
        if "n8n_webhooks" in data:
            cfg["n8n_webhooks"] = data["n8n_webhooks"]
        if "selected_model" in data:
            cfg["selected_model"] = data["selected_model"].strip()
        if "voice_type" in data:
            cfg["voice_type"] = data["voice_type"].strip()
        save_config(cfg)
        return jsonify({"status": "success", "message": "Ayarlar başarıyla kaydedildi!"})
        
    # GET metodunda mevcut yapılandırmayı ve API'nin açtığı modelleri döndür
    api_key = cfg.get("gemini_api_key", "").strip()
    if api_key and api_key != "GOOGLE_AI_STUDIO_API_KEY_BURAYA_GIRIN":
        models = [m.replace("models/", "") for m in get_available_models(api_key)]
        cfg["available_models"] = models
    else:
        cfg["available_models"] = ["gemini-1.5-flash-latest", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]
        
    return jsonify(cfg)

@app.route("/api/tts", methods=["GET"])
def handle_tts():
    """Yapay Zekanın metinlerini son derece doğal, insancıl (Human Neural) sesle mp3 olarak akıtır."""
    text = request.args.get("text", "").strip()
    if not text:
        return "Metin bulunamadı", 400
        
    # Markdown görsel linklerini ve gizli etiketleri temizle
    clean_text = re.sub(r"!\[.*?\]\(.*?\)", "", text)
    clean_text = re.sub(r"\[.*?\]", "", clean_text)
    clean_text = re.sub(r"([#*_\-\|\{\}])", "", clean_text).strip()
    
    if not clean_text:
        return "Okunacak metin yok", 400
        
    try:
        mp3_fp = BytesIO()
        tts = gTTS(text=clean_text, lang='tr', slow=False)
        tts.write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        return send_file(mp3_fp, mimetype="audio/mpeg")
    except Exception as e:
        print(f"gTTS Üretim Hatası: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
