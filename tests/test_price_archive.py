"""Past prices: the yearly archives read, and imported before what was recorded."""

from __future__ import annotations

import asyncio
import io
import zipfile
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.recorder.common import async_wait_recording_done

from custom_components.carburants_france.const import ARCHIVE_URL, DOMAIN
from custom_components.carburants_france.price_archive import FuelHistory, _metadata, best_prices, parse_archive

from .test_init import STATION_A, STATION_B

NOW = datetime(2026, 3, 10, 12, tzinfo=UTC)
WEEK = timedelta(days=7)
XML = """<?xml version="1.0" encoding="ISO-8859-1" standalone="yes"?>
<pdv_liste>
  <pdv id="35000013" latitude="4812600" longitude="-168500" cp="35000" pop="R">
    <adresse>238 Rue Saint-Malo</adresse>
    <prix nom="Gazole" id="1" maj="2026-03-05T10:00:00" valeur="1.700"/>
    <prix nom="Gazole" id="1" maj="2026-03-01 10:00:00" valeur="1800"/>
    <prix/>
  </pdv>
  <pdv id="35000025" latitude="4809890" longitude="-165400" cp="35000" pop="R">
    <prix nom="Gazole" id="1" maj="2026-03-01T12:00:00" valeur="1.750"/>
    <rupture id="1" nom="Gazole" debut="2026-03-02T00:00:00" fin="2026-03-03T00:00:00"/>
  </pdv>
  <pdv id="99" latitude="0" longitude="0" cp="35000" pop="R">
    <prix nom="Gazole" id="1" maj="2026-03-01T00:00:00" valeur="0.500"/>
  </pdv>
</pdv_liste>
"""


def _zip(text: str = XML, name: str = "PrixCarburants_annuel_2026.xml") -> bytes:
    file = io.BytesIO()
    with zipfile.ZipFile(file, "w") as zipped:
        zipped.writestr(name, text.encode("latin-1"))
    return file.getvalue()


def _day(day: int, hour: int = 0) -> datetime:
    return datetime(2026, 3, day, hour, tzinfo=UTC)


def test_best_price_of_each_hour() -> None:
    archive: dict = {}
    parse_archive(io.BytesIO(_zip()), {35000013, 35000025}, archive)
    for history in archive.values():
        history.prices.sort()
    prices = dict(best_prices(archive, "gazole", _day(1), _day(20), WEEK))
    assert min(prices) == _day(1, 10)  # nothing before the first change
    assert prices[_day(1, 10)] == 1.8  # thousandths of a euro
    assert prices[_day(1, 12)] == 1.75  # cheaper elsewhere
    assert prices[_day(2)] == 1.8  # out of stock there
    assert prices[_day(3)] == 1.75
    assert prices[_day(5, 10)] == 1.7
    assert max(prices) == _day(12, 10)  # then older than the maximum age
    assert best_prices(archive, "e10", _day(1), _day(20), WEEK) == []


@pytest.fixture
async def entry(recorder_mock, hass, aioclient_mock, freezer):
    freezer.move_to(NOW)
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Carburants",
        minor_version=2,
        options={
            "fuels": ["gazole"],
            "stations": [{"id": i, "brand_checked": True, "logo_version": 4} for i in (35000013, 35000025)],
        },
    )
    entry.add_to_hass(hass)
    with patch("custom_components.carburants_france.api.CarburantsApi._records", return_value=[STATION_A, STATION_B]):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def _hours(hass, entity_id: str, since: datetime | None = None) -> dict[datetime, float]:
    from homeassistant.components.recorder import get_instance
    from homeassistant.components.recorder.statistics import statistics_during_period

    await async_wait_recording_done(hass)
    rows = await get_instance(hass).async_add_executor_job(
        statistics_during_period, hass, since or _day(1) - timedelta(days=60), None, {entity_id}, "hour", None, {"mean"}
    )
    return {dt_util.utc_from_timestamp(r["start"]): r["mean"] for r in rows.get(entity_id, [])}


def _best(hass, entry) -> str:
    return er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_gazole_best")


async def test_import_before_the_recorded_prices(entry, hass, aioclient_mock) -> None:
    from homeassistant.components.recorder.statistics import async_import_statistics

    best = _best(hass, entry)
    recorded = [_day(6) + timedelta(hours=h) for h in range(4 * 24 + 12)]
    rows = [{"start": when, "mean": 9.0, "min": 9.0, "max": 9.0} for when in recorded]
    async_import_statistics(hass, _metadata(best), rows)
    await async_wait_recording_done(hass)
    aioclient_mock.get(ARCHIVE_URL, content=_zip())
    await hass.services.async_call(DOMAIN, "import_prices", {"days": 30}, blocking=True)
    hours = await _hours(hass, best)
    assert min(hours) == _day(1, 10) and max(hours) == recorded[-1]
    assert hours[_day(6)] == 9.0 and hours[_day(5, 23)] == 1.7

    # All recorded from there on: nothing to download.
    calls = aioclient_mock.call_count
    await hass.services.async_call(DOMAIN, "import_prices", {"days": 1}, blocking=True)
    assert aioclient_mock.call_count == calls


