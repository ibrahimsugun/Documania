"""00.6.2, 00.6.3 — taze kurulum ilk belgeyi katalogdaki türüyle tanır (tm 100, PLAN.md §D49).

Kurulum README'deki adımlarla birebir kurulur: temiz veritabanında `alembic upgrade head`,
`python -m app.web create-admin`, `uvicorn app.main:app` (ayarlar ortam değişkenlerinden,
`create_app()`), girişten sonra `POST /api/uploads`. Katalog için elle adım
(`python -m app.catalog import`) YOKTUR: boş `known_document_types` ve taze veri dizini ile açılan
uygulama tohum kataloğu kendisi yükler. Önceden yalnız `catalog.yaml` yazılıyordu; analiz kataloğu
tablodan okuduğu için katalogdaki belge de yerleşmiyordu — canlı sağlayıcıyla "Bilinmeyen belge
türü" (DOC_TYPE_UNKNOWN + CANDIDATE_TYPE_PROPOSED), bu testin kayıtlı yanıtıyla katalogda olmayan
türü adlandıran yanıt reddi (PAGE_ANALYSIS_FAILED) ve Unresolved.

Yapay zekâ canlı çağrılmaz (kayıtlı yanıt), belge sentetiktir.
"""

from __future__ import annotations

import io
import sys
import time
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session, sessionmaker

from app.ai import PROVIDER_FACTORIES
from app.config import get_settings
from app.db.models import Document, Event, JobStatus, KnownDocumentType, UploadJob
from app.db.session import (
    create_db_engine,
    create_session_factory,
    get_engine,
    get_session_factory,
)
from app.events import EventType
from app.main import create_app
from app.web.__main__ import main as web_command
from tests.catalog.test_seed import REQUIRED_TYPES
from tests.fixtures.gen import (
    PERSON_ORNEKOVA,
    make_document_pdf_bytes,
    passport_page,
    recorded_provider,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
USERNAME = "ik-yonetici"
PASSWORD = "sentetik-parola-1"
PASSPORT = passport_page(
    PERSON_ORNEKOVA, document_number="00 0000001", expiry_date=date(2030, 1, 1)
)
NOT_PLACED = {
    EventType.DOC_TYPE_UNKNOWN,
    EventType.CANDIDATE_TYPE_PROPOSED,
    EventType.PAGE_ANALYSIS_FAILED,
}
_PROCESS_CACHES = (get_settings, get_engine, get_session_factory)


@pytest.fixture
def database_url(tmp_path: Path) -> str:
    return f"sqlite:///{(tmp_path / 'kurulum' / 'belgeee.db').as_posix()}"


@pytest.fixture
def fresh_install(
    database_url: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Path]:
    """Ortam değişkenleriyle ayarlanmış, `.env`'siz dizinde, henüz hiç açılmamış bir kurulum.

    Veri dizini yoktur (açılışta kurulur); veritabanı yalnız `alembic upgrade head` görmüştür.
    Süreç çapındaki önbelleğe alınmış ayar/motor testten önce ve sonra temizlenir.
    """
    (tmp_path / "kurulum").mkdir()
    monkeypatch.chdir(tmp_path / "kurulum")
    data_dir = tmp_path / "kurulum" / "data"
    for name, value in {
        "APP_ENV": "development",
        "DATABASE_URL": database_url,
        "DATA_DIR": str(data_dir),
        "AI_PROVIDER": "kayitli",
        "WORKER_POLL_SECONDS": "0.02",
    }.items():
        monkeypatch.setenv(name, value)
    provider = recorded_provider(tmp_path / "kayit", [PASSPORT])
    monkeypatch.setitem(PROVIDER_FACTORIES, "kayitli", lambda _settings: provider)
    for cached in _PROCESS_CACHES:
        cached.cache_clear()
    try:
        yield data_dir
    finally:
        if get_engine.cache_info().currsize:
            get_engine().dispose()
        for cached in _PROCESS_CACHES:
            cached.cache_clear()


@pytest.fixture
def engine(database_url: str) -> Iterator[Engine]:
    db_engine = create_db_engine(database_url)
    yield db_engine
    db_engine.dispose()


@pytest.fixture
def session_factory(engine: Engine) -> sessionmaker[Session]:
    return create_session_factory(engine)


def _install(monkeypatch: pytest.MonkeyPatch) -> None:
    """README adımları 1–2: şema göçü (`DATABASE_URL`'den) ve ilk yönetici."""
    config = Config(str(REPO_ROOT / "alembic.ini"))
    config.attributes["configure_logger"] = False
    command.upgrade(config, "head")
    monkeypatch.setattr(sys, "stdin", io.StringIO(f"{PASSWORD}\n"))
    assert web_command(["create-admin", "--username", USERNAME, "--password-stdin"]) == 0


def _catalog_slugs(session_factory: sessionmaker[Session]) -> set[str]:
    with session_factory() as session:
        return set(session.scalars(select(KnownDocumentType.slug)))


def _wait_until_finished(session_factory: sessionmaker[Session], upload_id: str) -> None:
    deadline = time.monotonic() + 60.0
    while True:
        with session_factory() as session:
            job = session.scalars(select(UploadJob).where(UploadJob.upload_id == upload_id)).one()
            if job.status == JobStatus.FINISHED:
                return
        assert time.monotonic() < deadline, f"parti zamanında işlenmedi (iş: {job.status})"
        time.sleep(0.05)


def test_a_fresh_install_places_the_first_upload_under_its_catalog_type(
    fresh_install: Path,
    session_factory: sessionmaker[Session],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _install(monkeypatch)
    assert _catalog_slugs(session_factory) == set()  # göç kataloğu yüklemez
    assert not fresh_install.exists()

    with TestClient(create_app()) as client:
        # Açılışta, hiçbir yükleme gelmeden: tohum katalog hem veri dizininde hem veritabanında.
        assert (fresh_install / "KnownDocuments" / "catalog.yaml").is_file()
        assert set(REQUIRED_TYPES.values()) <= _catalog_slugs(session_factory)

        login = client.post(
            "/login",
            data={"username": USERNAME, "password": PASSWORD},
            follow_redirects=False,
        )
        assert login.status_code == 303
        response = client.post(
            "/api/uploads",
            files=[
                ("files", ("pasaport.pdf", make_document_pdf_bytes([PASSPORT]), "application/pdf"))
            ],
        )
        assert response.status_code == 201, response.text
        upload_id = response.json()["upload_id"]
        _wait_until_finished(session_factory, upload_id)

    with session_factory() as session:
        event_types = set(session.scalars(select(Event.type).where(Event.upload_id == upload_id)))
        documents = session.scalars(select(Document.type_slug)).all()
    assert EventType.DOC_TYPE_DETERMINED in event_types
    assert event_types.isdisjoint(NOT_PLACED)
    assert documents == ["russian_passport"]
