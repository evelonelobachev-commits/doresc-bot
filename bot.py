import asyncio
import html
import logging
import os
import sys
import time

from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    BotCommand,
    BotCommandScopeChat,
    BotCommandScopeDefault,
    BufferedInputFile,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    Message,
)

from config import (
    BOT_DESCRIPTION,
    CRYPTO_VOICE_PATHS,
    LANGUAGE_PROMPT_TEXT,
    PHOTO_PATHS,
    PHOTO_PATHS_BY_LANG,
    PROMO_PHOTO_PATH,
    PROMO_POST_TEXT,
    PROMO_URL_STARS,
    SUBSCRIPTIONS,
    TEXTS,
    TRC20_WALLET,
    VOICE_PATH,
    settings,
)
from db import (
    clear_promo_stats,
    close_db,
    count_users,
    get_all_user_ids,
    get_all_user_langs,
    get_all_users,
    get_promo_stats,
    get_recent_users,
    init_db,
    save_user,
    save_user_lang,
    track_promo_click,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("locator_bot")


_user_langs: dict[int, str] = {}


def get_lang(user_id: int | None, msg_text: str | None = None) -> str:
    if user_id is not None and user_id in _user_langs:
        lang = _user_langs[user_id]
        if lang in TEXTS:
            return lang
    if msg_text:
        if any(w in msg_text for w in ("Оплата", "Тариф", "Вариант", "Выберите", "Лучший", "Лучшее")):
            return "ru"
    return "ro"


def language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🇲🇩 Română", callback_data="lang:ro")],
            [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru")],
        ]
    )


def promo_post_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔥 Cumpără TOTUL — $5", callback_data="promo_buy")],
        ]
    )


def promo_payment_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🪙 Crypto (USDT TRC-20)", callback_data="promo_crypto")],
            [InlineKeyboardButton(text="⭐️ Stele Telegram", callback_data="promo_stars")],
            [InlineKeyboardButton(text="⬅️ Înapoi", callback_data="promo_back")],
        ]
    )


def promo_crypto_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Am achitat", callback_data="check_crypto:promo_5")],
            [InlineKeyboardButton(text="⬅️ Înapoi", callback_data="promo_buy")],
        ]
    )


def promo_stars_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⭐️ Achită cu Stele", url=PROMO_URL_STARS)],
            [InlineKeyboardButton(text="⬅️ Înapoi", callback_data="promo_buy")],
        ]
    )


def start_keyboard(lang: str = "ro") -> InlineKeyboardMarkup:
    t = TEXTS[lang]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t["btn_get"], callback_data="get_access")],
        ]
    )


def subscriptions_keyboard(lang: str = "ro") -> InlineKeyboardMarkup:
    t = TEXTS[lang]
    buttons = [
        [InlineKeyboardButton(text=t["plan_buttons"][key], callback_data=f"plan:{key}")]
        for key in SUBSCRIPTIONS
    ]
    buttons.append([InlineKeyboardButton(text=t["btn_back"], callback_data="back_overview")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def payment_method_keyboard(plan_key: str, lang: str = "ro") -> InlineKeyboardMarkup:
    t = TEXTS[lang]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t["btn_crypto"], callback_data=f"pay_crypto:{plan_key}")],
            [InlineKeyboardButton(text=t["btn_stars"], callback_data=f"pay_stars:{plan_key}")],
            [InlineKeyboardButton(text=t["btn_back"], callback_data="get_access")],
        ]
    )


def crypto_keyboard(plan_key: str, lang: str = "ro") -> InlineKeyboardMarkup:
    t = TEXTS[lang]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t["btn_paid"], callback_data=f"check_crypto:{plan_key}")],
            [InlineKeyboardButton(text=t["btn_back"], callback_data=f"plan:{plan_key}")],
        ]
    )


def stars_keyboard(plan_key: str, lang: str = "ro") -> InlineKeyboardMarkup:
    t = TEXTS[lang]
    plan = SUBSCRIPTIONS[plan_key]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t["btn_pay_stars"].format(price_stars=plan["price_stars"]),
                    url=plan["url"],
                )
            ],
            [InlineKeyboardButton(text=t["btn_back"], callback_data=f"plan:{plan_key}")],
        ]
    )


