import flet as ft
import random
import json
import os
import urllib.parse

DB_FILE = "english_database.json"

DEFAULT_WORDS = [
    {"level": 1, "en": "Hello", "tr": "/həˈləʊ/", "uz": "Salom", "ex": "Hello, how are you today?"},
    {"level": 1, "en": "Book", "tr": "/bʊk/", "uz": "Kitob", "ex": "I am reading a good book."},
    {"level": 1, "en": "Water", "tr": "/ˈwɔː.tər/", "uz": "Suv", "ex": "Drink clean water every day."},
    {"level": 2, "en": "Consistent", "tr": "/kənˈsɪs.tənt/", "uz": "Muntazam", "ex": "Consistent practice is the key."},
    {"level": 3, "en": "Algorithm", "tr": "/ˈæl.ɡə.rɪ.ðəm/", "uz": "Algoritm", "ex": "A good algorithm makes code run faster."}
]

def load_db():
    # Android va Desktop uchun bazani izlash
    possible_paths = [
        DB_FILE,
        os.path.join("assets", DB_FILE),
        os.path.join(os.path.dirname(__file__), DB_FILE),
        os.path.join(os.path.dirname(__file__), "assets", DB_FILE),
    ]
    for path in possible_paths:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if len(data) >= 5:
                        return data
            except:
                pass
    return DEFAULT_WORDS

