"""Seas and oceans of the water version: Natural Earth areas grouped into 24 pieces."""

# code -> (kind, size in units, Natural Earth names)
MARES = {
    "o_pac": ("oceano", 60, "North Pacific Ocean|South Pacific Ocean|Philippine Sea|Tasman Sea|Coral Sea|Great Barrier Reef|Gulf of Alaska|Golfo de California|"
              "Golfo de Panamá|Solomon Sea|Bismarck Sea|Cook Inlet|Bay of Plenty|Columbia River|Luzon Strait|Salish Sea|Gulf of Papua|Bass Strait|Inner Sea"),
    "o_atl": ("oceano", 34, "North Atlantic Ocean|South Atlantic Ocean|Sargasso Sea|Labrador Sea|Straits of Florida|Norwegian Sea|Gulf of Guinea|Bight of Benin|Bight of Biafra|"
              "Bay of Biscay|English Channel|Irish Sea|Inner Seas|Bristol Channel|Gulf of Saint Lawrence|Gulf of Maine|Bay of Fundy|Río de la Plata|"
              "Golfo San Jorge|Chesapeake Bay|Amazon River|Scotia Sea|Drake Passage|Denmark Strait"),
    "o_ind": ("oceano", 30, "INDIAN OCEAN|Laccadive Sea|Mozambique Channel|Great Australian Bight|Gulf of Mannar|Palk Strait"),
    "o_art": ("oceano", 26, "Arctic Ocean|Barents Sea|Greenland Sea|Kara Sea|Laptev Sea|East Siberian Sea|Beaufort Sea|Chukchi Sea|The North Western Passages|"
              "Baffin Bay|Davis Strait|Hudson Bay|Hudson Strait|Ungava Bay|James Bay|Foxe Basin|White Sea|Amundsen Gulf|Viscount Melville Sound|Melville Bay|"
              "Lincoln Sea|Kane Basin|Gulf of Boothia|M'Clure Strait|Jones Sound"),
    "o_aus": ("oceano", 16, "SOUTHERN OCEAN|Ross Sea|Weddell Sea|Bellingshausen Sea|Amundsen Sea|Davis Sea"),
    "m_mex": ("mar", 9, "Gulf of Mexico|Bahía de Campeche"),
    "m_car": ("mar", 14, "Caribbean Sea|Gulf of Honduras|Yucatan Channel"),
    "m_nor": ("mar", 9, "North Sea|Skagerrak"),
    "m_bal": ("mar", 10, "Baltic Sea|Gulf of Bothnia|Gulf of Finland|Gulf of Riga|Kattegat|Øresund"),
    "m_med": ("mar", 18, "Mediterranean Sea|Tyrrhenian Sea|Ionian Sea|Balearic Sea|Golfe du Lion|Ligurian Sea|Alboran Sea|Gulf of Sidra|Gulf of Gabès|Sea of Crete|Strait of Gibraltar"),
    "m_adr": ("mar", 7, "Adriatic Sea"),
    "m_ege": ("mar", 6, "Aegean Sea|Sea of Marmara|Dardanelles|Bosporus"),
    "m_neg": ("mar", 8, "Black Sea|Sea of Azov"),
    "m_ver": ("mar", 9, "Red Sea|Gulf of Suez|Gulf of Aqaba|Bab el Mandeb"),
    "m_ara": ("mar", 10, "Arabian Sea|Gulf of Aden|Gulf of Oman|Gulf of Kutch"),
    "m_per": ("mar", 8, "Persian Gulf"),
    "m_ben": ("mar", 9, "Bay of Bengal|Andaman Sea|Strait of Malacca|Gulf of Martaban"),
    "m_sch": ("mar", 12, "South China Sea|Gulf of Thailand|Gulf of Tonkin|Strait of Singapore"),
    "m_lch": ("mar", 8, "East China Sea|Yellow Sea|Bo Hai|Taiwan Strait|Yangtze River|Korea Strait"),
    "m_jap": ("mar", 8, "Sea of Japan"),
    "m_okh": ("mar", 6, "Sea of Okhotsk|Shelikhova Gulf"),
    "m_ber": ("mar", 8, "Bering Sea|Bristol Bay|Gulf of Anadyr'|Norton Sound"),
    "m_cel": ("mar", 7, "Celebes Sea|Sulu Sea|Molucca Sea|Halmahera Sea|Bohol Sea|Makassar Strait"),
    "m_ido": ("mar", 11, "Java Sea|Bali Sea|Flores Sea|Savu Sea|Timor Sea|Arafura Sea|Banda Sea|Ceram Sea|Gulf of Carpentaria|Torres Strait"),
}

