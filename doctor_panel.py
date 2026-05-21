import zmq   # ZeroMQ kütüphanesi (Ağ iletişimi için)
import time   # time.sleep ile bekletme yapmak için kullanıyoruz

# ZeroMQ bağlamı ve REQ (Request) soketi kurulumu
context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5555")   # Sunucuya 5555 portundan bağlan

print("=== HASTANE OTOMASYONU | DOKTOR GİRİŞ PANELİ ===")

while True:
    try:
        # Her yeni döngü başında (her 'Merhaba' sonrası) doktor bilgilerini alıyoruz
        print("\n" + "=" * 40)
        print("MERHABA! Lütfen bilgilerinizi doğrulayarak hasta kabulü yapın.")

        # Doktordan kimlik bilgilerini alıyoruz
        d_name = input("Doktor Adı Soyadı: ")
        h_id = int(input("Çalıştığınız Hastane ID (1-3): "))

        # 1. ADIM: Sunucuya doktorun durumunu ve bekleyen hasta olup olmadığını sor
        socket.send_json({"type": "doctor_request", "h_id": h_id, "d_name": d_name})
        res = socket.recv_json()   # Sunucudan JSON formatında yanıt bekle

        # Durum Kontrolü: Eğer admin bu doktoru henüz aktif etmediyse
        if res["status"] == "passive":
            print(f"\n[!] BİLGİ: {d_name}, hesabınız şu an PASİF. Admin onayı bekleniyor.")
            time.sleep(2)   # 2 saniye bekle ve döngü başına dön

        # Durum Kontrolü: Eğer doktor aktifse ve sırada bekleyen hasta varsa
        elif res["status"] == "patient_ready":
            print(f"\n\a!!! [BİLDİRİM]: {h_id} numaralı hastanede yeni hasta hazır!")
            print(f"Hasta kabulü yapıldı. Doktor: {d_name}")

            # 2. ADIM: Hasta kabul edildikten sonraki alt menü (İşlem Menüsü)
            while True:
                print("\n--- HASTA İŞLEM MENÜSÜ ---")
                print("1 - Hastayı Taburcu Et")
                secim = input("Seçiminiz: ")

                if secim == "1":
                    # 3. ADIM: Sunucuya hastanın işlemlerinin bittiğini (taburcu) bildir
                    socket.send_json({"type": "discharge_patient", "h_id": h_id})

                    # Sunucudan taburcu işleminin onayını(JSON yanıtını) al
                    onay_res = socket.recv_json()
                    print(f"\n[SİSTEM]: {onay_res['msg']}")
                    print("İşlem tamamlandı. Bir sonraki hasta için kimlik doğrulamasına geçiliyor...")
                    break   # Alt döngüden çık, en başa (kimlik doğrulamaya) dön
                else:
                    print("Hatalı seçim! Lütfen 1 tuşuna basarak taburcu işlemini onaylayın.")

        else:
            # Sırada bekleyen hasta yoksa burası çalışır
            print(f"\n[SİSTEM]: {h_id} numaralı hastanede şu an bekleyen hasta yok.")
            time.sleep(2)

    except Exception as e:
        # Sunucu kapalıysa veya bir ağ hatası oluşursa program çökmeden hata mesajı verir
        print(f"\nBağlantı hatası: {e}")
        break