async def test_one_archive_a_year(entry, hass, aioclient_mock) -> None:
    aioclient_mock.get(ARCHIVE_URL, content=_zip())
    aioclient_mock.get(f"{ARCHIVE_URL}/2025", content=_zip("<pdv_liste/>"))
    await hass.services.async_call(DOMAIN, "import_prices", {}, blocking=True)
    assert [str(call[1]) for call in aioclient_mock.mock_calls] == [ARCHIVE_URL, f"{ARCHIVE_URL}/2025"]
    # Up to the day before.
    assert max(await _hours(hass, _best(hass, entry))) == _day(9, 23)


@pytest.mark.parametrize("answer", [{"status": 503}, {"content": b"not a zip"}, {"content": _zip("<pdv_liste>")}])
async def test_unusable_archive(entry, hass, aioclient_mock, answer) -> None:
    aioclient_mock.get(ARCHIVE_URL, **answer)
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "import_prices", {"days": 30}, blocking=True)


def test_open_shortage_lasts_until_a_new_price() -> None:
    history = FuelHistory([(_day(1), 1.8), (_day(4), 1.7)], [(_day(2), None)])
    assert [history.at(_day(d), WEEK) for d in (1, 2, 3, 4)] == [1.8, None, None, 1.7]


async def test_no_archive_for_the_years_recorded(entry, hass, aioclient_mock, freezer) -> None:
    """Prices recorded since 2025: the archive of the current year is not downloaded."""
    from homeassistant.components.recorder.statistics import async_import_statistics

    first = datetime(2025, 12, 1, tzinfo=UTC)
    rows = [{"start": first, "mean": 1.5, "min": 1.5, "max": 1.5}]
    async_import_statistics(hass, _metadata(_best(hass, entry)), rows)
    await async_wait_recording_done(hass)
    aioclient_mock.get(f"{ARCHIVE_URL}/2025", content=_zip("<pdv_liste/>"))
    await hass.services.async_call(DOMAIN, "import_prices", {}, blocking=True)
    assert [str(call[1]) for call in aioclient_mock.mock_calls] == [f"{ARCHIVE_URL}/2025"]


async def test_missing_year_keeps_the_years_after_it(entry, hass, aioclient_mock, freezer, caplog) -> None:
    """2024 is missing: 2025 is imported, except its first days that 2024 may change, and 2024 can follow later."""
    prices = "".join(f'<prix nom="Gazole" maj="2025-01-{d:02} 00:00:00" valeur="1.{d:02}"/>' for d in range(2, 21))
    aioclient_mock.get(ARCHIVE_URL, content=_zip())
    aioclient_mock.get(f"{ARCHIVE_URL}/2025", content=_zip(f'<pdv_liste><pdv id="35000013">{prices}</pdv></pdv_liste>'))
    aioclient_mock.get(f"{ARCHIVE_URL}/2024", status=404)
    await hass.services.async_call(DOMAIN, "import_prices", {"days": 700}, blocking=True)
    hours = await _hours(hass, _best(hass, entry), datetime(2024, 1, 1, tzinfo=UTC))
    assert min(hours) == datetime(2025, 1, 8, tzinfo=UTC)
    assert max(hours) == _day(9, 23)
    assert "2024: HTTP 404. Past prices are imported from 2025-01-08 only" in caplog.text

    aioclient_mock.clear_requests()
    old = '<pdv_liste><pdv id="35000013"><prix nom="Gazole" maj="2024-12-31 00:00:00" valeur="1.5"/></pdv></pdv_liste>'
    aioclient_mock.get(f"{ARCHIVE_URL}/2024", content=_zip(old))
    aioclient_mock.get(f"{ARCHIVE_URL}/2025", content=_zip(f'<pdv_liste><pdv id="35000013">{prices}</pdv></pdv_liste>'))
    await hass.services.async_call(DOMAIN, "import_prices", {"days": 700}, blocking=True)
    hours = await _hours(hass, _best(hass, entry), datetime(2024, 1, 1, tzinfo=UTC))
    assert min(hours) == datetime(2024, 12, 31, tzinfo=UTC)
    assert hours[datetime(2025, 1, 1, tzinfo=UTC)] == 1.5


async def test_missing_year_in_early_january(entry, hass, aioclient_mock, freezer) -> None:
    """Nothing sure to import yet: the action says so, and leaves no wrong price behind."""
    freezer.move_to(datetime(2027, 1, 3, 12, tzinfo=UTC))
    aioclient_mock.get(ARCHIVE_URL, content=_zip("<pdv_liste/>"))
    aioclient_mock.get(f"{ARCHIVE_URL}/2026", status=404)
    with pytest.raises(HomeAssistantError, match="2026: HTTP 404"):
        await hass.services.async_call(DOMAIN, "import_prices", {}, blocking=True)
    assert not await _hours(hass, _best(hass, entry))


async def test_two_imports_at_once_download_once(entry, hass, aioclient_mock) -> None:
    aioclient_mock.get(ARCHIVE_URL, content=_zip())
    action = (DOMAIN, "import_prices", {"days": 5})
    await asyncio.gather(*(hass.services.async_call(*action, blocking=True) for _ in range(2)))
    assert aioclient_mock.call_count == 1
    assert max(await _hours(hass, _best(hass, entry))) == _day(9, 23)
