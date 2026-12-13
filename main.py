import flet as ft
import random
import json
import os

def load_words():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    possible_paths = [
        os.path.join(base_dir, "english_database.json"),
        os.path.join(base_dir, "assets", "english_database.json"),
        "english_database.json",
        "assets/english_database.json"
    ]
    for path in possible_paths:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and len(data) > 10:
                        return data
            except:
                pass
    return [
        {"en": "Hello", "tr": "/həˈləʊ/", "uz": "Salom", "ex": "Hello, how are you?", "level": 1},
        {"en": "Work", "tr": "/wɜːk/", "uz": "Ish / Ishlamoq", "ex": "I go to work every morning.", "level": 1},
        {"en": "Consistent", "tr": "/kənˈsɪs.tənt/", "uz": "Muntazam", "ex": "Consistent practice is the key.", "level": 2},
        {"en": "Algorithm", "tr": "/ˈæl.ɡə.rɪ.ðəm/", "uz": "Algoritm", "ex": "A good algorithm makes code run faster.", "level": 3},
    ]

def make_btn(text, bgcolor, text_color, on_click_fn, border_color=None):
    return ft.Container(
        content=ft.Text(text, size=15, weight=ft.FontWeight.BOLD, color=text_color, text_align=ft.TextAlign.CENTER),
        bgcolor=bgcolor,
        padding=15,
        border_radius=14,
        border=ft.Border.all(1, border_color if border_color else bgcolor),
        alignment=ft.Alignment.CENTER,
        width=float("inf"),
        ink=True,
        on_click=on_click_fn
    )

def main(page: ft.Page):
    page.title = "English Teacher"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#090D16"
    page.padding = ft.Padding.only(left=18, right=18, top=42, bottom=20)
    page.scroll = ft.ScrollMode.AUTO

    ALL_WORDS = load_words()
    state = {
        "xp": 0,
        "level": 1,
        "filtered": ALL_WORDS,
        "word": None,
        "step": "learn"
    }

    def show_level_select():
        page.controls.clear()
        page.add(
            ft.Container(height=20),
            ft.Text("ENGLISH TEACHER", size=24, weight=ft.FontWeight.BOLD, color="#38BDF8", text_align=ft.TextAlign.CENTER),
            ft.Text(f"Jami baza: {len(ALL_WORDS)} ta so'z", size=13, color="#64748B", text_align=ft.TextAlign.CENTER),
            ft.Container(height=25),
            ft.Text("O'z darajangizni tanlang:", size=17, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
            ft.Container(height=10),
            make_btn("🟢 OSON (0 dan boshlovchilar)", "#064E3B", "#6EE7B7", lambda _: start_level(1), "#10B981"),
            ft.Container(height=8),
            make_btn("🟡 O'RTACHA (Intermediate)", "#422006", "#FDE047", lambda _: start_level(2), "#EAB308"),
            ft.Container(height=8),
            make_btn("🔴 QIYIN & IT PRO (Dasturchilar)", "#450A0A", "#FCA5A5", lambda _: start_level(3), "#EF4444"),
        )
        page.update()

    def start_level(lvl):
        state["level"] = lvl
        lvl_words = [w for w in ALL_WORDS if w.get("level", 1) == lvl]
        state["filtered"] = lvl_words if len(lvl_words) > 0 else ALL_WORDS
        state["word"] = random.choice(state["filtered"])
        state["step"] = "learn"
        build_game_ui()

    def build_game_ui():
        page.controls.clear()
        lvl_names = {1: "OSON", 2: "O'RTACHA", 3: "QIYIN / IT"}

        xp_text = ft.Text(f"{state['xp']} XP", size=14, weight=ft.FontWeight.BOLD, color="#FACC15")
        lvl_badge = ft.Container(
            content=ft.Text(f"Daraja: {lvl_names.get(state['level'], 'OSON')} ▾", size=12, weight=ft.FontWeight.BOLD, color="#38BDF8"),
            bgcolor="#1E293B",
            padding=ft.Padding.symmetric(horizontal=10, vertical=5),
            border_radius=10,
            on_click=lambda _: show_level_select()
        )

        title_text = ft.Text("", size=28, weight=ft.FontWeight.BOLD, color="#FFFFFF", text_align=ft.TextAlign.CENTER)
        sub_text = ft.Text("", size=16, color="#38BDF8", text_align=ft.TextAlign.CENTER)
        ex_text = ft.Text("", size=13, color="#94A3B8", text_align=ft.TextAlign.CENTER, italic=True)
        msg_text = ft.Text("", size=14, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER)

        area = ft.Column(spacing=10)
        inp = ft.TextField(hint_text="Inglizchasini yozing...", border_radius=12, text_align=ft.TextAlign.CENTER, bgcolor="#162032")

        def render():
            area.controls.clear()
            msg_text.value = ""
            w = state["word"]

            if state["step"] == "learn":
                title_text.value = w["en"]
                sub_text.value = f"{w.get('tr', '')}\n\nTarjimasi: {w['uz']}"
                ex_text.value = w.get("ex", "")
                area.controls.append(make_btn("YODLADIM, SINAB KO'R!", "#10B981", "#FFFFFF", lambda _: go_test()))
                area.controls.append(make_btn("Keyingi so'z ➡️", "#0F172A", "#38BDF8", lambda _: next_word(), "#334155"))
            elif state["step"] == "test":
                title_text.value = w["uz"]
                sub_text.value = "Inglizcha tarjimasini tanlang:"
                ex_text.value = ""
                others = [x["en"] for x in state["filtered"] if x["en"] != w["en"]]
                opts = random.sample(others, min(3, len(others))) + [w["en"]]
                random.shuffle(opts)
                for opt in opts:
                    area.controls.append(make_btn(opt, "#1E293B", "#F8FAFC", lambda e, s=opt: check_opt(s), "#334155"))
            elif state["step"] == "type":
                title_text.value = w["uz"]
                sub_text.value = f"Endi klaviaturada yozing ({len(w['en'])} harf):"
                ex_text.value = ""
                inp.value = ""
                area.controls.extend([
                    inp,
                    make_btn("TEKSHIRISH", "#38BDF8", "#090D16", lambda _: check_type())
                ])
            page.update()

        def go_test():
            state["step"] = "test"
            render()

        def check_opt(selected):
            if selected == state["word"]["en"]:
                state["xp"] += 10
                xp_text.value = f"{state['xp']} XP"
                state["step"] = "type"
                render()
            else:
                msg_text.value = "❌ Xato! Qayta urinib ko'ring"
                msg_text.color = "#EF4444"
                page.update()

        def check_type():
            if inp.value.strip().lower() == state["word"]["en"].strip().lower():
                state["xp"] += 15
                xp_text.value = f"{state['xp']} XP"
                next_word()
            else:
                msg_text.value = f"❌ Xato! To'g'risi: {state['word']['en']}"
                msg_text.color = "#EF4444"
                page.update()

        def next_word():
            state["word"] = random.choice(state["filtered"])
            state["step"] = "learn"
            render()

        card = ft.Container(
            content=ft.Column([title_text, sub_text, ex_text], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
            padding=24,
            border_radius=20,
            bgcolor="#162032",
            border=ft.Border.all(1, "#1E293B"),
            width=float("inf")
        )

        page.add(
            ft.Row([ft.Text("ENGLISH TEACHER", size=17, weight=ft.FontWeight.BOLD, color="#38BDF8"), xp_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Row([ft.Text(f"Baza: {len(state['filtered'])} so'z", size=12, color="#64748B"), lvl_badge], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            card,
            msg_text,
            area
        )
        render()

    show_level_select()

ft.run(main)
