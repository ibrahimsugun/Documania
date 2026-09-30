"""PRD §9 kabul senaryoları S19–S21 uçtan uca — kartın iki yüzü tek sayfada (03.1.5, 04.1.3,
04.1.4, 04.5.2).

İK'ya gelen kimlik, ehliyet ve oturum kartı taramalarında ön ve arka yüz çoğu zaman aynı kâğıda
fotokopi edilir. S1–S5 (`tests/test_scenarios_s01_s05.py`) gibi her senaryo gerçek yoldan geçer:
parti yükleme uç noktasıyla açılır, `process_upload` ile render → analiz → plan → uygulama
adımlarından geçer. Dosyalar ve kayıtlı yanıtlar `tests/fixtures/gen.py`'den üretilir; yapay zekâ
canlı çağrılmaz, gerçek kimlik belgesi yoktur (CONVENTIONS §6). Ortam ve yardımcılar S1–S5'inkidir.

Sayfa kırpılmaz, döndürülmez, bölünmez (K11, K17): iki yüzü taşıyan sayfa çıktıda da tek sayfadır.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Employee
from app.pipeline.plan import Operation, PlanItem, Route, ValidationName
from app.storage import DataLayout
from tests import test_scenarios_s01_s05 as s01_s05
from tests.fixtures.gen import (
    PERSON_SIDOROV,
    SyntheticPage,
    driving_license_both_sides_page,
    make_document_pdf_bytes,
    make_page_image_bytes,
    multiple_documents_page,
    recorded_provider,
)
from tests.test_scenarios_s01_s05 import (
    LICENSE_NUMBER,
    LICENSE_OUTPUT,
    SIDOROV_FOLDER,
    SIDOROV_PERSONAL,
    _assert_no_personal_values,
    _embedded_images,
    _events,
    _items,
    _names,
    _outputs,
    _process,
    _queued,
    _upload,
)

# Ortam fikstürleri (geçici veritabanı, veri dizini, yükleme uç noktası) S1–S5'inkilerdir; pytest
# onları bu modüldeki adlarından bulur.
engine = s01_s05.engine
session = s01_s05.session
layout = s01_s05.layout
client = s01_s05.client

S21_REASON = (
    "Bir sayfada birden fazla belge (04.1.4): bu adayın (dosya 1, sayfa 1) sayfasında birbirinden "
    "farklı belgeler birlikte duruyor. Sayfa bölünmez ve kırpılmaz; belgeler ayrı ayrı taranıp "
    "yeniden yüklenmelidir."
)


def _license_on_one_page() -> SyntheticPage:
    return driving_license_both_sides_page(
        PERSON_SIDOROV, document_number=LICENSE_NUMBER, expiry_date=date(2031, 6, 30)
    )


def _passed(item: PlanItem) -> dict[ValidationName, bool]:
    return {validation.name: validation.ok for validation in item.validations}


# --- S19: ehliyetin iki yüzü tek sayfalık PDF'te -------------------------------------------------


def test_s19_license_with_both_faces_on_one_pdf_page_is_a_complete_document(
    session: Session, layout: DataLayout, client: TestClient, tmp_path: Path
) -> None:
    page = _license_on_one_page()
    pdf = make_document_pdf_bytes([page])
    upload = _upload(client, session, ("ehliyet-on-arka.pdf", pdf))
    provider = recorded_provider(tmp_path / "kayit", [page])

    _process(session, layout, upload, provider)

    # Eskiden: tek ön yüz sayılır, tür 2 sayfa beklediği için `page_count` ile Unresolved'a giderdi.
    (item,) = _items(session, upload)
    assert (item.route, item.operation, item.target_name) == (
        Route.READY,
        Operation.PASSTHROUGH,
        LICENSE_OUTPUT,
    )
    assert [(source.file_id, source.pages) for source in item.sources] == [(1, (0,))]
    passed = _passed(item)
    assert passed[ValidationName.PAGE_COUNT] is True
    assert passed[ValidationName.SIDES] is True
    assert passed[ValidationName.REQUIRED_FIELDS] is True
    assert _queued(session, upload) == {}

    # Çıktı yüklenen PDF'in kendisidir: tek sayfa, kırpma/döndürme/bölme yok (K11).
    hazir = layout.ready_dir(SIDOROV_FOLDER)
    assert _names(hazir) == [LICENSE_OUTPUT]
    assert (hazir / LICENSE_OUTPUT).read_bytes() == pdf
    (output,) = _outputs(session)
    assert output.source_refs_json == [{"file_id": 1, "pages": [0]}]
    _assert_no_personal_values(_events(session, upload), SIDOROV_PERSONAL)


# --- S20: aynı sayfa telefonla çekilmiş JPEG olarak ----------------------------------------------


def test_s20_license_with_both_faces_in_one_jpeg_is_wrapped_losslessly(
    session: Session, layout: DataLayout, client: TestClient, tmp_path: Path
) -> None:
    page = _license_on_one_page()
    jpeg = make_page_image_bytes(page)
    upload = _upload(client, session, ("ehliyet.jpg", jpeg))
    provider = recorded_provider(tmp_path / "kayit", [page])

    _process(session, layout, upload, provider)

    (item,) = _items(session, upload)
    assert (item.route, item.operation, item.target_name) == (
        Route.READY,
        Operation.WRAP_IMAGE,
        LICENSE_OUTPUT,
    )
    assert _queued(session, upload) == {}
    hazir = layout.ready_dir(SIDOROV_FOLDER)
    assert _names(hazir) == [LICENSE_OUTPUT]
    # Tek sayfalık PDF; sayfada yüklenen JPEG'in kendisi (kayıpsız sarma), yeniden kodlama yok.
    assert _embedded_images(hazir / LICENSE_OUTPUT) == [[jpeg]]


# --- S21: bir sayfada iki farklı belge -----------------------------------------------------------


def test_s21_page_with_two_different_documents_goes_to_unknown_and_is_not_split(
    session: Session, layout: DataLayout, client: TestClient, tmp_path: Path
) -> None:
    page = multiple_documents_page()
    pdf = make_document_pdf_bytes([page])
    upload = _upload(client, session, ("kimlik-ve-ehliyet.pdf", pdf))
    provider = recorded_provider(tmp_path / "kayit", [page])

    _process(session, layout, upload, provider)

    (item,) = _items(session, upload)
    assert item.route is Route.UNKNOWN
    assert item.route_reason == S21_REASON
    assert {key: row.kind for key, row in _queued(session, upload).items()} == {"i1": "unknown"}
    # Sayfa olduğu gibi kuyruktadır; çıktı, çalışan ve aday tür üretilmez.
    directory = layout.queue_dir("unknown", upload.id)
    assert (directory / "kimlik-ve-ehliyet.pdf").read_bytes() == pdf
    assert _outputs(session) == []
    assert session.scalars(select(Employee)).all() == []
