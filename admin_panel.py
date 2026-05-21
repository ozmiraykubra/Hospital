import zmq   # ZeroMQ kütüphanesini içeri aktarıyoruz (iletişim altyapısı için)

# ZeroMQ bağlamı (context) oluşturup bir REQ (İstek) soketi açıyoruz
# REQ soketi: Önce mesaj gönderir (send), sonra cevap bekler (recv).
socket = zmq.Context().socket(zmq.REQ)

# Sunucuya (hospitals.py) 5555 portu üzerinden bağlanıyoruz
socket.connect("tcp://localhost:5555")

while True:
    # Kullanıcıya ana menü seçeneklerini ekranda gösteriyoruz.
    print("\n1-Doktor Ekle  2-Durum Değiştir  3-Çıkış")
    islem = input("Seçim: ")

    # Eğer kullanıcı 3'e basarsa döngüden çık ve programı sonlandır
    if islem == "3": break

    try:
        # Kullanıcıdan gerekli bilgileri alıyoruz
        h_id = int(input("Hastane ID (1-3): "))
        d_name = input("Doktor İsmi: ")

        # Eğer seçim "1" ise eylem "add", değilse "toggle" (durum değiştir) olarak belirlenir.
        action = "add" if islem == "1" else "toggle"

        # Veriyi JSON formatına dönüştürüp sunucuya gönderiyoruz
        # JSON kullanmak, farklı veri tiplerini (int, string) paket halinde yollamanı sağlar
        socket.send_json({"type": "admin_action", "h_id": h_id, "d_name": d_name, "action": action})

        # Sunucudan gelen onay veya hata mesajını bekliyoruz ve ekrana yazdırıyoruz
        # REQ-REP modelinde send yapıldıktan sonra mutlaka recv yapılmalıdır!
        print(socket.recv_string())
    except:
        # try bloğundaki herhangi bir adımda hata oluşursa (örneğin ID yerine harf girilmesi) bu mesaj gösterilir.
        print("Hatalı giriş!")