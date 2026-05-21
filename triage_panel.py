import zmq   # ZeroMQ kütüphanesini ağ iletişimi sağlamak için içeri aktarıyoruz.

# ZeroMQ bağlamı oluşturup REQ (Request) tipinde bir soket açıyoruz.
# Bu tip soket, mesaj gönderip (send) ardından mutlaka bir cevap bekler (recv).
socket = zmq.Context().socket(zmq.REQ)

# İstemciyi, sunucunun (hospitals.py) çalıştığı yerel adrese ve 5555 portuna bağlıyoruz.
socket.connect("tcp://localhost:5555")

while True:
    # Kullanıcıya triyaj giriş seçeneklerini gösteren bir başlık ve menü yazdırıyoruz.
    print("\n===== TRİYAJ (HASTA GİRİŞ) PANELİ =====")
    print("1 - Yeni Hasta Kaydı Yap")
    print("2 - Çıkış")
    choice = input("Seçiminiz: ")   # Kullanıcıdan yapmak istediği işlemin kodunu alıyoruz.

    # Eğer kullanıcı "2" girerse döngü durur ve program sonlanır.
    if choice == "2": break

    # Kullanıcı "1" (Kayıt) seçeneğini seçerse işlemler başlar.
    if choice == "1":
        p_name = input("Hasta Adı Soyadı: ")   # Kaydedilecek hastanın ismini metin olarak alıyoruz.
        try:
            # Hastanenin kimlik numarasını (ID) alıp tam sayıya (int) çeviriyoruz.
            h_id = int(input("Kayıt Edilecek Hastane ID (1-3): "))

            # Verileri JSON formatında sunucuya gönderiyoruz.
            # Sunucu bu "type" anahtarına bakarak yeni hasta ekleyeceğini anlar.
            socket.send_json({"type": "add_patient", "h_id": h_id, "p_name": p_name})

            # Sunucudan gelen "Hasta eklendi" veya hata mesajını bekliyor ve ekrana yazdırıyoruz.
            print(f"Sunucu Yanıtı: {socket.recv_string()}")
        except:
            # Eğer kullanıcı 'h_id' kısmına sayı dışında bir karakter girerse bu hata mesajı çalışır.
            print("ID rakam olmalı!")