async def notify_admin(
    bot: Bot,
    user_id: int,
    username: str | None,
    full_name: str,
    action: str,
) -> None:
    if not settings.admin_id:
        return
    tag = f"@{username}" if username else f"id:{user_id}"
    safe_name = html.escape(full_name or "")
    text = f"🔔 <b>{action}</b>\nClient: {safe_name} ({tag})\nID: <code>{user_id}</code>"
    try:
        await bot.send_message(chat_id=settings.admin_id, text=text)
    except Exception as exc:
        logger.warning("Nu s-a putut trimite notificarea către admin: %s", exc)


async def safe_edit(callback: CallbackQuery, text: str, reply_markup: InlineKeyboardMarkup) -> None:
    if not callback.message:
        return
    try:
        await callback.message.edit_text(text=text, reply_markup=reply_markup)
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc).lower():
            raise


dp = Dispatcher()

# Anti-spam pentru butonul «Am achitat»: max 3 încercări (pauză 5 min), a 4-a blochează 24h
_crypto_rate_limits: dict[int, dict[str, float | int]] = {}


def _format_wait_time(seconds: int) -> str:
    if seconds >= 3600:
        hours = seconds // 3600
        mins = (seconds % 3600) // 60
        return f"{hours} ore {mins} min" if mins else f"{hours} ore"
    mins = seconds // 60
    secs = seconds % 60
    if mins > 0:
        return f"{mins} min {secs} sec"
    return f"{secs} sec"


def check_crypto_rate_limit(
    user_id: int, now: float | None = None, lang: str = "ro"
) -> tuple[bool, str | None]:
    t = TEXTS.get(lang, TEXTS["ro"])
    current = time.monotonic() if now is None else now
    state = _crypto_rate_limits.get(user_id)

    if state and float(state["blocked_until"]) > current:
        remaining = max(1, int(float(state["blocked_until"]) - current))
        wait_str = _format_wait_time(remaining)
        if int(state["attempts"]) >= 4:
            return False, t["blocked_msg"].format(wait_str=wait_str)
        return False, t["wait_msg"].format(wait_str=wait_str)

    if state and int(state["attempts"]) >= 4:
        state["attempts"] = 0

    if state is None:
        state = {"attempts": 0, "blocked_until": 0.0}
        _crypto_rate_limits[user_id] = state

    state["attempts"] = int(state["attempts"]) + 1
    if int(state["attempts"]) <= 3:
        state["blocked_until"] = current + 300  # 5 minute
        return True, None

    state["blocked_until"] = current + 86400  # 24 ore
    return False, t["blocked_24h"]


# Cache pentru file_id (trimite pozele și mesajele vocale instant, fără reîncărcare pe server)
_photo_file_ids: dict[str, str] = {}
_voice_cache: dict[str, tuple[str, bool]] = {}


async def send_cached_photo_chat(bot: Bot, chat_id: int, photo_path) -> None:
    if not photo_path.exists():
        return
    key = str(photo_path)
    cached_id = _photo_file_ids.get(key)
    if cached_id:
        try:
            await bot.send_photo(chat_id=chat_id, photo=cached_id)
            return
        except TelegramBadRequest:
            _photo_file_ids.pop(key, None)

    sent = await bot.send_photo(chat_id=chat_id, photo=FSInputFile(photo_path))
    if sent.photo:
        _photo_file_ids[key] = sent.photo[-1].file_id


async def send_cached_voice_chat(bot: Bot, chat_id: int, voice_path) -> None:
    if not voice_path.exists():
        return
    key = str(voice_path)
    cached = _voice_cache.get(key)
    if cached:
        file_id, is_voice = cached
        try:
            if is_voice:
                await bot.send_voice(chat_id=chat_id, voice=file_id)
            else:
                await bot.send_audio(chat_id=chat_id, audio=file_id)
            return
        except TelegramBadRequest:
            _voice_cache.pop(key, None)

    try:
        sent = await bot.send_voice(chat_id=chat_id, voice=FSInputFile(voice_path))
        if sent.voice:
            _voice_cache[key] = (sent.voice.file_id, True)
    except TelegramBadRequest:
        sent = await bot.send_audio(chat_id=chat_id, audio=FSInputFile(voice_path))
        if sent.audio:
            _voice_cache[key] = (sent.audio.file_id, False)


