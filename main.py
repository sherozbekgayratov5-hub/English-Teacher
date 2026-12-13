import flet as ft
import random, json, os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(BASE_DIR, "user_progress.json")

def load_words():
    for path in [os.path.join(BASE_DIR, "english_database.json"), os.path.join(BASE_DIR, "assets", "english_database.json"), "english_database.json", "assets/english_database.json"]:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and len(data) > 10:
                        return data
            except: pass
    return [{"en": "Algorithm", "tr": "/ˈæl.ɡə.rɪ.ðəm/", "uz": "Algoritm", "ex": "A good algorithm makes code run faster.", "level": 3}]

def load_progress():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except: pass
    return {"xp": 0, "learned": [], "mistakes": []}

def save_progress(data):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
    except: pass

def btn(text, bg, fg, fn, bd=None, pad=14):
    return ft.Container(
        content=ft.Text(text, size=14, weight=ft.FontWeight.BOLD, color=fg, text_align=ft.TextAlign.CENTER),
        bgcolor=bg, padding=pad, border_radius=14, border=ft.Border.all(1, bd or bg),
        alignment=ft.Alignment.CENTER, width=float("inf"), ink=True, on_click=fn
    )

def main(page: ft.Page):
    page.title = "English Teacher v2.0"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#090D16"
    page.padding = ft.Padding.only(left=16, right=16, top=42, bottom=20)
    page.scroll = ft.ScrollMode.AUTO

    ALL_WORDS = load_words()
    prog = load_progress()
    st = {"lvl": 1, "mode": "normal", "pool": ALL_WORDS, "word": None, "step": "learn", "built": [], "shards": [], "target": ""}

    def mark_learned(en):
        if en not in prog["learned"]: prog["learned"].append(en)
        if en in prog["mistakes"]: prog["mistakes"].remove(en)
        save_progress(prog)

    def mark_mistake(en):
        if en not in prog["mistakes"]:
            prog["mistakes"].append(en)
            save_progress(prog)

    def show_home():
        page.controls.clear()
        stats = ft.Container(
            content=ft.Row([
                ft.Column([ft.Text(str(prog["xp"]), size=22, weight=ft.FontWeight.BOLD, color="#FACC15"), ft.Text("Jami XP", size=11, color="#94A3B8")], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([ft.Text(str(len(prog["learned"])), size=22, weight=ft.FontWeight.BOLD, color="#10B981"), ft.Text("Yodlangan", size=11, color="#94A3B8")], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Column([ft.Text(str(len(prog["mistakes"])), size=22, weight=ft.FontWeight.BOLD, color="#EF4444"), ft.Text("Xatolar", size=11, color="#94A3B8")], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            ], alignment=ft.MainAxisAlignment.SPACE_AROUND),
            padding=18, border_radius=18, bgcolor="#162032", border=ft.Border.all(1, "#1E293B")
        )
        page.add(
            ft.Text("ENGLISH TEACHER v2.0", size=22, weight=ft.FontWeight.BOLD, color="#38BDF8", text_align=ft.TextAlign.CENTER),
            ft.Text(f"Baza: {len(ALL_WORDS)} ta so'z", size=12, color="#64748B", text_align=ft.TextAlign.CENTER),
            stats, ft.Container(height=8),
            ft.Text("1. Yangi so'zlar:", size=15, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
            btn("🟢 OSON (0 dan boshlovchilar)", "#064E3B", "#6EE7B7", lambda _: start(1, "normal"), "#10B981"),
            btn("🟡 O'RTACHA (Intermediate)", "#422006", "#FDE047", lambda _: start(2, "normal"), "#EAB308"),
            btn("🔴 QIYIN & IT PRO", "#450A0A", "#FCA5A5", lambda _: start(3, "normal"), "#EF4444"),
            ft.Container(height=8),
            ft.Text("2. Maxsus mashqlar:", size=15, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
            btn(f"⚠️ Xatolar ustida ishlash ({len(prog['mistakes'])} ta)", "#3B0764", "#E9D5FF", lambda _: start(0, "mistakes"), "#9333EA"),
            btn("🧩 Gap tuzish o'yini", "#172554", "#93C5FD", lambda _: start(0, "sentence"), "#3B82F6"),
            btn(f"📚 Yodlangan so'zlar ({len(prog['learned'])} ta)", "#0F172A", "#CBD5E1", lambda _: show_learned(), "#334155"),
        )
        page.update()

    def show_learned():
        page.controls.clear()
        items = [ft.Text(f"✅ {w}", size=15, color="#6EE7B7") for w in reversed(prog["learned"][-60:])] or [ft.Text("Hali yodlangan so'z yo'q.", color="#94A3B8")]
        page.add(btn("⬅️ Menyu", "#1E293B", "#38BDF8", lambda _: show_home()), ft.Text("Yodlangan so'zlar:", size=17, weight=ft.FontWeight.BOLD), ft.Column(items, spacing=6))
        page.update()

    def start(lvl, mode):
        st["lvl"], st["mode"] = lvl, mode
        if mode == "mistakes":
            m = [w for w in ALL_WORDS if w["en"] in prog["mistakes"]]
            if not m: return
            st["pool"], st["step"] = m, "test"
        elif mode == "sentence":
            s = [w for w in ALL_WORDS if len(w.get("ex", "").split()) >= 3]
            st["pool"], st["step"] = (s or ALL_WORDS), "sentence"
        else:
            l = [w for w in ALL_WORDS if w.get("level", 1) == lvl]
            st["pool"], st["step"] = (l or ALL_WORDS), "learn"
        st["word"] = random.choice(st["pool"])
        build_ui()

    def build_ui():
        page.controls.clear()
        xp_txt = ft.Text(f"{prog['xp']} XP", size=14, weight=ft.FontWeight.BOLD, color="#FACC15")
        home_b = ft.Container(content=ft.Text("🏠 Menyu", size=12, weight=ft.FontWeight.BOLD, color="#38BDF8"), bgcolor="#1E293B", padding=ft.Padding.symmetric(horizontal=10, vertical=6), border_radius=10, on_click=lambda _: show_home())
        t_txt = ft.Text("", size=25, weight=ft.FontWeight.BOLD, color="#FFFFFF", text_align=ft.TextAlign.CENTER)
        s_txt = ft.Text("", size=15, color="#38BDF8", text_align=ft.TextAlign.CENTER)
        e_txt = ft.Text("", size=13, color="#94A3B8", text_align=ft.TextAlign.CENTER, italic=True)
        m_txt = ft.Text("", size=14, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER)
        area = ft.Column(spacing=10)
        inp = ft.TextField(hint_text="Inglizchasini yozing...", border_radius=12, text_align=ft.TextAlign.CENTER, bgcolor="#162032")

        def prep_sent():
            words = [x.strip(".,!?\"'") for x in st["word"].get("ex", "I love coding.").split() if x.strip(".,!?\"'")]
            st["target"], st["built"], st["shards"] = " ".join(words), [], words.copy()
            random.shuffle(st["shards"])

        def render():
            area.controls.clear()
            m_txt.value = ""
            w = st["word"]
            if st["step"] == "learn":
                t_txt.value, s_txt.value, e_txt.value = w["en"], f"{w.get('tr', '')}\n\nTarjimasi: {w['uz']}", w.get("ex", "")
                area.controls.extend([btn("YODLADIM, SINAB KO'R!", "#10B981", "#FFFFFF", lambda _: go("test")), btn("Keyingi so'z ➡️", "#0F172A", "#38BDF8", lambda _: nxt(), "#334155")])
            elif st["step"] == "test":
                t_txt.value, s_txt.value, e_txt.value = w["uz"], "Inglizcha tarjimasini tanlang:", ""
                opts = random.sample([x["en"] for x in ALL_WORDS if x["en"] != w["en"]], 3) + [w["en"]]
                random.shuffle(opts)
                for o in opts: area.controls.append(btn(o, "#1E293B", "#F8FAFC", lambda e, s=o: chk_opt(s), "#334155"))
            elif st["step"] == "type":
                t_txt.value, s_txt.value, e_txt.value, inp.value = w["uz"], f"Klaviaturada yozing ({len(w['en'])} harf):", "", ""
                area.controls.extend([inp, btn("TEKSHIRISH", "#38BDF8", "#090D16", lambda _: chk_type())])
            elif st["step"] == "sentence":
                if not st["built"] and not st["shards"]: prep_sent()
                t_txt.value, s_txt.value = f"{w['en']} ({w['uz']})", "So'zlardan to'g'ri gap tuzing:"
                e_txt.value = " ".join(st["built"]) if st["built"] else "[ Pastdagi so'zlarni bosing ]"
                chips = [ft.Container(content=ft.Text(pw, size=14, weight=ft.FontWeight.BOLD, color="#FFF"), bgcolor="#1E293B", padding=ft.Padding.symmetric(horizontal=12, vertical=8), border_radius=10, border=ft.Border.all(1, "#38BDF8"), on_click=lambda e, i=idx: pick(i)) for idx, pw in enumerate(st["shards"])]
                area.controls.extend([ft.Row(chips, wrap=True, spacing=8, alignment=ft.MainAxisAlignment.CENTER), btn("🔄 Tozalash", "#334155", "#CBD5E1", lambda _: rst(), pad=10), btn("✅ GAPNI TEKSHIRISH", "#10B981", "#FFF", lambda _: chk_sent())])
            page.update()

        def pick(i): st["built"].append(st["shards"].pop(i)); render()
        def rst(): prep_sent(); render()
        def go(s): st["step"] = s; render()

        def chk_sent():
            if " ".join(st["built"]).lower() == st["target"].lower():
                prog["xp"] += 25; xp_txt.value = f"{prog['xp']} XP"; mark_learned(st["word"]["en"]); nxt()
            else:
                mark_mistake(st["word"]["en"]); m_txt.value, m_txt.color = f"❌ Xato! To'g'risi:\n{st['target']}", "#EF4444"; page.update()

        def chk_opt(s):
            if s == st["word"]["en"]:
                prog["xp"] += 10; xp_txt.value = f"{prog['xp']} XP"; save_progress(prog); go("type")
            else:
                mark_mistake(st["word"]["en"]); m_txt.value, m_txt.color = f"❌ Xato! To'g'risi: {st['word']['en']}", "#EF4444"; page.update()

        def chk_type():
            if inp.value.strip().lower() == st["word"]["en"].strip().lower():
                prog["xp"] += 15; xp_txt.value = f"{prog['xp']} XP"; mark_learned(st["word"]["en"]); nxt()
            else:
                mark_mistake(st["word"]["en"]); m_txt.value, m_txt.color = f"❌ Xato! To'g'risi: {st['word']['en']}", "#EF4444"; page.update()

        def nxt():
            if st["mode"] == "mistakes":
                m = [w for w in ALL_WORDS if w["en"] in prog["mistakes"]]
                if not m:
                    show_home()
                    return
                st["pool"], st["word"], st["step"] = m, random.choice(m), "test"
            elif st["mode"] == "sentence":
                st["word"], st["step"] = random.choice(st["pool"]), "sentence"
                prep_sent()
            else:
                st["word"], st["step"] = random.choice(st["pool"]), "learn"
            render()

        if st["step"] == "sentence":
            prep_sent()
        page.add(ft.Row([home_b, xp_txt], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), ft.Container(content=ft.Column([t_txt, s_txt, e_txt], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10), padding=22, border_radius=20, bgcolor="#162032", border=ft.Border.all(1, "#1E293B"), width=float("inf")), m_txt, area)
        render()

    show_home()

ft.run(main)
