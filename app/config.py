from __future__ import annotations

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Telegram
    bot_token: SecretStr
    bot_username: str = ""
    admin_ids: str = ""
    # Внешний адрес для webhook (на Render подхватывается RENDER_EXTERNAL_URL)
    webhook_url: str = ""
    # Прокси для Telegram API (socks5://user:pass@host:port или http://host:port)
    proxy_url: str = ""

    # Database / FSM
    database_url: str = "postgresql+asyncpg://otc:otc@localhost:5432/otc"
    use_redis_fsm: bool = False
    redis_url: str = "redis://localhost:6379/0"

    # Gift account (@GeoBank_Bot)
    telegram_api_id: int = 0
    telegram_api_hash: SecretStr = SecretStr("")
    gift_account_session: SecretStr = SecretStr("")
    gift_account_username: str = "GeoBank_Bot"

    # Brand / business
    brand_name: str = "OTC SNOW"
    brand_tagline: str = "Telegram P2P Guarantee"
    banner_path: str = "assets/banner.png"
    support_username: str = ""
    deal_lifetime_hours: int = 24
    commission_percent: float = 1.0
    referral_percent: float = 30.0
    default_language: str = "ru"
    log_level: str = "INFO"

    @property
    def admins(self) -> set[int]:
        result: set[int] = set()
        for chunk in self.admin_ids.replace(";", ",").split(","):
            chunk = chunk.strip()
            if chunk:
                result.add(int(chunk))
        return result

    def is_admin(self, tg_id: int) -> bool:
        return tg_id in self.admins

    @property
    def gift_account_configured(self) -> bool:
        return bool(
            self.telegram_api_id
            and self.telegram_api_hash.get_secret_value()
            and self.gift_account_session.get_secret_value()
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