async def send_cached_voice(message: Message, voice_path) -> None:
    if message.bot:
        await send_cached_voice_chat(message.bot, message.chat.id, voice_path)

# Anti-flood ușor pentru /start: pauză 3s; >10 /start într-un minut -> pauză 10 min (nu afectează adminul)
_start_rate_limits: dict[int, dict[str, object]] = {}


def check_start_rate_limit(user_id: int, now: float | None = None) -> bool:
    if settings.admin_id and user_id == settings.admin_id:
        return True

    current = time.monotonic() if now is None else now
    state = _start_rate_limits.get(user_id)
    if state is None:
        state = {"last": 0.0, "muted_until": 0.0, "timestamps": []}
        _start_rate_limits[user_id] = state

    if float(state["muted_until"]) > current:  # type: ignore[arg-type]
        return False

    if current - float(state["last"]) < 3.0:  # type: ignore[arg-type]
        return False

    timestamps = [t for t in state["timestamps"] if current - t <= 60.0]  # type: ignore[attr-defined]
    if len(timestamps) >= 10:
        state["timestamps"] = []
        state["muted_until"] = current + 600.0  # 10 minute
        return False

    timestamps.append(current)
    state["timestamps"] = timestamps
    state["last"] = current
    return True


@dp.message(CommandStart())
async def cmd_start(message: Message, bot: Bot) -> None:
    if message.from_user:
        if not check_start_rate_limit(message.from_user.id):
            return
        await save_user(
            user_id=message.from_user.id,
            username=message.from_user.username,
            full_name=message.from_user.full_name,
        )

    await message.answer(text=LANGUAGE_PROMPT_TEXT, reply_markup=language_keyboard())


@dp.callback_query(F.data.startswith("lang:"))
async def cb_select_language(callback: CallbackQuery) -> None:
    lang = callback.data.split(":", 1)[1]
    if lang not in TEXTS:
        lang = "ro"
    if callback.from_user:
        _user_langs[callback.from_user.id] = lang
        await save_user_lang(callback.from_user.id, lang)

    await callback.answer()
    if not callback.message:
        return

    try:
        await callback.message.delete()
    except TelegramBadRequest:
        pass

    lang_photos = PHOTO_PATHS_BY_LANG.get(lang, PHOTO_PATHS)
    existing_photos = [p for p in lang_photos if p.exists()]
    if existing_photos:
        media_items = []
        for path in existing_photos:
            cached_id = _photo_file_ids.get(str(path))
            media_items.append(cached_id if cached_id else FSInputFile(path))

        try:
            if len(existing_photos) == 1:
                sent = await callback.message.answer_photo(photo=media_items[0])
                if sent.photo:
                    _photo_file_ids[str(existing_photos[0])] = sent.photo[-1].file_id
            else:
                sent_msgs = await callback.message.answer_media_group(
                    media=[InputMediaPhoto(media=item) for item in media_items]
                )
                for path, sent in zip(existing_photos, sent_msgs):
                    if sent.photo:
                        _photo_file_ids[str(path)] = sent.photo[-1].file_id
        except TelegramBadRequest:
            for path in existing_photos:
                _photo_file_ids.pop(str(path), None)
            if len(existing_photos) == 1:
                sent = await callback.message.answer_photo(photo=FSInputFile(existing_photos[0]))
                if sent.photo:
                    _photo_file_ids[str(existing_photos[0])] = sent.photo[-1].file_id
            else:
                sent_msgs = await callback.message.answer_media_group(
                    media=[InputMediaPhoto(media=FSInputFile(p)) for p in existing_photos]
                )
                for path, sent in zip(existing_photos, sent_msgs):
                    if sent.photo:
                        _photo_file_ids[str(path)] = sent.photo[-1].file_id
    else:
        logger.warning("Nu au fost găsite fotografiile configurate în PHOTO_PATHS.")

    await callback.message.answer(
        text=TEXTS[lang]["overview"],
        reply_markup=start_keyboard(lang),
    )


