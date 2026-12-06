import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "").strip()
    admin_id: int | None = (
        int(os.getenv("ADMIN_ID").strip())
        if os.getenv("ADMIN_ID", "").strip().isdigit()
        else 8952711819
    )


settings = Settings()

MAINTENANCE_TEXT = (
    "⚠️ <b>Botul este temporar indisponibil.</b>\n"
    "Momentan serviciul este oprit și nu funcționează. Vă mulțumim pentru înțelegere!\n\n"
    "⚠️ <b>Бот временно не работает.</b>\n"
    "В данный момент сервис приостановлен и недоступен. Спасибо за понимание!"
)

MAINTENANCE_ALERT = "⚠️ Botul este temporar indisponibil / Бот временно не работает"
