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
    BASE_DIR / "Снимок экрана 2026-12-11 175817.png",
    BASE_DIR / "Снимок экрана 2026-12-11 175910.png",
    BASE_DIR / "Снимок экрана 2026-12-11 175931.png",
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
TRC20_WALLET = "TGGScFDZhsZ65FdUSt6ST49dtVWmd4vUjo"

# ==============================================
# TEXTELE BOTULUI (ro / ru)
# ==============================================

LANGUAGE_PROMPT_TEXT = (
    "🌍 <b>Alege limba / Выберите язык:</b>"
)

BOT_DESCRIPTION = "Află ce face iubitul/iubita ta pe Instagram, TikTok și Facebook 👀📱"

TEXTS = {
    "ro": {
        "btn_get": "✨ Obține",
        "btn_back": "⬅️ Înapoi",
        "btn_crypto": "🪙 Crypto (USDT TRC-20)",
        "btn_stars": "⭐️ Stele Telegram",
        "btn_paid": "✅ Am achitat",
        "btn_pay_stars": "⭐️ Achită ({price_stars})",
        "overview": (
            "Află ce face iubitul/iubita ta pe Instagram, TikTok și Facebook 👀📱\n"
            "Află cine te vorbește pe la spate și trimite story-urile la prieteni în privat 🤫📩\n"
            "Află ce conturi false are persoana, ca să știi când îți privește story-ul 🕵️‍♂️👀\n"
            "Află la cine pune like și comentariu iubirea ta ❤️💬\n\n"
            "Apasă butonul de mai jos 👇"
        ),
        "choose": (
            "🔥 <b>Ofertă specială valabilă 24 de ore!</b>\n\n"
            "👇 <b>Alege posibilitățile programei:</b>\n\n"
            "<b>1)</b> Primești: like-urile și comentariile le vezi, cine a intrat în profilul tău pe Insta, cine a trimis story-ul tău cuiva — <s>$20</s> <b>$6</b>\n\n"
            "<b>2)</b> Primești: toate funcțiile programei, inclusiv: vezi cine a ascuns story-ul de tine, vezi profilurile fake ale persoanei dorite — <s>$100</s> <b>$12 💎</b>"
        ),
        "plan_titles": {"sub_1": "Varianta 1", "sub_2": "Varianta 2"},
        "plan_buttons": {
            "sub_1": "Varianta 1 — $6",
            "sub_2": "Varianta 2 — $12 💎",
        },
        "plan_descs": {
            "sub_1": "vezi like-urile și comentariile, cine a intrat în profilul tău pe Insta, cine a trimis story-ul tău cuiva",
            "sub_2": "toate funcțiile programei, inclusiv: vezi cine a ascuns story-ul de tine, vezi profilurile fake ale persoanei dorite",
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
            "Узнай, что делает твой парень/твоя девушка в Instagram, TikTok и Facebook 👀📱\n"
            "Узнай, кто обсуждает тебя за спиной и пересылает твои сторис друзьям в личку 🤫📩\n"
            "Узнай, какие фейк-аккаунты есть у человека, чтобы знать, когда он смотрит твои сторис 🕵️‍♂️👀\n"
            "Узнай, кому ставит лайки и пишет комментарии твоя любовь ❤️💬\n\n"
            "Нажмите кнопку ниже 👇"
        ),
        "choose": (
            "🔥 <b>Специальное предложение действует 24 часа!</b>\n\n"
            "👇 <b>Выберите возможности программы:</b>\n\n"
            "<b>1)</b> Получаете: видите лайки и комментарии, кто заходил в ваш профиль в Insta, кто пересылал ваши сторис — <s>$20</s> <b>$6</b>\n\n"
            "<b>2)</b> Получаете: все функции программы, включая: видите, кто скрыл от вас сторис, видите фейк-профили нужного человека — <s>$100</s> <b>$12 💎</b>"
        ),
        "plan_titles": {"sub_1": "Вариант 1", "sub_2": "Вариант 2"},
        "plan_buttons": {
            "sub_1": "Вариант 1 — $6",
            "sub_2": "Вариант 2 — $12 💎",
        },
        "plan_descs": {
            "sub_1": "видите лайки и комментарии, кто заходил в ваш профиль в Insta, кто пересылал ваши сторис",
            "sub_2": "все функции программы, включая: видите, кто скрыл от вас сторис, видите фейк-профили нужного человека",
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

# 2 variante de cumpărare
SUBSCRIPTIONS = {
    "sub_1": {
        "button": "Varianta 1 — $6",
        "title": "Varianta 1",
        "price_stars": "250 ⭐️",
        "price_usd": "$6",
        "description": "vezi like-urile și comentariile, cine a intrat în profilul tău pe Insta, cine a trimis story-ul tău cuiva",
        "url": "https://t.me/+BbefxM0fZOQ0ZjQx",
    },
    "sub_2": {
        "button": "Varianta 2 — $12 💎",
        "title": "Varianta 2",
        "price_stars": "500 ⭐️",
        "price_usd": "$12",
        "description": "toate funcțiile programei, inclusiv: vezi cine a ascuns story-ul de tine, vezi profilurile fake ale persoanei dorite",
        "url": "https://t.me/+ioutD8s9-ZBkOGZh",
    },
}

ORDER_SENT_TEXT = (
    "✅ <b>Cererea ta a fost trimisă!</b>\n\n"
    "Plan selectat: <b>{title}</b> ({price})\n\n"
    "Am primit solicitarea și te voi contacta în cel mai scurt timp "
    "pentru activare și livrarea instrucțiunilor."
)