@dp.message(Command("stats"))
async def cmd_stats(message: Message) -> None:
    if not message.from_user or message.from_user.id != settings.admin_id:
        return
    total = await count_users()
    recent = await get_recent_users(limit=10)
    lines = [f"👥 Total utilizatori salvați în bază: <b>{total}</b>"]
    if recent:
        lines.append("\n<b>Ultimii utilizatori:</b>")
        for uid, uname, fname in recent:
            tag = f"@{uname}" if uname else "fără username"
            safe_name = html.escape(fname or "")
            lines.append(f"• <code>{uid}</code> — {safe_name} ({tag})")
    await message.answer("\n".join(lines))


@dp.message(Command("users"))
async def cmd_users(message: Message) -> None:
    if not message.from_user or message.from_user.id != settings.admin_id:
        return
    users = await get_all_users()
    if not users:
        await message.answer("Baza de utilizatori este goală.")
        return
    lines = [
        f"{i}. ID: {uid} | @{uname or '-'} | {fname or '-'} | {created}"
        for i, (uid, uname, fname, created) in enumerate(users, start=1)
    ]
    content = "\n".join(lines).encode("utf-8")
    doc = BufferedInputFile(content, filename="users.txt")
    await message.answer_document(doc, caption=f"📋 Toți utilizatorii ({len(users)})")


@dp.message(Command("broadcast"))
async def cmd_broadcast(message: Message, bot: Bot) -> None:
    if not message.from_user or message.from_user.id != settings.admin_id:
        return

    parts = (message.text or "").split(maxsplit=1)
    text_to_send = parts[1].strip() if len(parts) > 1 else ""
    reply_msg = message.reply_to_message

    if not text_to_send and not reply_msg:
        await message.answer(
            "📣 <b>Cum faci o distribuire (рассылка):</b>\n\n"
            "1️⃣ Scrie: <code>/broadcast Textul mesajului...</code>\n"
            "2️⃣ Sau trimite orice mesaj (poză, video, text) și dă <b>Reply</b> la el cu <code>/broadcast</code>."
        )
        return

    user_ids = await get_all_user_ids()
    if not user_ids:
        await message.answer("Baza de utilizatori este goală.")
        return

    status_msg = await message.answer(f"⏳ Trimit către {len(user_ids)} utilizatori...")
    sent = 0
    failed = 0

    for uid in user_ids:
        try:
            if reply_msg:
                await bot.copy_message(
                    chat_id=uid,
                    from_chat_id=reply_msg.chat.id,
                    message_id=reply_msg.message_id,
                )
            else:
                await bot.send_message(chat_id=uid, text=text_to_send)
            sent += 1
        except (TelegramForbiddenError, TelegramBadRequest):
            failed += 1
        except Exception as exc:
            logger.warning("Eroare la trimitere către %s: %s", uid, exc)
            failed += 1
        await asyncio.sleep(0.05)

    await status_msg.edit_text(
        f"✅ <b>Distribuire finalizată!</b>\n\n"
        f"• Livrate: <b>{sent}</b>\n"
        f"• Blocate / indisponibile: <b>{failed}</b>"
    )


@dp.message(Command("promo_test"))
async def cmd_promo_test(message: Message, bot: Bot) -> None:
    if not message.from_user or message.from_user.id != settings.admin_id:
        return
    await send_cached_photo_chat(bot, message.chat.id, PROMO_PHOTO_PATH)
    await message.answer(text=PROMO_POST_TEXT, reply_markup=promo_post_keyboard())


