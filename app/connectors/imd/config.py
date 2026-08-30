"""
AEGIS Backend - IMD Connector Configuration
=============================================
Environment-driven configuration for the India Meteorological Department
connector.

PROTOTYPE MODE (SIH MVP):
  This connector operates in Prototype Mode by default.
  No external API key is required. Set AEGIS_IMD_API_KEY to empty ("")
  to run entirely on internally generated prototype data.

  The configuration schema is production-compatible. When official IMD
  API access is required in the future, simply set AEGIS_IMD_API_KEY
  in the .env file — no structural changes needed.

Official API Portal : https://api.imd.gov.in
API Reference       : https://api.imd.gov.in/public/api_reference.html
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class IMDSettings(BaseSettings):
    """
    IMD-specific configuration loaded from environment variables.

    All variables use the AEGIS_ prefix (consistent with the global
    settings convention established in Module 1).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="AEGIS_",
        case_sensitive=False,
        extra="ignore",
    )

    # ── IMD API ───────────────────────────────────────────────────────────────
    # Official IMD API base URL (source: api.imd.gov.in)
    imd_base_url: str = "https://api.imd.gov.in/api/v1"

    # Optional: official IMD API key for future production integration.
    # Leave empty ("") to operate in Prototype Mode (default for SIH MVP).
    imd_api_key: str = ""

    # HTTP request timeout in seconds (used when live API is enabled)
    imd_timeout_seconds: int = 30

    # Maximum retries on transient network errors (live mode only)
    imd_max_retries: int = 3

    # Set to False to disable the connector entirely (useful in CI)
    imd_enabled: bool = True

    # Prototype Mode flag.
    # True  = serve internally generated prototype data (SIH MVP default).
    # False = use live IMD API (requires AEGIS_IMD_API_KEY to be set).
    imd_use_mock_fallback: bool = True

    @property
    def imd_headers(self) -> dict:
        """
        Build the HTTP headers required by the IMD API.
        The Authorization header is only added when a key is configured.
        """
        headers: dict = {
            "Accept": "application/json",
            "User-Agent": "AEGIS-Backend/1.0 (SIH-MVP)",
        }
        if self.imd_api_key:
            # TODO: Confirm the exact header name from the IMD API portal
            #       documentation after registration.  Common patterns are:
            #         Authorization: Bearer <key>
            #         x-api-key: <key>
            headers["Authorization"] = f"Bearer {self.imd_api_key}"
        return headers

    @property
    def is_api_key_configured(self) -> bool:
        """True when an API key has been set in the environment."""
        return bool(self.imd_api_key and self.imd_api_key.strip())


@lru_cache(maxsize=1)
def get_imd_settings() -> IMDSettings:
    """Cached singleton IMD settings."""
    return IMDSettings()
