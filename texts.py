"""All wording in the app. Edit here; "en" is English and "ms" is Malay."""

DAYS_MS = ["Isn", "Sel", "Rab", "Kha", "Jum", "Sab", "Ahd"]
MONTHS_MS = ["Jan", "Feb", "Mac", "Apr", "Mei", "Jun", "Jul", "Ogo", "Sep", "Okt", "Nov", "Dis"]


def _(en, ms):
    return {"en": en, "ms": ms}


TEXT = {
    # menu and shared words
    "nav_home": _("Home", "Utama"),
    "nav_help": _("How to use", "Cara guna"),
    "today": _("Today", "Hari ini"),
    "day": _("Day", "Hari"),
    "district": _("District", "Daerah"),
    "risk": _("Risk", "Risiko"),
    "chance": _("Chance", "Kebarangkalian"),
    "Low": _("Low", "Rendah"),
    "Moderate": _("Moderate", "Sederhana"),
    "High": _("High", "Tinggi"),
    "risk_Low": _("Low risk", "Risiko rendah"),
    "risk_Moderate": _("Moderate risk", "Risiko sederhana"),
    "risk_High": _("High risk", "Risiko tinggi"),
    "range_Low": _("below 30%", "bawah 30%"),
    "range_Moderate": _("30% to 59%", "30% hingga 59%"),
    "range_High": _("60% or more", "60% ke atas"),
    "meaning_Low": _("No unusual river rise expected.", "Sungai dijangka tidak naik luar biasa."),
    "meaning_Moderate": _("The river may rise above its usual level.", "Sungai mungkin naik melebihi paras biasa."),
    "meaning_High": _("The river is likely to rise sharply.", "Sungai berkemungkinan naik mendadak."),
    "advice_Low": _("Carry on as normal and keep an eye on the weather.", "Teruskan rutin seperti biasa dan perhatikan cuaca."),
    "advice_Moderate": _("Stay alert, follow official updates and keep important items ready.",
                         "Berwaspada, ikuti makluman rasmi dan sediakan barang penting."),
    "advice_High": _("Follow APM and JKM instructions and be ready to move to a relief centre.",
                     "Ikut arahan APM dan JKM, dan bersedia untuk berpindah ke pusat pemindahan."),
    "official": _("For official warnings, check <a href='https://publicinfobanjir.water.gov.my' target='_blank'>JPS Public InfoBanjir</a>.",
                  "Untuk amaran rasmi, semak <a href='https://publicinfobanjir.water.gov.my' target='_blank'>JPS Public InfoBanjir</a>."),
    "prototype": _("Research prototype, not an official flood warning.", "Prototaip penyelidikan, bukan amaran banjir rasmi."),
    "loading": _("Loading the latest rain and river forecasts...", "Memuatkan ramalan hujan dan sungai terkini..."),
    "no_service": _("The weather service could not be reached just now. Please refresh the page in a minute.",
                    "Perkhidmatan cuaca tidak dapat dihubungi sekarang. Sila muat semula halaman sebentar lagi."),
    "numbers": _("See the numbers", "Lihat angka penuh"),
    "pick_district": _("Which district?", "Daerah mana?"),
    "pick_day": _("Which day?", "Hari apa?"),

    # home
    "home_title": _("Will the rivers rise in Negeri Sembilan?", "Adakah sungai di Negeri Sembilan akan naik?"),
    "home_lead": _("Choose your district, choose a day, and get a plain answer. No calculation needed.",
                   "Pilih daerah, pilih hari, dan terus dapat jawapan yang mudah. Tak perlu buat pengiraan."),
    "card_check": _("Check my district", "Semak daerah saya"),
    "card_check_text": _("Is my river likely to rise in the coming days?", "Adakah sungai di tempat saya mungkin naik?"),
    "card_map": _("Risk map", "Peta risiko"),
    "card_map_text": _("See all seven districts on one map.", "Lihat ketujuh-tujuh daerah dalam satu peta."),
    "card_compare": _("Compare districts", "Banding daerah"),
    "card_compare_text": _("See the next seven days, side by side.", "Lihat tujuh hari akan datang, sebelah-menyebelah."),
    "banner_High": _("Today: {n} of {total} districts at High risk", "Hari ini: {n} daripada {total} daerah berisiko tinggi"),
    "banner_Moderate": _("Today: {n} of {total} districts at Moderate risk", "Hari ini: {n} daripada {total} daerah berisiko sederhana"),
    "banner_Low": _("Today: all {total} districts at Low risk", "Hari ini: semua {total} daerah berisiko rendah"),
    "banner_top": _("Highest: {district}, with a {pct} chance of unusually high river flow within 3 days.",
                    "Tertinggi: {district}, dengan kebarangkalian {pct} aliran sungai luar biasa tinggi dalam masa 3 hari."),
    "updated": _("Forecast loaded: {time}. Renewed about every 3 hours.", "Ramalan dimuatkan: {time}. Dikemas kini kira-kira setiap 3 jam."),

    # check my district
    "check_lead": _("Answer two short questions. The answer appears below.", "Jawab dua soalan ringkas. Jawapan terus keluar di bawah."),
    "answer_title": _("{district}: {level}", "{district}: {level}"),
    "answer_text": _("{pct} chance of unusually high river flow within 3 days of the day you chose ({day}).",
                     "Kebarangkalian {pct} aliran sungai luar biasa tinggi dalam masa 3 hari dari hari yang dipilih ({day})."),
    "what_to_do": _("What to do:", "Apa perlu dibuat:"),
    "low_note": _("Low risk does not rule out flash floods. Short, local storms are often missed.",
                  "Risiko rendah tidak bermakna tiada banjir kilat. Ribut setempat yang singkat sering tidak dapat dikesan."),
    "m_rain": _("Rain that day", "Hujan hari itu"),
    "m_rain7": _("Rain over 7 days", "Hujan dalam 7 hari"),
    "m_flow": _("River flow", "Aliran sungai"),
    "m_flow_help": _("Compared with the river's usual (median) flow in this district.", "Berbanding aliran biasa (median) sungai di daerah ini."),
    "times": _("{x}× usual", "{x}× biasa"),
    "flow_col": _("River flow (m³/s)", "Aliran sungai (m³/s)"),
    "week_title": _("Next 7 days in {district}", "7 hari akan datang di {district}"),
    "later_days": _("Later days are less certain, because they depend on weather forecasts further ahead.",
                    "Hari yang lebih jauh kurang pasti kerana bergantung pada ramalan cuaca yang lebih jauh ke depan."),
    "chart_rain": _("Expected rain each day (mm)", "Jangkaan hujan setiap hari (mm)"),

    # map
    "map_lead": _("Each circle is a district. A bigger circle means a higher chance of unusually high river flow within 3 days.",
                  "Setiap bulatan ialah satu daerah. Bulatan lebih besar bermakna kebarangkalian lebih tinggi untuk aliran sungai luar biasa tinggi dalam masa 3 hari."),

    # compare
    "compare_lead": _("See which district needs attention first.", "Lihat daerah mana yang perlu diberi perhatian dahulu."),
    "pick_many": _("Which districts?", "Daerah mana?"),
    "pick_one": _("Choose at least one district.", "Pilih sekurang-kurangnya satu daerah."),
    "compare_top": _("Highest this week: {district}", "Tertinggi minggu ini: {district}"),
    "compare_text": _("{pct} chance on {day}.", "Kebarangkalian {pct}, {day}."),
    "compare_note": _("Each box is the chance of unusually high river flow within 3 days of that date.",
                      "Setiap kotak ialah kebarangkalian aliran sungai luar biasa tinggi dalam masa 3 hari dari tarikh itu."),

    # how to use
    "help_steps": _("1. Open **Check my district** and choose your district and a day.\n"
                    "2. Read the colour and the advice.\n"
                    "3. Use **Risk map** or **Compare districts** to see the whole state.\n"
                    "4. Always follow official warnings from JPS, MetMalaysia, APM and JKM.",
                    "1. Buka **Semak daerah saya**, kemudian pilih daerah dan hari.\n"
                    "2. Baca warna dan nasihat yang diberi.\n"
                    "3. Guna **Peta risiko** atau **Banding daerah** untuk melihat seluruh negeri.\n"
                    "4. Sentiasa ikut amaran rasmi JPS, MetMalaysia, APM dan JKM."),
    "colours_title": _("What the colours mean", "Maksud warna"),
    "colours_note": _("The percentage is the chance that river flow will be unusually high within 3 days. It is not the chance that your house will flood.",
                      "Peratus ialah kebarangkalian aliran sungai menjadi luar biasa tinggi dalam masa 3 hari. Ia bukan kebarangkalian rumah anda dinaiki air."),
    "how_title": _("How it works", "Bagaimana sistem ini berfungsi"),
    "how_text": _("1. **Collect.** Daily rain (Open-Meteo) and river flow (GloFAS, Copernicus) for 7 districts, from 2000 to 2026.\n"
                  "2. **Label.** A day is \"at risk\" if river flow passes its 95th percentile within the next 3 days.\n"
                  "3. **Learn.** The model uses 15 signals, such as rain over 1 to 30 days, the monsoon season and current river flow.\n"
                  "4. **Test.** The model was trained on 2000–2019 and tested on 2020–2026, years it had never seen.\n"
                  "5. **Forecast.** The latest 7-day forecasts go through the model and become a colour.",
                  "1. **Kumpul.** Hujan harian (Open-Meteo) dan aliran sungai (GloFAS, Copernicus) bagi 7 daerah, dari 2000 hingga 2026.\n"
                  "2. **Label.** Sesuatu hari dikira \"berisiko\" jika aliran sungai melebihi persentil ke-95 dalam masa 3 hari berikutnya.\n"
                  "3. **Belajar.** Model menggunakan 15 petunjuk, seperti hujan 1 hingga 30 hari, musim monsun dan aliran sungai semasa.\n"
                  "4. **Uji.** Model dilatih dengan data 2000–2019 dan diuji dengan data 2020–2026 yang belum pernah dilihatnya.\n"
                  "5. **Ramal.** Ramalan 7 hari terkini dimasukkan ke dalam model dan ditukar menjadi warna."),
    "good_title": _("How good is it?", "Sejauh mana ketepatannya?"),
    "help_ROC-AUC": _("How well it separates risky days from safe days. 0.5 is guessing, 1.0 is perfect.",
                      "Kebolehan membezakan hari berisiko dengan hari selamat. 0.5 ialah tekaan, 1.0 ialah sempurna."),
    "help_F1": _("Balance between catching risky days and avoiding false alarms.", "Imbangan antara mengesan hari berisiko dan mengelak amaran palsu."),
    "help_Precision": _("When it says \"at risk\", how often it is right.", "Apabila ia kata \"berisiko\", berapa kerap ia betul."),
    "help_Recall": _("Of all risky days, how many it caught.", "Daripada semua hari berisiko, berapa banyak yang dikesan."),
    "good_text": _("Model: **{model}**, tested on 2020–2026 data. Against **ten real flood evacuations** reported in the news, "
                   "it gave a Moderate or High warning before **three**, including a High warning before Tropical Storm Senyar "
                   "in Port Dickson (November 2025). It missed the other seven.",
                   "Model: **{model}**, diuji dengan data 2020–2026. Daripada **sepuluh pemindahan banjir sebenar** yang dilaporkan "
                   "dalam berita, ia memberi amaran Sederhana atau Tinggi sebelum **tiga** kejadian, termasuk amaran Tinggi sebelum "
                   "Ribut Tropika Senyar di Port Dickson (November 2025). Tujuh lagi tidak dapat dikesan."),
    "limits_title": _("Limits you should know", "Had yang perlu diketahui"),
    "limits_text": _("- **Short, local flash floods are often missed.** River data is simulated on a grid of about 5 km and rainfall is daily. Each district is represented by one point at its main town.\n"
                     "- **It predicts high river flow, not confirmed flooding.** The scores above measure agreement with that proxy.\n"
                     "- **Few real events to test against.** Ten evacuations are too few for reliable real-world figures.\n"
                     "- **One train/test split.** The small gap between Random Forest and Gradient Boosting is indicative, not conclusive.\n"
                     "- **This is a research prototype.** Always follow JPS (Public InfoBanjir), MetMalaysia, APM and JKM.",
                     "- **Banjir kilat setempat yang singkat sering tidak dikesan.** Data sungai disimulasikan pada grid kira-kira 5 km dan data hujan adalah harian. Setiap daerah diwakili satu titik di bandar utamanya.\n"
                     "- **Ia meramal aliran sungai tinggi, bukan banjir yang disahkan.** Skor di atas mengukur padanan dengan ukuran gantian itu.\n"
                     "- **Kejadian sebenar untuk ujian masih sedikit.** Sepuluh pemindahan terlalu sedikit untuk angka dunia sebenar yang boleh dipercayai.\n"
                     "- **Satu pembahagian latihan/ujian sahaja.** Beza kecil antara Random Forest dan Gradient Boosting ialah petunjuk, bukan kesimpulan muktamad.\n"
                     "- **Ini prototaip penyelidikan.** Sentiasa ikut JPS (Public InfoBanjir), MetMalaysia, APM dan JKM."),
    "sources_title": _("Data sources and team", "Sumber data dan pasukan"),
    "sources_text": _("- Weather: [Open-Meteo](https://open-meteo.com) (Zippenfenig, 2023)\n"
                      "- River flow: [GloFAS](https://global-flood.emergency.copernicus.eu/), Copernicus Emergency Management Service, via the Open-Meteo Flood API\n"
                      "- Built for INVENTOPIA 2027 by Nooradilla Abu Hasan, Ahmad Bazli Khairuddin, Amni Farhat Ahmad Farid and Amira Safiah Md Suhaimi (Universiti Teknologi MARA; Disaster Preparedness and Prevention Centre, MJIIT, Universiti Teknologi Malaysia)",
                      "- Cuaca: [Open-Meteo](https://open-meteo.com) (Zippenfenig, 2023)\n"
                      "- Aliran sungai: [GloFAS](https://global-flood.emergency.copernicus.eu/), Copernicus Emergency Management Service, melalui Open-Meteo Flood API\n"
                      "- Dibina untuk INVENTOPIA 2027 oleh Nooradilla Abu Hasan, Ahmad Bazli Khairuddin, Amni Farhat Ahmad Farid dan Amira Safiah Md Suhaimi (Universiti Teknologi MARA; Disaster Preparedness and Prevention Centre, MJIIT, Universiti Teknologi Malaysia)"),
}
