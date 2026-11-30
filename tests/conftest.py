import subprocess

import pytest

from radar.config import load_settings
from radar.db import Database


def _es_schtasks(comando) -> bool:
    if isinstance(comando, str):
        partes = comando.strip().split()
        token = partes[0] if partes else ""
    elif isinstance(comando, (list, tuple)) and comando:
        token = str(comando[0])
    else:
        return False
    nombre = token.replace("\\", "/").rsplit("/", 1)[-1].casefold()
    return nombre in {"schtasks", "schtasks.exe"}


@pytest.fixture(autouse=True)
def _sin_schtasks(monkeypatch):
    """Ningún test puede registrar una tarea de Windows, esté o no en Windows."""
    real = subprocess.run

    def run(comando, *args, **kwargs):
        if _es_schtasks(comando):
            raise AssertionError(f"Un test ha intentado ejecutar schtasks: {comando}")
        return real(comando, *args, **kwargs)

    monkeypatch.setattr(subprocess, "run", run)


@pytest.fixture(autouse=True)
def _entorno_limpio(monkeypatch):
    # El .env del PC no puede volver a meter variables que el test acaba de quitar.
    monkeypatch.setattr("radar.config.load_dotenv", lambda: None)
    for key in (
        "APIFY_TOKEN",
        "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY",
        "LLM_PROVIDER",
        "LLM_MODEL",
        "RADAR_LLM",
        "RADAR_CODEX_BIN",
        "RADAR_CODEX_MODEL",
        "RADAR_CODEX_TIMEOUT",
        "RADAR_LLM_DELAY_SECONDS",
        "TUBEALFRED_API_KEY",
        "APIFY_USD_PER_1000",
        "APIFY_MONTHLY_CREDIT_USD",
        "RADAR_SOURCE",
        "IG_USERNAME",
        "IG_SESSION_FILE",
        "RADAR_IG_MAX_ACCOUNTS",
        "IG_BROWSER_PROFILE",
        "RADAR_BROWSER_MAX_ACCOUNTS",
        "RADAR_BROWSER_MAX_POSTS",
        "RADAR_BROWSER_PAUSE_ACCOUNT",
        "RADAR_BROWSER_PAUSE_POST",
        "RADAR_COMMENT_WEIGHT",
        "RADAR_TT_PAUSE",
        "RADAR_TT_MAX",
        "RADAR_TT_MAX_PAGINAS",
        "RADAR_TT_VISTAS_MIN",
        "RADAR_TT_APIFY_ACTOR",
        "RADAR_IG_CREADORES_PAUSE",
        "RADAR_IG_CREADORES_MAX",
        "RADAR_IG_CREADORES_MAX_PAGINAS",
        "RADAR_IG_CREADORES_VISTAS_MIN",
        "RADAR_IG_CREADORES_REELS",
        "RADAR_IG_CREADORES_APIFY_ACTOR",
    ):
        monkeypatch.delenv(key, raising=False)


def make_settings(monkeypatch, tmp_path, **env):
    monkeypatch.setenv("RADAR_DB", str(tmp_path / "radar.sqlite"))
    monkeypatch.setenv("IG_BROWSER_PROFILE", str(tmp_path / "ig-browser"))
    for key, value in env.items():
        if value is None:
            monkeypatch.delenv(key, raising=False)
        else:
            monkeypatch.setenv(key, str(value))
    return load_settings()


def fresh_db(tmp_path) -> Database:
    return Database(tmp_path / "radar.sqlite")


@pytest.fixture
def settings(tmp_path, monkeypatch):
    return make_settings(monkeypatch, tmp_path)