# Order of the names: pt en es fr de zh ja ar
NOMES_MARES = {
    "o_pac": ["Oceano Pacífico", "Pacific Ocean", "Océano Pacífico", "Océan Pacifique", "Pazifischer Ozean", "太平洋", "太平洋", "المحيط الهادئ"],
    "o_atl": ["Oceano Atlântico", "Atlantic Ocean", "Océano Atlántico", "Océan Atlantique", "Atlantischer Ozean", "大西洋", "大西洋", "المحيط الأطلسي"],
    "o_ind": ["Oceano Índico", "Indian Ocean", "Océano Índico", "Océan Indien", "Indischer Ozean", "印度洋", "インド洋", "المحيط الهندي"],
    "o_art": ["Oceano Ártico", "Arctic Ocean", "Océano Ártico", "Océan Arctique", "Arktischer Ozean", "北冰洋", "北極海", "المحيط المتجمد الشمالي"],
    "o_aus": ["Oceano Antártico", "Southern Ocean", "Océano Antártico", "Océan Austral", "Südlicher Ozean", "南大洋", "南極海", "المحيط الجنوبي"],
    "m_mex": ["Golfo do México", "Gulf of Mexico", "Golfo de México", "Golfe du Mexique", "Golf von Mexiko", "墨西哥湾", "メキシコ湾", "خليج المكسيك"],
    "m_car": ["Mar do Caribe", "Caribbean Sea", "Mar Caribe", "Mer des Caraïbes", "Karibisches Meer", "加勒比海", "カリブ海", "البحر الكاريبي"],
    "m_nor": ["Mar do Norte", "North Sea", "Mar del Norte", "Mer du Nord", "Nordsee", "北海", "北海", "بحر الشمال"],
    "m_bal": ["Mar Báltico", "Baltic Sea", "Mar Báltico", "Mer Baltique", "Ostsee", "波罗的海", "バルト海", "بحر البلطيق"],
    "m_med": ["Mar Mediterrâneo", "Mediterranean Sea", "Mar Mediterráneo", "Mer Méditerranée", "Mittelmeer", "地中海", "地中海", "البحر المتوسط"],
    "m_adr": ["Mar Adriático", "Adriatic Sea", "Mar Adriático", "Mer Adriatique", "Adriatisches Meer", "亚得里亚海", "アドリア海", "البحر الأدرياتيكي"],
    "m_ege": ["Mar Egeu", "Aegean Sea", "Mar Egeo", "Mer Égée", "Ägäisches Meer", "爱琴海", "エーゲ海", "بحر إيجه"],
    "m_neg": ["Mar Negro", "Black Sea", "Mar Negro", "Mer Noire", "Schwarzes Meer", "黑海", "黒海", "البحر الأسود"],
    "m_ver": ["Mar Vermelho", "Red Sea", "Mar Rojo", "Mer Rouge", "Rotes Meer", "红海", "紅海", "البحر الأحمر"],
    "m_ara": ["Mar Arábico", "Arabian Sea", "Mar Arábigo", "Mer d’Arabie", "Arabisches Meer", "阿拉伯海", "アラビア海", "بحر العرب"],
    "m_per": ["Golfo Pérsico", "Persian Gulf", "Golfo Pérsico", "Golfe Persique", "Persischer Golf", "波斯湾", "ペルシャ湾", "الخليج الفارسي"],
    "m_ben": ["Golfo de Bengala", "Bay of Bengal", "Golfo de Bengala", "Golfe du Bengale", "Golf von Bengalen", "孟加拉湾", "ベンガル湾", "خليج البنغال"],
    "m_sch": ["Mar da China Meridional", "South China Sea", "Mar de China Meridional", "Mer de Chine méridionale", "Südchinesisches Meer", "南海", "南シナ海", "بحر الصين الجنوبي"],
    "m_lch": ["Mar da China Oriental", "East China Sea", "Mar de China Oriental", "Mer de Chine orientale", "Ostchinesisches Meer", "东海", "東シナ海", "بحر الصين الشرقي"],
    "m_jap": ["Mar do Japão", "Sea of Japan", "Mar del Japón", "Mer du Japon", "Japanisches Meer", "日本海", "日本海", "بحر اليابان"],
    "m_okh": ["Mar de Okhotsk", "Sea of Okhotsk", "Mar de Ojotsk", "Mer d’Okhotsk", "Ochotskisches Meer", "鄂霍次克海", "オホーツク海", "بحر أوخوتسك"],
    "m_ber": ["Mar de Bering", "Bering Sea", "Mar de Bering", "Mer de Béring", "Beringmeer", "白令海", "ベーリング海", "بحر بيرينغ"],
    "m_cel": ["Mar de Celebes", "Celebes Sea", "Mar de Célebes", "Mer de Célèbes", "Celebessee", "苏拉威西海", "セレベス海", "بحر سيليبس"],
    "m_ido": ["Mares da Indonésia", "Indonesian Seas", "Mares de Indonesia", "Mers d’Indonésie", "Indonesische Meere", "印度尼西亚诸海", "インドネシア諸海", "بحار إندونيسيا"],
}
assert set(NOMES_MARES) == set(MARES) and all(len(v) == 8 for v in NOMES_MARES.values())
NOMES_MARES = {k: dict(zip(("pt", "en", "es", "fr", "de", "zh", "ja", "ar"), v)) for k, v in NOMES_MARES.items()}
