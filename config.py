import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "").strip()
    admin_id: int | None = (
        int(os.getenv("ADMIN_ID").strip())
        if os.getenv("ADMIN_ID", "").strip().isdigit()
        else 8952711819
    )
    support_username: str = os.getenv("SUPPORT_USERNAME", "").strip().lstrip("@")
    payment_url: str = os.getenv("PAYMENT_URL", "").strip()


settings = Settings()

# Cele 3 fotografii trimise primele (în funcție de limbă)
PHOTO_PATHS = [
    BASE_DIR / "photos" / "1.png",
    BASE_DIR / "photos" / "2.jpg",
    BASE_DIR / "photos" / "3.jpg",
]
RU_PHOTO_PATHS = PHOTO_PATHS
PHOTO_PATHS_BY_LANG = {
    "ro": PHOTO_PATHS,
    "ru": RU_PHOTO_PATHS,
}

# Mesajul vocal pentru plata cu Stele Telegram
VOICE_PATH = BASE_DIR / "0.MP3"

# Mesajele vocale pentru plata Crypto (USDT TRC-20) în funcție de limbă
CRYPTO_VOICE_PATHS = {
    "ro": BASE_DIR / "02.MP3",
    "ru": BASE_DIR / "01.MP3",
}

# Adresa portofelului USDT (rețeaua TRC-20)
TRC20_WALLET = "TJhAk5TXLUyxVNyNoTgCKUfTGUs25arLjn"

# ==============================================
# TEXTELE BOTULUI (ro / ru)
# ==============================================

LANGUAGE_PROMPT_TEXT = (
    "🌍 <b>Alege limba / Выберите язык:</b>"
)

