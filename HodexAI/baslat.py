import os
import subprocess
import webbrowser
import time

def main():
    print("=========================================================")
    print("           HODEX AI - SİBER MERKEZ BAŞLATICI             ")
    print("=========================================================")

    if os.name == "nt":  # Windows
        python_exe = os.path.join("venv", "Scripts", "python.exe")
    else:
        python_exe = os.path.join("venv", "bin", "python")

    if not os.path.exists(python_exe):
        print("\n[HATA] Sanal ortam bulunamadı! Lütfen önce 'kurulum.py' dosyasını çalıştırın.\n")
        input("Çıkmak için Enter'a basın...")
        return

    print("\nTarayıcı otomatik açılıyor... (http://127.0.0.1:5000)\n")
    try:
        webbrowser.open("http://127.0.0.1:5000")
    except:
        pass

    print("=========================================================")
    print(" ⚠️ ÖNEMLİ UYARI: BU SİYAH PENCEREYİ ASLA KAPATMAYIN! ⚠️ ")
    print("=========================================================")
    print("Bu pencere, HODEX AI'nın bilgisayarınla iletişim kurmasını sağlayan")
    print("ana beynidir. Eğer kapatırsanız arayüzde 'Sunucu Bağlantı Hatası'")
    print("alırsınız. Lütfen asistanı kullanırken bu pencereyi aşağıya alın.")
    print("=========================================================\n")

    # Çökmelere karşı kesintisiz otomatik yeniden başlatma döngüsü
    while True:
        print("[HODEX CORE] Sunucu motoru aktif edildi ve dinliyor...")
        subprocess.run([python_exe, "app.py"])
        
        print("\n[HODEX CORE] Sunucu kapandı veya bağlantı kesildi!")
        print("3 saniye içinde otomatik olarak yeniden başlatılıyor...\n")
        time.sleep(3)

if __name__ == "__main__":
    main()
