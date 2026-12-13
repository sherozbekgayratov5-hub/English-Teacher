import flet as ft
import random
import json
import os

def load_words():
    for path in ["english_database.json", "assets/english_database.json"]:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if len(data) > 0:
                        return data
            except:
                pass
    return [
        {"en": "Algorithm", "tr": "/ˈæl.ɡə.rɪ.ðəm/", "uz": "Algoritm", "ex": "A good algorithm makes code run faster.", "level": 1},
        {"en": "Variable", "tr": "/ˈveə.ri.ə.bəl/", "uz": "O'zgaruvchi", "ex": "Store the score in a variable.", "level": 1},
        {"en": "Consistent", "tr": "/kənˈsɪs.tənt/", "uz": "Muntazam", "ex": "Consistent practice is the key.", "level": 1},
        {"en": "Determine", "tr": "/dɪˈtɜː.mɪn/", "uz": "Aniqlamoq", "ex": "Logic determines the output.", "level": 1},
    ]

def main(page: ft.Page):
    page.title = "English Teacher"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#090D16"
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO

    ALL_WORDS = load_words()
    state = {"xp": 0, "word": random.choice(ALL_WORDS), "step": "learn"}

    xp_text = ft.Text("0 XP", size=14, weight=ft.FontWeight.BOLD, color="#FACC15")
    title_text = ft.Text("", size=28, weight=ft.FontWeight.BOLD, color="#FFFFFF", text_align=ft.TextAlign.CENTER)
    sub_text = ft.Text("", size=16, color="#38BDF8", text_align=ft.TextAlign.CENTER)
    ex_text = ft.Text("", size=13, color="#94A3B8", text_align=ft.TextAlign.CENTER, italic=True)
    msg_text = ft.Text("", size=14, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER)

    area = ft.Column(spacing=10)
    inp = ft.TextField(hint_text="Inglizchasini yozing...", border_radius=12, text_align=ft.TextAlign.CENTER)

    def render():
        area.controls.clear()
        msg_text.value = ""
        w = state["word"]

        if state["step"] == "learn":
            title_text.value = w["en"]
            sub_text.value = f"{w.get('tr', '')}\n\nTarjimasi: {w['uz']}"
            ex_text.value = w.get("ex", "")
            area.controls.append(
                ft.ElevatedButton(
                    "YODLADIM, SINAB KO'R!",
                    bgcolor="#10B981",
                    color="#FFFFFF",
                    width=float("inf"),
                    height=50,
                    on_click=lambda _: go_test()
                )
            )
            area.controls.append(
                ft.OutlinedButton(
                    "Keyingi so'z ➡️",
                    width=float("inf"),
                    height=45,
                    on_click=lambda _: next_word()
                )
            )
        elif state["step"] == "test":
            title_text.value = w["uz"]
            sub_text.value = "Inglizcha tarjimasini tanlang:"
            ex_text.value = ""
            others = [x["en"] for x in ALL_WORDS if x["en"] != w["en"]]
            opts = random.sample(others, min(3, len(others))) + [w["en"]]
            random.shuffle(opts)
            for opt in opts:
                area.controls.append(
                    ft.ElevatedButton(
                        opt,
                        bgcolor="#1E293B",
                        color="#FFFFFF",
                        width=float("inf"),
                        height=48,
                        on_click=lambda e, s=opt: check_opt(s)
                    )
                )
        elif state["step"] == "type":
            title_text.value = w["uz"]
            sub_text.value = f"Endi klaviaturada yozing ({len(w['en'])} harf):"
            ex_text.value = ""
            inp.value = ""
            area.controls.extend([
                inp,
                ft.ElevatedButton(
                    "TEKSHIRISH",
                    bgcolor="#38BDF8",
                    color="#090D16",
                    width=float("inf"),
                    height=50,
                    on_click=lambda _: check_type()
                )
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
        state["word"] = random.choice(ALL_WORDS)
        state["step"] = "learn"
        render()

    card = ft.Container(
        content=ft.Column([title_text, sub_text, ex_text], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
        padding=24,
        border_radius=20,
        bgcolor="#162032",
        width=float("inf")
    )

    page.add(
        ft.Row([ft.Text("ENGLISH TEACHER", size=18, weight=ft.FontWeight.BOLD, color="#38BDF8"), xp_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ft.Text(f"Baza: {len(ALL_WORDS)} ta so'z", size=12, color="#64748B"),
        card,
        msg_text,
        area
    )
    render()

ft.run(main)