TEXTS = {
    "ro": {
        "btn_get": "✨ Obține",
        "btn_back": "⬅️ Înapoi",
        "btn_crypto": "🪙 Crypto (USDT TRC-20)",
        "btn_stars": "⭐️ Stele Telegram",
        "btn_paid": "✅ Am achitat",
        "btn_pay_stars": "⭐️ Achită ({price_stars})",
        "overview": (
            "🔥 <b>Cea mai bună aplicație pentru a afla dacă te înșală persoana iubită!</b>\n\n"
            "✅ Ușor de folosit pe orice telefon sau calculator!\n"
            "♾️ Primești aplicația pentru totdeauna!\n\n"
            "Apasă butonul de mai jos 👇"
        ),
        "choose": (
            "🔥 <b>Ofertă specială valabilă 24 de ore!</b>\n\n"
            "👇 <b>Alege posibilitățile programei:</b>\n\n"
            "<b>1)</b> Dacă alegi prima variantă, primești: afli ultima vizită pe TikTok, afli pe ce site-uri a fost iubita/iubitul — <s>$20</s> <b>$6</b>\n\n"
            "<b>2)</b> Dacă alegi varianta 2, primești: afli ultima vizită pe TikTok, afli pe ce site-uri a fost iubita/iubitul, afli activitatea prietenilor și a like-urilor, afli la ce oră a vizitat site-urile — <s>$35</s> <b>$12</b>\n\n"
            "<b>3)</b> Dacă alegi varianta 3, primești: toate funcțiile numite + primești acces la foto ca să le vezi + primești acces la profil ca să poți scrie persoanei de pe un cont fals ca să nu afle — <s>$100</s> <b>$24 💎</b>"
        ),
        "plan_titles": {"sub_1": "Varianta 1", "sub_2": "Varianta 2", "sub_3": "Varianta 3"},
        "plan_buttons": {
            "sub_1": "Varianta 1 — $6",
            "sub_2": "Varianta 2 — $12",
            "sub_3": "Varianta 3 — $24 💎",
        },
        "plan_descs": {
            "sub_1": "afli ultima vizită pe TikTok, afli pe ce site-uri a fost iubita/iubitul",
            "sub_2": "afli ultima vizită pe TikTok, afli pe ce site-uri a fost iubita/iubitul, afli activitatea prietenilor și a like-urilor, afli la ce oră a vizitat site-urile",
            "sub_3": "toate funcțiile numite + acces la foto ca să le vezi + acces la profil ca să poți scrie persoanei de pe un cont fals ca să nu afle",
        },
        "choose_pay": "📦 <b>{title}</b>\nInclude: <i>{desc}</i>\n\n💳 <b>Alege metoda de plată:</b>",
        "crypto": (
            "🪙 <b>Plata prin Crypto (USDT TRC-20)</b>\n\n"
            "Plan: <b>{title}</b>\n\n"
            "<b>Cum achiți:</b>\n"
            "1️⃣ Intră în bursa ta (<b>Binance</b>, <b>Bybit</b>, <b>OKX</b>) sau portofel (<b>TrustWallet</b>).\n"
            "2️⃣ Alege rețeaua <b>TRC-20 (TRON)</b>.\n"
            "3️⃣ Trimite <b>exact {amount} USDT</b> la adresa de mai jos (apasă pentru copiere):\n\n"
            "<code>{wallet}</code>\n\n"
            "⚡️ <i>Botul îți va livra automat accesul imediat ce vede tranzacția confirmată.</i>\n\n"
            "După transfer, apasă butonul <b>«✅ Am achitat»</b> 👇"
        ),
        "stars": (
            "⭐️ <b>Plata cu Stele Telegram</b>\n\n"
            "Plan: <b>{title}</b> — <b>{price_stars}</b>\n\n"
            "Apasă butonul <b>Achită</b> de mai jos, iar botul te va adăuga imediat în canalul unde se află aplicația pentru descărcare 👇"
        ),
        "stars_voice_hint": "🎧 Dacă nu reușești să achiți, atunci ascultă acest mesaj vocal:",
        "not_paid": "❌ Nu ai achitat încă! Efectuează transferul exact și așteaptă confirmarea.",
        "wait_msg": "⏳ Așteaptă încă {wait_str} înainte de a verifica din nou.",
        "blocked_msg": "🚫 Verificarea este blocată. Încearcă din nou peste {wait_str}.",
        "blocked_24h": "🚫 Ai încercat de prea multe ori fără plată. Verificarea este blocată pentru 24 de ore.",
        "unavailable": "Variantă indisponibilă.",
    },
    "ru": {
        "btn_get": "✨ Получить",
        "btn_back": "⬅️ Назад",
        "btn_crypto": "🪙 Крипта (USDT TRC-20)",
        "btn_stars": "⭐️ Звёзды Telegram",
        "btn_paid": "✅ Я оплатил",
        "btn_pay_stars": "⭐️ Оплатить ({price_stars})",
        "overview": (
            "🔥 <b>Лучшее приложение, чтобы узнать, изменяет ли вам любимый человек!</b>\n\n"
            "✅ Легко использовать на любом телефоне или компьютере!\n"
            "♾️ Вы получаете приложение навсегда!\n\n"
            "Нажмите кнопку ниже 👇"
        ),
        "choose": (
            "🔥 <b>Специальное предложение действует 24 часа!</b>\n\n"
            "👇 <b>Выберите возможности программы:</b>\n\n"
            "<b>1)</b> Если выберете 1-й вариант, получите: узнаёте последний визит в TikTok, узнаёте, на каких сайтах была девушка/парень — <s>$20</s> <b>$6</b>\n\n"
            "<b>2)</b> Если выберете 2-й вариант, получите: узнаёте последний визит в TikTok, узнаёте, на каких сайтах была девушка/парень, узнаёте активность друзей и лайков, узнаёте, во сколько посещались сайты — <s>$35</s> <b>$12</b>\n\n"
            "<b>3)</b> Если выберете 3-й вариант, получите: все перечисленные функции + доступ к фото, чтобы их видеть + доступ к профилю, чтобы писать человеку с фейк-аккаунта и он не узнал — <s>$100</s> <b>$24 💎</b>"
        ),
        "plan_titles": {"sub_1": "Вариант 1", "sub_2": "Вариант 2", "sub_3": "Вариант 3"},
        "plan_buttons": {
            "sub_1": "Вариант 1 — $6",
            "sub_2": "Вариант 2 — $12",
            "sub_3": "Вариант 3 — $24 💎",
        },
        "plan_descs": {
            "sub_1": "узнаёте последний визит в TikTok, на каких сайтах была девушка/парень",
            "sub_2": "узнаёте последний визит в TikTok, на каких сайтах была девушка/парень, активность друзей и лайков, во сколько посещались сайты",
            "sub_3": "все перечисленные функции + доступ к фото + доступ к профилю, чтобы писать с фейк-аккаунта и никто не узнал",
        },
        "choose_pay": "📦 <b>{title}</b>\nВключает: <i>{desc}</i>\n\n💳 <b>Выберите способ оплаты:</b>",
        "crypto": (
            "🪙 <b>Оплата криптовалютой (USDT TRC-20)</b>\n\n"
            "Тариф: <b>{title}</b>\n\n"
            "<b>Как оплатить:</b>\n"
            "1️⃣ Зайдите на свою биржу (<b>Binance</b>, <b>Bybit</b>, <b>OKX</b>) или кошелёк (<b>TrustWallet</b>).\n"
            "2️⃣ Выберите сеть <b>TRC-20 (TRON)</b>.\n"
            "3️⃣ Отправьте <b>ровно {amount} USDT</b> на адрес ниже (нажмите, чтобы скопировать):\n\n"
            "<code>{wallet}</code>\n\n"
            "⚡️ <i>Бот автоматически выдаст вам доступ сразу после подтверждения транзакции.</i>\n\n"
            "После перевода нажмите кнопку <b>«✅ Я оплатил»</b> 👇"
        ),
        "stars": (
            "⭐️ <b>Оплата звёздами Telegram</b>\n\n"
            "Тариф: <b>{title}</b> — <b>{price_stars}</b>\n\n"
            "Нажмите кнопку <b>Оплатить</b> ниже, и бот сразу добавит вас в канал, где лежит приложение для скачивания 👇"
        ),
        "stars_voice_hint": "🎧 Если не получается оплатить, тогда послушайте это:",
        "not_paid": "❌ Оплата ещё не поступила! Выполните точный перевод и дождитесь подтверждения.",
        "wait_msg": "⏳ Подождите ещё {wait_str} перед следующей проверкой.",
        "blocked_msg": "🚫 Проверка заблокирована. Попробуйте снова через {wait_str}.",
        "blocked_24h": "🚫 Слишком много попыток без оплаты. Проверка заблокирована на 24 часа.",
        "unavailable": "Вариант недоступен.",
    },
}