@dp.message(Command("promo_send"))
async def cmd_promo_send(message: Message, bot: Bot) -> None:
    if not message.from_user or message.from_user.id != settings.admin_id:
        return

    user_ids = await get_all_user_ids()
    if not user_ids:
        await message.answer("Baza de utilizatori este goală.")
        return

    status_msg = await message.answer(f"⏳ Trimit oferta ($5) către {len(user_ids)} utilizatori...")
    sent = 0
    failed = 0
    kb = promo_post_keyboard()

    for uid in user_ids:
        try:
            await send_cached_photo_chat(bot, uid, PROMO_PHOTO_PATH)
            await bot.send_message(chat_id=uid, text=PROMO_POST_TEXT, reply_markup=kb)
            sent += 1
        except (TelegramForbiddenError, TelegramBadRequest):
            failed += 1
        except Exception as exc:
            logger.warning("Eroare promo către %s: %s", uid, exc)
            failed += 1
        await asyncio.sleep(0.05)

    await status_msg.edit_text(
        f"✅ <b>Oferta $5 a fost trimisă!</b>\n\n"
        f"• Livrate: <b>{sent}</b>\n"
        f"• Blocate / indisponibile: <b>{failed}</b>"
    )


@dp.message(Command("promo_reset"))
async def cmd_promo_reset(message: Message) -> None:
    if not message.from_user or message.from_user.id != settings.admin_id:
        return
    await clear_promo_stats()
    await message.answer("🗑 <b>Statisticile ofertei $5 au fost resetate la 0!</b>")


@dp.message(Command("promo_stats"))
async def cmd_promo_stats(message: Message) -> None:
    if not message.from_user or message.from_user.id != settings.admin_id:
        return
    stats = await get_promo_stats()
    await message.answer(
        "📊 <b>Statistică ofertă $5 (utilizatori unici):</b>\n\n"
        f"• 🔥 Au apăsat «Cumpără TOTUL — $5»: <b>{stats.get('promo_buy', 0)}</b>\n"
        f"• 🪙 Au ales Crypto (USDT): <b>{stats.get('promo_crypto', 0)}</b>\n"
        f"• ⭐️ Au ales Stele Telegram: <b>{stats.get('promo_stars', 0)}</b>\n"
        f"• ✅ Au apăsat «Am achitat» (Crypto): <b>{stats.get('promo_paid', 0)}</b>"
    )


@dp.callback_query(F.data == "back_overview")
async def cb_back_overview(callback: CallbackQuery) -> None:
    msg_text = callback.message.text if callback.message else None
    lang = get_lang(callback.from_user.id if callback.from_user else None, msg_text)
    await safe_edit(callback, TEXTS[lang]["overview"], start_keyboard(lang))
    await callback.answer()


@dp.callback_query(F.data == "get_access")
async def cb_get_access(callback: CallbackQuery) -> None:
    msg_text = callback.message.text if callback.message else None
    lang = get_lang(callback.from_user.id if callback.from_user else None, msg_text)
    await safe_edit(callback, TEXTS[lang]["choose"], subscriptions_keyboard(lang))
    await callback.answer()


@dp.callback_query(F.data.startswith("plan:"))
async def cb_select_plan(callback: CallbackQuery) -> None:
    if callback.message:
        _cancel_stars_voice_task(callback.message.chat.id)
    msg_text = callback.message.text if callback.message else None
    lang = get_lang(callback.from_user.id if callback.from_user else None, msg_text)
    t = TEXTS[lang]
    plan_key = callback.data.split(":", 1)[1]
    if plan_key not in SUBSCRIPTIONS:
        await callback.answer(t["unavailable"], show_alert=True)
        return

    text = t["choose_pay"].format(
        title=t["plan_titles"][plan_key],
        desc=t["plan_descs"][plan_key],
    )
    await safe_edit(callback, text, payment_method_keyboard(plan_key, lang))
    await callback.answer()


@dp.callback_query(F.data.startswith("pay_crypto:"))
async def cb_pay_crypto(callback: CallbackQuery) -> None:
    if callback.message:
        _cancel_stars_voice_task(callback.message.chat.id)
    msg_text = callback.message.text if callback.message else None
    lang = get_lang(callback.from_user.id if callback.from_user else None, msg_text)
    t = TEXTS[lang]
    plan_key = callback.data.split(":", 1)[1]
    plan = SUBSCRIPTIONS.get(plan_key)
    if not plan:
        await callback.answer(t["unavailable"], show_alert=True)
        return

    amount_usdt = plan["price_usd"].lstrip("$")
    text = t["crypto"].format(
        title=t["plan_titles"][plan_key],
        amount=amount_usdt,
        wallet=TRC20_WALLET,
    )
    await safe_edit(callback, text, crypto_keyboard(plan_key, lang))
    if callback.message:
        crypto_voice = CRYPTO_VOICE_PATHS.get(lang, CRYPTO_VOICE_PATHS["ro"])
        await send_cached_voice(callback.message, crypto_voice)
    await callback.answer()


