import os
import subprocess
import sys
import webbrowser

def main():
    print("=========================================================")
    print("     HODEX AI - PYTHON OTOMATİK KURULUM VE BAŞLATICI     ")
    print("=========================================================")
    print("\nBu araç, .bat dosyalarının çalışmadığı durumlarda her şeyi")
    print("doğrudan Python üzerinden kurar ve başlatır.\n")

    print("[1/3] Sanal Ortam Oluşturuluyor (venv)...")
    if not os.path.exists("venv"):
        subprocess.run([sys.executable, "-m", "venv", "venv"])
        print("Sanal ortam başarıyla oluşturuldu.")
    else:
        print("Sanal ortam (venv) zaten mevcut.")

    if os.name == "nt":  # Windows
        pip_exe = os.path.join("venv", "Scripts", "pip.exe")
        python_exe = os.path.join("venv", "Scripts", "python.exe")
    else:
        pip_exe = os.path.join("venv", "bin", "pip")
        python_exe = os.path.join("venv", "bin", "python")

    print("\n[2/3] Gerekli Yapay Zeka Kütüphaneleri Kuruluyor...")
    subprocess.run([pip_exe, "install", "--upgrade", "pip"])
    subprocess.run([pip_exe, "install", "-r", "requirements.txt"])

    print("\n[3/3] Hafıza ve Takvim Veritabanı Hazırlanıyor...")
    subprocess.run([python_exe, "memory.py"])

    print("\n=========================================================")
    print("      KURULUM TAMAMLANDI! HODEX AI BAŞLATILIYOR...       ")
    print("=========================================================")
    print("\n ⚠️ ÖNEMLİ: AÇILAN BU SİYAH PENCEREYİ ASLA KAPATMAYIN! ⚠️ ")
    print("Bu pencere asistanın beynidir. Kapatırsanız arayüz çalışmaz.\n")
    
    try:
        webbrowser.open("http://127.0.0.1:5000")
    except Exception as e:
        print("Tarayıcı otomatik açılamadı. Lütfen şu adresi girin: http://127.0.0.1:5000")

    # App.py sunucusunu kesintisiz çalıştır
    import time
    while True:
        subprocess.run([python_exe, "app.py"])
        print("\nSunucu kapandı. 3 saniye içinde yeniden başlatılıyor...\n")
        time.sleep(3)

if __name__ == "__main__":
    main()