# Păstrăm și constantele implicite (ro) pentru compatibilitate
OVERVIEW_TEXT = TEXTS["ro"]["overview"]
CHOOSE_SUBSCRIPTION_TEXT = TEXTS["ro"]["choose"]

# ==============================================
# SUPER OFERTĂ 24H — PACHET MAXIM LA $5
# ==============================================
PROMO_URL_STARS = "https://t.me/+WSZ6-34yzrsxYWUx"
PROMO_PHOTO_PATH = BASE_DIR / "Снимок экрана 2026-11-25 232938.png"

PROMO_POST_TEXT = (
    "🔥 <b>SUPER OFERTĂ — DOAR 24 DE ORE!</b> 🔥\n\n"
    "Tot pachetul <b>MAXIM (TOATE FUNCȚIILE INCLUSE)</b> acum la un preț unic: "
    "<s>$100</s> <b>$5</b>! 💎\n\n"
    "<b>Ce primești în pachetul complet:</b>\n"
    "• 📍 Adresă + Număr de telefon\n"
    "• 🗺 Geolocație pe hartă (satelit)\n"
    "• 📞 Istoria apelurilor + Marca telefonului\n"
    "• 🎧 Redarea apelului audio\n\n"
    "⏳ Oferta este valabilă <b>doar 24 de ore</b>. Apasă butonul de mai jos "
    "pentru a obține accesul complet 👇"
)

# 3 variante de cumpărare
SUBSCRIPTIONS = {
    "sub_1": {
        "button": "Varianta 1 — $6",
        "title": "Varianta 1",
        "price_stars": "250 ⭐️",
        "price_usd": "$6",
        "description": "afli ultima vizită pe TikTok, afli pe ce site-uri a fost iubita/iubitul",
        "url": "https://t.me/+Eyk81fWLaLgyZTlk",
    },
    "sub_2": {
        "button": "Varianta 2 — $12",
        "title": "Varianta 2",
        "price_stars": "500 ⭐️",
        "price_usd": "$12",
        "description": "afli ultima vizită pe TikTok, afli pe ce site-uri a fost iubita/iubitul, afli activitatea prietenilor și a like-urilor, afli la ce oră a vizitat site-urile",
        "url": "https://t.me/+YhFLrai3nb45OGY0",
    },
    "sub_3": {
        "button": "Varianta 3 — $24 💎",
        "title": "Varianta 3",
        "price_stars": "1000 ⭐️",
        "price_usd": "$24",
        "description": "toate funcțiile numite + acces la foto ca să le vezi + acces la profil ca să poți scrie persoanei de pe un cont fals ca să nu afle",
        "url": "https://t.me/+AU1cYqzWVPY0ZTM0",
    },
}

ORDER_SENT_TEXT = (
    "✅ <b>Cererea ta a fost trimisă!</b>\n\n"
    "Plan selectat: <b>{title}</b> ({price})\n\n"
    "Am primit solicitarea și te voi contacta în cel mai scurt timp "
    "pentru activare și livrarea instrucțiunilor."
)
