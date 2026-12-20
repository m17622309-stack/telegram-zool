
import flet as ft
import asyncio
from telethon import TelegramClient
from telethon.tl.types import User, Channel


def main(page: ft.Page):
    page.title = "Telegram Zool"
    page.bgcolor = "#0B0F1A"
    page.theme_mode = ft.ThemeMode.DARK
    page.scroll = ft.ScrollMode.AUTO

    title = ft.Text("Telegram Zool", size=32, color="#00E5FF", weight=ft.FontWeight.BOLD)
    sub = ft.Text("ادارة حساب تلجرام", size=18, color="white", weight=ft.FontWeight.BOLD)

    api_id = ft.TextField(label="API ID", border_color="#00E5FF", width=320)
    api_hash = ft.TextField(label="API HASH", password=True, border_color="#00E5FF", width=320)
    phone = ft.TextField(label="Phone +249", border_color="#00E5FF", width=320)
    code_field = ft.TextField(label="كود التحقق", border_color="#00E5FF", width=320)

    status = ft.Text("جاهز", color="white", size=14)
    progress = ft.ProgressBar(width=320, value=0, color="#00E5FF")

    client_box = {"client": None, "phone_code_hash": None}

    async def real_login(e):
        status.value = "جارى الدخول..."
        page.update()

        try:
            if client_box["client"] is None:
                api = int(api_id.value)
                hsh = api_hash.value

                cl = TelegramClient("zool_session", api, hsh)
                await cl.connect()

                client_box["client"] = cl

            cl = client_box["client"]

            if await cl.is_user_authorized():
                me = await cl.get_me()
                status.value = "تم الدخول باسم: " + (me.first_name or "User")
                page.update()
                return

            if not client_box["phone_code_hash"]:
                sent = await cl.send_code_request(phone.value)
                client_box["phone_code_hash"] = sent.phone_code_hash

                status.value = "اكتب كود التحقق واضغط LOGIN تاني"
                page.update()
                return

            if code_field.value:
                await cl.sign_in(
                    phone=phone.value,
                    code=code_field.value,
                    phone_code_hash=client_box["phone_code_hash"]
                )

                client_box["phone_code_hash"] = None
                me = await cl.get_me()

                status.value = "تم الدخول باسم: " + (me.first_name or "User")
                page.update()

        except Exception as ex:
            status.value = "خطأ: " + str(ex)
            page.update()

    async def logout(e):
        cl = client_box["client"]

        if cl is not None:
            await cl.disconnect()

        client_box["client"] = None
        client_box["phone_code_hash"] = None
        status.value = "تم تسجيل الخروج"
        progress.value = 0
        page.update()

    def card(name, num):
        t_num = ft.Text(num, color="white", size=24, weight=ft.FontWeight.BOLD)

        c = ft.Container(
            width=155,
            height=80,
            bgcolor="#111827",
            border_radius=12,
            padding=10,
            content=ft.Column([
                ft.Text(name, color="white", size=14),
                t_num
            ])
        )

        c.data = t_num
        return c

    c_groups = card("القروبات", "0")
    c_bots = card("البوتات", "129")
    c_channels = card("القنوات", "0")
    c_chats = card("المحادثات", "69")

    async def do_delete(kind):
        cl = client_box["client"]

        if cl is None:
            status.value = "سجل دخول أولا"
            page.update()
            return

        dialogs = await cl.get_dialogs()
        targets = []

        for d in dialogs:
            e = d.entity

            if kind == "bots" and isinstance(e, User) and e.bot:
                targets.append(d)

            elif kind == "groups" and isinstance(e, Channel) and not e.broadcast:
                targets.append(d)

            elif kind == "channels" and isinstance(e, Channel) and e.broadcast:
                targets.append(d)

            elif kind == "all":
                targets.append(d)

        for idx, d in enumerate(targets, 1):
            try:
                await cl.delete_dialog(d.entity)
            except Exception:
                pass

            progress.value = idx / max(len(targets), 1)
            status.value = "حذف " + str(idx) + " من " + str(len(targets))
            page.update()
            await asyncio.sleep(0.5)

        status.value = "تم الحذف بنجاح"
        page.update()

    async def del_bots(e):
        await do_delete("bots")

    async def del_groups(e):
        await do_delete("groups")

    async def del_channels(e):
        await do_delete("channels")

    async def del_all(e):
        await do_delete("all")

    btn_login = ft.ElevatedButton(
        "LOGIN",
        bgcolor="green",
        color="white",
        width=320,
        height=48,
        on_click=real_login
    )

    btn_logout = ft.ElevatedButton(
        "تسجيل الخروج",
        bgcolor="#333333",
        color="white",
        width=320,
        height=48,
        on_click=logout
    )

    btn_bots = ft.ElevatedButton(
        "حذف البوتات",
        bgcolor="#7F1D1D",
        color="white",
        width=320,
        height=48,
        on_click=del_bots
    )

    btn_groups = ft.ElevatedButton(
        "حذف القروبات",
        bgcolor="#7F1D1D",
        color="white",
        width=320,
        height=48,
        on_click=del_groups
    )

    btn_channels = ft.ElevatedButton(
        "حذف القنوات",
        bgcolor="#7F1D1D",
        color="white",
        width=320,
        height=48,
        on_click=del_channels
    )

    btn_all = ft.ElevatedButton(
        "حذف الكل",
        bgcolor="red",
        color="white",
        width=320,
        height=48,
        on_click=del_all
    )

    page.add(
        title,
        sub,
        api_id,
        api_hash,
        phone,
        code_field,
        btn_login,
        btn_logout,
        ft.Row([c_groups, c_bots], alignment=ft.MainAxisAlignment.CENTER),
        ft.Row([c_channels, c_chats], alignment=ft.MainAxisAlignment.CENTER),
        btn_bots,
        btn_groups,
        btn_channels,
        btn_all,
        progress,
        status
    )
  

ft.app(target=main)