@dp.callback_query(F.data.startswith("check_crypto:"))
async def cb_check_crypto(callback: CallbackQuery, bot: Bot) -> None:
    if not callback.from_user:
        return

    user = callback.from_user
    msg_text = callback.message.text if callback.message else None
    lang = get_lang(user.id, msg_text)
    t = TEXTS[lang]
    allowed, limit_msg = check_crypto_rate_limit(user.id, lang=lang)
    if not allowed:
        await callback.answer(limit_msg, show_alert=True)
        return

    plan_key = callback.data.split(":", 1)[1]
    if plan_key == "promo_5":
        await track_promo_click(user.id, "promo_paid")
        await notify_admin(
            bot=bot,
            user_id=user.id,
            username=user.username,
            full_name=user.full_name,
            action="A apăsat «Am achitat» (Crypto $5 — Super Ofertă 24h)",
        )
    else:
        plan = SUBSCRIPTIONS.get(plan_key)
        if plan:
            await notify_admin(
                bot=bot,
                user_id=user.id,
                username=user.username,
                full_name=user.full_name,
                action=f"A apăsat «Am achitat» (Crypto {plan['price_usd']} — {plan['title']})",
            )
    await callback.answer(t["not_paid"], show_alert=True)


@dp.callback_query(F.data == "promo_back")
async def cb_promo_back(callback: CallbackQuery) -> None:
    await safe_edit(callback, PROMO_POST_TEXT, promo_post_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "promo_buy")
async def cb_promo_buy(callback: CallbackQuery) -> None:
    if callback.from_user:
        await track_promo_click(callback.from_user.id, "promo_buy")
    text = (
        "🔥 <b>Pachet Maxim (TOATE FUNCȚIILE) — $5</b>\n\n"
        "💳 <b>Alege metoda de plată:</b>"
    )
    await safe_edit(callback, text, promo_payment_keyboard())
    await callback.answer()


@dp.callback_query(F.data == "promo_crypto")
async def cb_promo_crypto(callback: CallbackQuery) -> None:
    if callback.from_user:
        await track_promo_click(callback.from_user.id, "promo_crypto")
    msg_text = callback.message.text if callback.message else None
    lang = get_lang(callback.from_user.id if callback.from_user else None, msg_text)
    t = TEXTS[lang]
    text = t["crypto"].format(
        title="Pachet Maxim ($5 — Ofertă 24h)",
        amount="5",
        wallet=TRC20_WALLET,
    )
    await safe_edit(callback, text, promo_crypto_keyboard())
    if callback.message:
        crypto_voice = CRYPTO_VOICE_PATHS.get(lang, CRYPTO_VOICE_PATHS["ro"])
        await send_cached_voice(callback.message, crypto_voice)
    await callback.answer()


@dp.callback_query(F.data == "promo_stars")
async def cb_promo_stars(callback: CallbackQuery) -> None:
    if callback.from_user:
        await track_promo_click(callback.from_user.id, "promo_stars")
    text = (
        "⭐️ <b>Plata cu Stele Telegram — Ofertă $5</b>\n\n"
        "Plan: <b>Pachet Maxim (TOATE FUNCȚIILE)</b>\n\n"
        "Ascultă mesajul vocal de mai jos pentru a vedea cum să îți alimentezi corect "
        "balanța de Stele din profil, apoi apasă butonul <b>Achită cu Stele</b> 👇"
    )
    await safe_edit(callback, text, promo_stars_keyboard())
    if callback.message:
        await send_cached_voice(callback.message, VOICE_PATH)
    await callback.answer()


_stars_voice_tasks: dict[int, asyncio.Task] = {}