def main(page: ft.Page):
    page.title = "English Teacher"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#090D16"
    page.padding = 14
    page.scroll = ft.ScrollMode.AUTO
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    ALL_WORDS = load_db()

    # Android uchun ovozli talaffuz (Google TTS Audio orqali 100% ishlaydi)
    audio_player = ft.Audio(autoplay=False)
    page.overlay.append(audio_player)

    def speak_word(text):
        try:
            encoded = urllib.parse.quote(text)
            audio_player.src = f"https://translate.google.com/translate_tts?ie=UTF-8&q={encoded}&tl=en&client=tw-ob"
            audio_player.update()
            audio_player.play()
        except:
            pass

    state = {
        "xp": 0,
        "streak": 0,
        "selected_level": 1,
        "current_word": None,
        "learned_words": set(),
        "debt_words": []
    }

    # --- 1. DARAJA TANLASH EKRANI ---
    def start_with_level(lvl):
        state["selected_level"] = lvl
        main_container.content = main_app_view
        next_step()
        page.update()

    def build_level_card(lvl, title, desc, color, icon_name):
        return ft.Container(
            content=ft.Row([
                ft.Container(
                    content=ft.Icon(icon_name, color="#090D16", size=24),
                    bgcolor=color,
                    padding=12,
                    border_radius=14
                ),
                ft.Column([
                    ft.Text(title, size=16, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                    ft.Text(desc, size=12, color="#94A3B8")
                ], spacing=2, expand=True),
                ft.Icon(ft.Icons.ARROW_FORWARD_IOS_ROUNDED, color="#64748B", size=15)
            ], spacing=12),
            padding=16,
            border_radius=18,
            bgcolor="#162032",
            border=ft.Border.all(1.5, "#263349"),
            ink=True,
            on_click=lambda _: start_with_level(lvl)
        )

    onboarding_view = ft.Column([
        ft.Container(height=15),
        ft.Column([
            ft.Container(
                content=ft.Icon(ft.Icons.SCHOOL_ROUNDED, color="#38BDF8", size=36),
                bgcolor="#162032",
                padding=16,
                border_radius=20,
                border=ft.Border.all(1, "#38BDF8")
            ),
            ft.Text("English Teacher", size=26, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
            ft.Text(
                f"Bazada {len(ALL_WORDS)} ta sara so'z tayyor! Darajangizni tanlang:",
                size=13, color="#94A3B8", text_align=ft.TextAlign.CENTER
            )
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
        ft.Container(height=10),
        ft.Column([
            build_level_card(1, "0 dan boshlayman (Beginner)", "Eng oddiy kundalik so'zlar + Yodlash", "#34D399", ft.Icons.ECO_ROUNDED),
            build_level_card(2, "O'rta daraja (Intermediate)", "Foydali fe'llar va gap tuzish", "#38BDF8", ft.Icons.TRENDING_UP_ROUNDED),
            build_level_card(3, "IT & Dasturlash (Tech Pro)", "Kod yozish va dasturchilar lug'ati", "#A78BFA", ft.Icons.CODE_ROUNDED),
        ], spacing=12),
        ft.Container(height=15),
        ft.Text("Avval o'rgatadi -> Keyin sinaydi", size=12, color="#64748B", text_align=ft.TextAlign.CENTER)
    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, horizontal_alignment=ft.CrossAxisAlignment.CENTER)

    # --- 2. ASOSIY O'RGANISH VA MASHQ EKRANI ---
    xp_text = ft.Text("0 XP", size=13, weight=ft.FontWeight.BOLD, color="#FACC15")
    streak_text = ft.Text("🔥 0", size=13, weight=ft.FontWeight.BOLD, color="#FB923C")
    phase_badge = ft.Text("1-BOSQICH: YODLASH", size=11, weight=ft.FontWeight.BOLD, color="#34D399")

    def back_to_levels(_):
        main_container.content = onboarding_view
        page.update()

    header = ft.Row([
        ft.IconButton(
            icon=ft.Icons.TUNE_ROUNDED,
            icon_color="#94A3B8",
            icon_size=22,
            tooltip="Darajani o'zgartirish",
            on_click=back_to_levels
        ),
        ft.Container(
            content=phase_badge,
            bgcolor="#064E3B",
            padding=ft.Padding.symmetric(horizontal=10, vertical=5),
            border_radius=10
        ),
        ft.Row([
            ft.Container(content=streak_text, bgcolor="#431407", padding=ft.Padding.symmetric(horizontal=8, vertical=4), border_radius=8),
            ft.Container(content=xp_text, bgcolor="#422006", padding=ft.Padding.symmetric(horizontal=8, vertical=4), border_radius=8),
        ], spacing=4)
    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

    prompt_hint = ft.Text("", size=12, color="#94A3B8")
    word_label = ft.Text("", size=30, weight=ft.FontWeight.BOLD, color="#FFFFFF", text_align=ft.TextAlign.CENTER)
    trans_label = ft.Text("", size=14, color="#38BDF8", italic=True)
    meaning_reveal = ft.Text("", size=20, weight=ft.FontWeight.BOLD, color="#34D399", text_align=ft.TextAlign.CENTER)
    example_label = ft.Text("", size=12, color="#94A3B8", text_align=ft.TextAlign.CENTER, italic=True)

    speak_btn = ft.IconButton(
        icon=ft.Icons.VOLUME_UP_ROUNDED,
        icon_color="#38BDF8",
        bgcolor="#1E293B",
        icon_size=24,
        on_click=lambda _: speak_word(state["current_word"]["en"])
    )

    word_card = ft.Container(
        content=ft.Column([
            ft.Row([prompt_hint, speak_btn], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            word_label,
            trans_label,
            meaning_reveal,
            ft.Divider(height=10, color="#1E293B"),
            example_label,
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4),
        width=float("inf"),
        padding=18,
        border_radius=22,
        gradient=ft.LinearGradient(
            begin=ft.Alignment.TOP_LEFT,
            end=ft.Alignment.BOTTOM_RIGHT,
            colors=["#162032", "#0F172A"],
        ),
        border=ft.Border.all(1.5, "#1E293B"),
    )

    interactive_area = ft.Column(spacing=10)
    feedback_text = ft.Text("", size=13, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER)

    type_input = ft.TextField(
        hint_text="Inglizcha so'zni yozing...",
        border_radius=12,
        bgcolor="#162032",
        border_color="#38BDF8",
        text_align=ft.TextAlign.CENTER,
        text_size=17,
        on_submit=lambda e: check_typed_answer()
    )

    def update_stats(success):
        if success:
            state["xp"] += 15
            state["streak"] += 1
            feedback_text.value = "✅ Barakalla! +15 XP"
            feedback_text.color = "#10B981"
        else:
            state["streak"] = 0
            if state["current_word"] not in state["debt_words"]:
                state["debt_words"].append(state["current_word"])
            feedback_text.value = f"❌ Xato! To'g'risi: {state['current_word']['en']} — {state['current_word']['uz']}"
            feedback_text.color = "#EF4444"

        xp_text.value = f"{state['xp']} XP"
        streak_text.value = f"🔥 {state['streak']}"

    def check_typed_answer():
        user_ans = type_input.value.strip().lower()
        correct_ans = state["current_word"]["en"].strip().lower()
        if user_ans == correct_ans:
            update_stats(True)
            type_input.value = ""
            page.update()
            next_step()
        else:
            update_stats(False)
            type_input.border_color = "#EF4444"
            page.update()

    def check_option_answer(e, selected, target):
        if selected == target:
            e.control.bgcolor = "#064E3B"
            e.control.border = ft.Border.all(1.5, "#10B981")
            update_stats(True)
            page.update()
            next_step()
        else:
            e.control.bgcolor = "#450A0A"
            e.control.border = ft.Border.all(1.5, "#EF4444")
            update_stats(False)
            page.update()

    def start_practice_on_word(word_obj):
        interactive_area.controls.clear()
        feedback_text.value = "Endi hozirgina ko'rgan so'zingizni sinaymiz!"
        feedback_text.color = "#38BDF8"
        phase_badge.value = "2-BOSQICH: MUSTAHKAMLASH"
        phase_badge.color = "#38BDF8"

        prompt_hint.value = "Hozirgina yodlagan so'zingiz ma'nosi nima?"
        word_label.value = word_obj["en"]
        trans_label.value = word_obj.get("tr", "")
        meaning_reveal.value = "❓"
        example_label.value = ""

        others = [w["uz"] for w in ALL_WORDS if w["uz"] != word_obj["uz"]]
        opts = random.sample(others, min(3, len(others))) + [word_obj["uz"]]
        random.shuffle(opts)

        for idx, opt in enumerate(opts):
            btn = ft.Container(
                content=ft.Row([
                    ft.Text(["A", "B", "C", "D"][idx], size=13, weight=ft.FontWeight.BOLD, color="#38BDF8"),
                    ft.Text(opt, size=14, color="#F8FAFC", expand=True)
                ], spacing=10),
                padding=13,
                border_radius=14,
                bgcolor="#162032",
                border=ft.Border.all(1, "#263349"),
                ink=True,
                on_click=lambda e, s=opt, t=word_obj["uz"]: check_option_answer(e, s, t)
            )
            interactive_area.controls.append(btn)
        page.update()

    def next_step():
        interactive_area.controls.clear()
        lvl = state["selected_level"]
        pool = [w for w in ALL_WORDS if w.get("level", 1) == lvl]
        if not pool:
            pool = ALL_WORDS

        if state["debt_words"] and random.random() < 0.5:
            current = state["debt_words"].pop(0)
        else:
            current = random.choice(pool)

        state["current_word"] = current
        en_key = current["en"]

        if en_key not in state["learned_words"]:
            state["learned_words"].add(en_key)
            phase_badge.value = "1-BOSQICH: YANGI SO'ZNI YODLASH 📖"
            phase_badge.color = "#34D399"
            prompt_hint.value = "Eslab qoling va talaffuzini eshiting:"
            word_label.value = current["en"]
            trans_label.value = current.get("tr", "")
            meaning_reveal.value = f"🇺🇿 {current['uz']}"
            example_label.value = f'"{current.get("ex", "")}"'
            feedback_text.value = ""
            speak_word(current["en"])

            memorized_btn = ft.Container(
                content=ft.Row([
                    ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, color="#090D16", size=20),
                    ft.Text("YODLADIM, SINAB KO'R!", color="#090D16", weight=ft.FontWeight.BOLD, size=15)
                ], alignment=ft.MainAxisAlignment.CENTER, spacing=8),
                bgcolor="#34D399",
                padding=16,
                border_radius=14,
                ink=True,
                on_click=lambda _: start_practice_on_word(current)
            )

            skip_next_btn = ft.Container(
                content=ft.Text("Keyingi yangi so'z ➡️", color="#94A3B8", size=13, weight=ft.FontWeight.W_500),
                padding=10,
                alignment=ft.Alignment.CENTER,
                ink=True,
                on_click=lambda _: next_step()
            )

            interactive_area.controls.extend([memorized_btn, skip_next_btn])

        else:
            mode = random.choice(["quiz", "type"])
            if mode == "quiz":
                phase_badge.value = "3-BOSQICH: TAKRORLASH TESTI 🧠"
                phase_badge.color = "#A78BFA"
                prompt_hint.value = "Oldin o'rgangan so'zingizni eslang:"
                word_label.value = current["en"]
                trans_label.value = current.get("tr", "")
                meaning_reveal.value = ""
                example_label.value = f'"{current.get("ex", "")}"'
                speak_word(current["en"])

                others = [w["uz"] for w in ALL_WORDS if w["uz"] != current["uz"]]
                opts = random.sample(others, min(3, len(others))) + [current["uz"]]
                random.shuffle(opts)

                for idx, opt in enumerate(opts):
                    btn = ft.Container(
                        content=ft.Row([
                            ft.Text(["A", "B", "C", "D"][idx], size=13, weight=ft.FontWeight.BOLD, color="#A78BFA"),
                            ft.Text(opt, size=14, color="#F8FAFC", expand=True)
                        ], spacing=10),
                        padding=13,
                        border_radius=14,
                        bgcolor="#162032",
                        border=ft.Border.all(1, "#263349"),
                        ink=True,
                        on_click=lambda e, s=opt, t=current["uz"]: check_option_answer(e, s, t)
                    )
                    interactive_area.controls.append(btn)
            else:
                phase_badge.value = "3-BOSQICH: YOZISH MASHQI ✍️"
                phase_badge.color = "#FACC15"
                prompt_hint.value = "O'zbekcha ma'nosiga qarab inglizchasini yozing:"
                word_label.value = current["uz"]
                trans_label.value = f"{len(current['en'])} ta harf (1-harfi: {current['en'][0]}...)"
                meaning_reveal.value = ""
                example_label.value = ""
                speak_word(current["en"])

                type_input.value = ""
                type_input.border_color = "#38BDF8"
                submit_btn = ft.Container(
                    content=ft.Text("TEKSHIRISH", color="#090D16", weight=ft.FontWeight.BOLD, size=14),
                    bgcolor="#38BDF8",
                    padding=15,
                    border_radius=14,
                    alignment=ft.Alignment.CENTER,
                    ink=True,
                    on_click=lambda _: check_typed_answer()
                )
                interactive_area.controls.extend([type_input, submit_btn])

        page.update()

    main_app_view = ft.Column([
        header,
        word_card,
        feedback_text,
        interactive_area,
    ], spacing=12)

    main_container = ft.Container(
        content=onboarding_view,
        width=420,
        padding=12,
    )
    page.add(main_container)

ft.run(main)
