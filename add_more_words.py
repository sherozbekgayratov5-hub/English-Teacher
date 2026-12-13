import requests
import json
import time

DB_FILE = "english_database.json"

with open(DB_FILE, "r", encoding="utf-8") as f:
    final_db = json.load(f)

seen = {w["en"].lower() for w in final_db}
print(f"Hozir bazada {len(final_db)} ta so'z bor. Yana 2,000+ yangi so'z qo'shilmoqda...")

URL = "https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english-usa-no-swears.txt"
resp = requests.get(URL, timeout=15)
raw_words = [w.strip().lower() for w in resp.text.splitlines() if len(w.strip()) >= 4]
# Keyingi 3,000 ta so'zni olamiz (5800 dan 8800 gacha)
extra_words = [w for w in raw_words[5800:8800] if w not in seen]

def google_gtx_translate(text_block):
    api_url = "https://translate.googleapis.com/translate_a/single"
    params = {"client": "gtx", "sl": "en", "tl": "uz", "dt": "t", "q": text_block}
    r = requests.get(api_url, params=params, timeout=10)
    if r.status_code == 200:
        data = r.json()
        return "".join([part[0] for part in data[0] if part[0]])
    return ""

BATCH_SIZE = 80
total_batches = (len(extra_words) + BATCH_SIZE - 1) // BATCH_SIZE

for b_idx in range(total_batches):
    if len(final_db) >= 5200:
        break
    start = b_idx * BATCH_SIZE
    chunk = extra_words[start:start + BATCH_SIZE]
    joined = "\n".join(chunk)
    
    try:
        translated = google_gtx_translate(joined)
        uz_list = translated.splitlines()
        for i, en_word in enumerate(chunk):
            if i < len(uz_list):
                uz_word = uz_list[i].strip().capitalize()
                en_cap = en_word.capitalize()
                if uz_word and uz_word.lower() != en_word.lower() and en_cap.lower() not in seen:
                    final_db.append({
                        "level": 3,
                        "en": en_cap,
                        "tr": "/.../",
                        "uz": uz_word,
                        "ex": f"Practice using '{en_cap}' in a sentence."
                    })
                    seen.add(en_cap.lower())
    except Exception:
        time.sleep(2)
        
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(final_db, f, ensure_ascii=False, indent=2)
        
    print(f"Qo'shilmoqda: {b_idx + 1}/{total_batches} -> Jami baza: {len(final_db)} ta so'z")
    time.sleep(0.4)

print(f"\nTAYYOR! Bazadagi jami so'zlar soni: {len(final_db)} ta!")
