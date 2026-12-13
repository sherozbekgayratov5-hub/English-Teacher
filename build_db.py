import requests
import json
import time

DB_FILE = "english_database.json"

IT_WORDS = [
    {"level": 3, "en": "Algorithm", "tr": "/ˈæl.ɡə.rɪ.ðəm/", "uz": "Algoritm", "ex": "A good algorithm makes code run faster."},
    {"level": 3, "en": "Variable", "tr": "/ˈveə.ri.ə.bəl/", "uz": "O'zgaruvchi", "ex": "Store the user score in a variable."},
    {"level": 3, "en": "Compile", "tr": "/kəmˈpaɪl/", "uz": "Kompilyatsiya qilmoq", "ex": "It takes seconds to compile this code."},
    {"level": 3, "en": "Execute", "tr": "/ˈek.sɪ.kjuːt/", "uz": "Bajarmoq", "ex": "The CPU executes instructions."},
    {"level": 3, "en": "Repository", "tr": "/rɪˈpɒz.ɪ.tər.i/", "uz": "Kodlar ombori", "ex": "Push your code to the repository."},
    {"level": 3, "en": "Deploy", "tr": "/dɪˈplɔɪ/", "uz": "Serverga joylamoq", "ex": "We will deploy the app tomorrow."},
    {"level": 3, "en": "Debug", "tr": "/ˌdiːˈbʌɡ/", "uz": "Xatolarni tuzatmoq", "ex": "Developers spend hours debugging."},
    {"level": 3, "en": "Database", "tr": "/ˈdeɪ.tə.beɪs/", "uz": "Ma'lumotlar bazasi", "ex": "Save all user records in the database."},
    {"level": 3, "en": "Framework", "tr": "/ˈfreɪm.wɜːk/", "uz": "Dasturlash qolipi", "ex": "Flet is a great framework for Python."},
    {"level": 3, "en": "Authentication", "tr": "/ɔːˌθen.tɪˈkeɪ.ʃən/", "uz": "Tasdiqlash", "ex": "Two-factor authentication keeps accounts safe."},
    {"level": 3, "en": "Function", "tr": "/ˈfʌŋk.ʃən/", "uz": "Funksiya", "ex": "Write a function to calculate the sum."},
    {"level": 3, "en": "Loop", "tr": "/luːp/", "uz": "Sikl / Takrorlanish", "ex": "Use a for loop to iterate over items."},
    {"level": 3, "en": "Array", "tr": "/əˈreɪ/", "uz": "Massiv / Ro'yxat", "ex": "The array holds ten integers."},
    {"level": 3, "en": "Boolean", "tr": "/ˈbuː.li.ən/", "uz": "Mantiqiy qiymat", "ex": "A boolean can only be true or false."},
    {"level": 3, "en": "Exception", "tr": "/ɪkˈsep.ʃən/", "uz": "Istisno / Xatolik", "ex": "Handle the exception using try and except."},
    {"level": 3, "en": "Interface", "tr": "/ˈɪn.tə.feɪs/", "uz": "Interfeys", "ex": "The user interface looks very modern."},
    {"level": 3, "en": "Server", "tr": "/ˈsɜː.vər/", "uz": "Server", "ex": "The server responded with status 200."},
    {"level": 3, "en": "Client", "tr": "/ˈklaɪ.ənt/", "uz": "Mijoz dastur", "ex": "The mobile app acts as a client."},
    {"level": 3, "en": "Encryption", "tr": "/ɪnˈkrɪp.ʃən/", "uz": "Shifrlash", "ex": "Encryption protects sensitive passwords."},
    {"level": 3, "en": "Syntax", "tr": "/ˈsɪn.tæks/", "uz": "Sintaksis / Yozish qoidasi", "ex": "Check your code for syntax errors."}
]

print("5,800 ta sara inglizcha so'zlar yuklanmoqda...")
URL = "https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english-usa-no-swears.txt"
resp = requests.get(URL, timeout=15)
raw_words = [w.strip().lower() for w in resp.text.splitlines() if len(w.strip()) >= 3]
target_words = raw_words[:5800]

final_db = IT_WORDS.copy()
seen = {w["en"].lower() for w in final_db}

def google_gtx_translate(text_block):
    api_url = "https://translate.googleapis.com/translate_a/single"
    params = {
        "client": "gtx",
        "sl": "en",
        "tl": "uz",
        "dt": "t",
        "q": text_block
    }
    r = requests.get(api_url, params=params, timeout=10)
    if r.status_code == 200:
        data = r.json()
        return "".join([part[0] for part in data[0] if part[0]])
    return ""

BATCH_SIZE = 80
total_batches = (len(target_words) + BATCH_SIZE - 1) // BATCH_SIZE

for b_idx in range(total_batches):
    start = b_idx * BATCH_SIZE
    chunk = target_words[start:start + BATCH_SIZE]
    joined = "\n".join(chunk)
    
    try:
        translated = google_gtx_translate(joined)
        uz_list = translated.splitlines()
        for i, en_word in enumerate(chunk):
            if i < len(uz_list):
                uz_word = uz_list[i].strip().capitalize()
                en_cap = en_word.capitalize()
                if uz_word and uz_word.lower() != en_word.lower() and en_cap.lower() not in seen:
                    global_pos = start + i
                    lvl = 1 if global_pos < 1500 else (2 if global_pos < 3800 else 3)
                    final_db.append({
                        "level": lvl,
                        "en": en_cap,
                        "tr": "/.../",
                        "uz": uz_word,
                        "ex": f"Practice using '{en_cap}' in a sentence."
                    })
                    seen.add(en_cap.lower())
    except Exception as e:
        print("Xato:", e)
        time.sleep(2)
        
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(final_db, f, ensure_ascii=False, indent=2)
        
    print(f"Qism {b_idx + 1}/{total_batches} -> Bazada: {len(final_db)} ta so'z")
    time.sleep(0.4)

print(f"\nTAYYOR! Jami {len(final_db)} ta so'z '{DB_FILE}' fayliga yozildi.")
