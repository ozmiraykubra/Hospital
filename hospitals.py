import zmq
import time
import os
from data_store import hospitals

def start_hospital_server():
    context = zmq.Context()
    # REP (Reply) soketi: İstemcilerden gelen REQ (Request) mesajlarına yanıt verir. socket.recv_json ile bir istek gelene kadar bekler veya
    # flags=zmq.NOBLOCK sayesinde mesaj yoksa geçip gider.
    socket = context.socket(zmq.REP)   # Yanıt (Reply) soketi oluşturur.
    socket.bind("tcp://*:5555")   # 5555 portunu tüm dünyadan (veya yerel ağdan) gelenlere açar.

    print("Sunucu başlatıldı... Bağlantılar bekleniyor.")

    while True:
        try:
            # Gelen istekleri dinle (JSON olarak deserialize et)
            message = socket.recv_json(flags=zmq.NOBLOCK)  #Normalde sunucu bir mesaj gelene kadar orada takılı kalır. Ancak bu bayrak (flags)
            # sayesinde, eğer o an bir mesaj yoksa sunucu beklemek yerine except zmq.Again kısmına atlar. Bu da alt taraftaki "Görsel Ekran"ın
            # her 2 saniyede bir mesaj gelmese bile güncellenmesini sağlar.
            m_type = message.get("type")

            # --- ADMIN İŞLEMLERİ(admin_action) ---  -->Doktor ekler veya durumunu (Aktif/Pasif) değiştirir.(hospitals[h_id]["doctors"] güncellenir.)
            if m_type == "admin_action":
                h_id, d_name = message['h_id'], message['d_name']
                if message['action'] == "add":
                    hospitals[h_id]["doctors"][d_name] = True
                    socket.send_json({"status": "success", "msg": f"Doktor {d_name} eklendi."})
                elif message['action'] == "toggle":
                    hospitals[h_id]["doctors"][d_name] = not hospitals[h_id]["doctors"].get(d_name, True)
                    socket.send_json({"status": "success", "msg": "Doktor durumu değiştirildi."})

            # --- HASTA KAYIT (TRİYAJ) İŞLEMLERİ(add_patient) ---  -->Triyajdan gelen yeni hastayı sıraya ekler.(hospitals[h_id]["current"] 1 artar.)
            elif m_type == "add_patient":
                h_id = message['h_id']
                hospitals[h_id]["current"] += 1
                socket.send_json({
                    "status": "success",
                    "msg": f"Hasta {message.get('p_name')} sıraya alındı.",
                    "current": hospitals[h_id]["current"]
                })

            # --- DOKTOR DURUM SORGUSU(doctor_request) ---  -->Doktorun aktif olup olmadığını ve hastanede bekleyen hasta olup olmadığını kontrol eder.(Sadece okuma yapar.)
            elif m_type == "doctor_request":
                h_id, d_name = message['h_id'], message['d_name']
                is_active = hospitals[h_id]["doctors"].get(d_name, False)

                if not is_active:
                    socket.send_json({"status": "passive", "msg": "Hesabınız pasif."})
                elif hospitals[h_id]["current"] > 0:
                    socket.send_json({"status": "patient_ready", "msg": "Hasta hazır."})
                else:
                    socket.send_json({"status": "no_patient", "msg": "Bekleyen hasta yok."})

            # --- TABURCU ETME (discharge_patient) ---  -->Tedavisi biten hastayı sistemden düşer.(hospitals[h_id]["current"] 1 azalır.)
            elif m_type == "discharge_patient":
                h_id = message['h_id']
                if hospitals[h_id]["current"] > 0:
                    hospitals[h_id]["current"] -= 1

                # Kritik Düzeltme: Doktor panelinin recv_json() yapabilmesi için yanıt JSON olmalı
                socket.send_json({"status": "success", "msg": "Hasta başarıyla taburcu edildi."})

        except zmq.Again:
            # Mesaj yoksa döngü devam eder (Ekran güncellemesi için)
            pass

        # GÖRSEL EKRAN (DASHBOARD)
        os.system('cls' if os.name == 'nt' else 'clear')  #os.system('cls') komutu terminali temizler ve her döngüde hastanelerin doluluk oranlarını ve
        # doktorların güncel listesini (Aaktif / Ppasif) ekrana yazdırır.
        print("===== HASTANE DURUM EKRANI (SUNUCU) =====")
        print(f"Zaman: {time.strftime('%H:%M:%S')}")
        for h_id, info in hospitals.items():
            print(f"\n{info['name']} (ID:{h_id}) | Sıra: {info['current']}/{info['capacity']}")
            docs = [f"{n}({'A' if a else 'P'})" for n, a in info['doctors'].items()]   #Bu satır, hastanedeki doktorları listelerken eğer doktorun değeri
            # True ise yanına (A), False ise (P) yazar.
            print("Doktorlar:", ", ".join(docs) if docs else "Yok")

        time.sleep(2)


if __name__ == "__main__":
    start_hospital_server()