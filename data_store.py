hospitals = {
    # 1, 2 ve 3 anahtarları hastanelerin benzersiz kimlikleridir (ID).
    1: {
        "name": "Hastane A",  # Hastanenin görünen adı.
        "capacity": 47,       # Hastanenin triyaj alanı için belirlenen maksimum hasta sınırı.
        "current": 0,        # O an hastanede bulunan güncel hasta sayısı (başlangıçta boş).
        "doctors": {}         # Bu hastaneye bağlı doktorların tutulacağı boş sözlük.
    },
    2: {
        "name": "Hastane B",
        "capacity": 53,
        "current": 0,
        "doctors": {}
    },
    3: {
        "name": "Hastane C",
        "capacity": 37,
        "current": 0,
        "doctors": {}
    }
}