def _cancel_stars_voice_task(chat_id: int) -> None:
    task = _stars_voice_tasks.pop(chat_id, None)
    if task and not task.done():
        task.cancel()


async def _send_stars_voice_delayed(bot: Bot, chat_id: int, hint_text: str, delay: float = 10.0) -> None:
    try:
        await asyncio.sleep(delay)
        await bot.send_message(chat_id=chat_id, text=hint_text)
        await send_cached_voice_chat(bot, chat_id, VOICE_PATH)
    except asyncio.CancelledError:
        pass
    except (TelegramForbiddenError, TelegramBadRequest):
        pass
    except Exception as exc:
        logger.warning("Eroare trimitere vocală stars către %s: %s", chat_id, exc)
    finally:
        current = asyncio.current_task()
        if current and _stars_voice_tasks.get(chat_id) is current:
            _stars_voice_tasks.pop(chat_id, None)


@dp.callback_query(F.data.startswith("pay_stars:"))
async def cb_pay_stars(callback: CallbackQuery, bot: Bot) -> None:
    msg_text = callback.message.text if callback.message else None
    lang = get_lang(callback.from_user.id if callback.from_user else None, msg_text)
    t = TEXTS[lang]
    plan_key = callback.data.split(":", 1)[1]
    plan = SUBSCRIPTIONS.get(plan_key)
    if not plan:
        await callback.answer(t["unavailable"], show_alert=True)
        return

    text = t["stars"].format(
        title=t["plan_titles"][plan_key],
        price_stars=plan["price_stars"],
    )
    await safe_edit(callback, text, stars_keyboard(plan_key, lang))
    if callback.message:
        chat_id = callback.message.chat.id
        _cancel_stars_voice_task(chat_id)
        _stars_voice_tasks[chat_id] = asyncio.create_task(
            _send_stars_voice_delayed(bot, chat_id, t["stars_voice_hint"], 10.0)
        )
    await callback.answer()


async def start_healthcheck_server() -> web.AppRunner | None:
    port_raw = os.getenv("PORT", "").strip()
    if not port_raw.isdigit():
        return None

    async def handle_health(_request: web.Request) -> web.Response:
        return web.Response(text="OK")

    app = web.Application()
    app.router.add_get("/", handle_health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(port_raw))
    await site.start()
    logger.info("Healthcheck HTTP server pornit pe portul %s", port_raw)
    return runner


async def setup_bot_commands(bot: Bot) -> None:
    try:
        await bot.set_my_description(description=BOT_DESCRIPTION)
    except Exception as exc:
        logger.warning("Nu s-a putut seta descrierea botului: %s", exc)
    await bot.set_my_commands(
        commands=[
            BotCommand(command="start", description="Pornește botul"),
        ],
        scope=BotCommandScopeDefault(),
    )
    if settings.admin_id:
        await bot.set_my_commands(
            commands=[
                BotCommand(command="start", description="Pornește botul"),
                BotCommand(command="stats", description="Statistică și ultimii 10 utilizatori"),
                BotCommand(command="users", description="Descarcă lista completă (users.txt)"),
                BotCommand(command="broadcast", description="Trimite mesaj la toți utilizatorii"),
                BotCommand(command="promo_test", description="Previzualizare ofertă $5 (doar tu)"),
                BotCommand(command="promo_send", description="Trimite oferta $5 la toți"),
                BotCommand(command="promo_stats", description="Statistică clickuri ofertă $5"),
                BotCommand(command="promo_reset", description="Resetează statistica ofertei $5 la 0"),
            ],
            scope=BotCommandScopeChat(chat_id=settings.admin_id),
        )


async def main() -> None:
    if not settings.bot_token:
        logger.error("BOT_TOKEN lipsește din .env!")
        sys.exit(1)

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    await init_db()
    _user_langs.update(await get_all_user_langs())
    await setup_bot_commands(bot)
    runner = await start_healthcheck_server()
    try:
        logger.info("Botul a pornit și este gata.")
        await dp.start_polling(bot)
    finally:
        if runner:
            await runner.cleanup()
        await close_db()


if __name__ == "__main__":
    asyncio.run(main())
