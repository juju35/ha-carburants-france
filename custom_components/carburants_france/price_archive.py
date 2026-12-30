"""Past prices from the official yearly archives, imported as the hourly statistics of the best price sensors.

The archive of a year (https://www.prix-carburants.gouv.fr/rubrique/opendata/) lists every price change of every station
of France: a zip of 15 to 30 MB, parsed one station at a time so the whole file is never in memory.
"""

from __future__ import annotations

import logging
import zipfile
from bisect import bisect_right
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from tempfile import TemporaryFile
from typing import IO, Any
from xml.etree import ElementTree as ET

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util

from .const import ARCHIVE_URL, DOMAIN, FUELS, USER_AGENT
from .coordinator import CarburantsConfigEntry

_LOGGER = logging.getLogger(__name__)

TIMEOUT = aiohttp.ClientTimeout(total=600)
MAX_ARCHIVE_SIZE = 200 * 1024 * 1024
HOUR = timedelta(hours=1)
_FUEL_KEYS = {name.lower(): key for key, name in FUELS.items()}


@dataclass(slots=True)
class FuelHistory:
    """The price changes and shortages of one fuel at one station."""

    prices: list[tuple[datetime, float]] = field(default_factory=list)
    shortages: list[tuple[datetime, datetime | None]] = field(default_factory=list)

    def at(self, when: datetime, max_age: timedelta) -> float | None:
        """The price at `when`; None before the first one, once too old, or during a shortage.

        A shortage without an end lasts until the station gives a new price.
        """
        index = bisect_right(self.prices, when, key=lambda change: change[0])
        if not index:
            return None
        changed, price = self.prices[index - 1]
        if when - changed > max_age:
            return None
        if any(start <= when and (changed <= start if end is None else when < end) for start, end in self.shortages):
            return None
        return price


type Archive = dict[tuple[int, str], FuelHistory]


def _time(value: str | None) -> datetime | None:
    """Times without a zone are read as UTC, like the raw times of the live feed."""
    try:
        when = datetime.fromisoformat(value or "")
    except ValueError:
        return None
    return when if when.tzinfo else when.replace(tzinfo=UTC)


def _read_station(pdv: ET.Element, station_id: int, archive: Archive) -> None:
    for item in pdv:
        key = _FUEL_KEYS.get((item.get("nom") or item.get("fuel") or "").lower())
        if key is None:
            continue
        if item.tag == "prix":
            when = _time(item.get("maj"))
            try:
                price = float(item.get("valeur") or "")
            except ValueError:
                continue
            if when and price > 0:
                # The archives of the first years are in thousandths of a euro.
                price = round(price / 1000 if price > 100 else price, 3)
                archive.setdefault((station_id, key), FuelHistory()).prices.append((when, price))
        elif item.tag == "rupture" and (start := _time(item.get("debut"))):
            archive.setdefault((station_id, key), FuelHistory()).shortages.append((start, _time(item.get("fin"))))


def parse_archive(file: IO[bytes], stations: set[int], archive: Archive) -> None:
    """Add what the zipped XML `file` says of `stations` to `archive`."""
    with zipfile.ZipFile(file) as zipped:
        name = next((n for n in zipped.namelist() if n.lower().endswith(".xml")), None)
        if name is None:
            raise ValueError("no XML file in the archive")
        with zipped.open(name) as xml:
            root: ET.Element | None = None
            for event, element in ET.iterparse(xml, events=("start", "end")):
                if root is None:
                    root = element
                elif event == "end" and element.tag == "pdv":
                    station_id = element.get("id") or ""
                    if station_id.isdigit() and int(station_id) in stations:
                        _read_station(element, int(station_id), archive)
                    root.clear()  # forget the stations read


async def _async_download(hass: HomeAssistant, url: str, stations: set[int], archive: Archive) -> None:
    with TemporaryFile() as file:
        try:
            async with async_get_clientsession(hass).get(
                url, timeout=TIMEOUT, headers={"User-Agent": USER_AGENT}
            ) as resp:
                if resp.status != 200:
                    raise HomeAssistantError(f"Fuel price archive {url}: HTTP {resp.status}")
                size = 0
                async for chunk in resp.content.iter_chunked(1024 * 1024):
                    size += len(chunk)
                    if size > MAX_ARCHIVE_SIZE:
                        raise HomeAssistantError(f"Fuel price archive {url}: too large")
                    await hass.async_add_executor_job(file.write, chunk)
        except (aiohttp.ClientError, TimeoutError) as err:
            raise HomeAssistantError(f"Cannot download the fuel price archive {url}: {err}") from err
        try:
            await hass.async_add_executor_job(parse_archive, file, stations, archive)
        except (zipfile.BadZipFile, ET.ParseError, ValueError) as err:
            raise HomeAssistantError(f"Cannot read the fuel price archive {url}: {err}") from err


async def async_download_archives(
    hass: HomeAssistant, stations: set[int], start: datetime, end: datetime, max_age: timedelta
) -> tuple[Archive, datetime]:
    """The price changes of `stations` over the years of [start, end), and since when they are complete.

    The latest year comes first, and an archive that cannot be read (the one of last year may be late in January) stops
    there: a hole left between two years would never be filled, as only what precedes the first statistic is imported.
    """
    current = dt_util.utcnow().year
    archive: Archive = {}
    for year in range((end - HOUR).year, start.year - 1, -1):
        url = ARCHIVE_URL if year == current else f"{ARCHIVE_URL}/{year}"
        try:
            await _async_download(hass, url, stations, archive)
        except HomeAssistantError as err:
            # Until `max_age` into the next year, a price of the missing one may still be the best.
            start = datetime(year + 1, 1, 1, tzinfo=UTC) + max_age
            if start >= end:
                raise
            _LOGGER.warning("%s. Past prices are imported from %s only: run the action again later", err, start.date())
            break
    for history in archive.values():
        history.prices.sort()
    return archive, start


def best_prices(
    archive: Archive, fuel: str, start: datetime, end: datetime, max_age: timedelta
) -> list[tuple[datetime, float]]:
    """The cheapest price of `fuel` at each hour in [start, end), as the best price sensor chooses it."""
    offers = [history for (_, key), history in archive.items() if key == fuel]
    out = []
    while start < end:
        if prices := [price for offer in offers if (price := offer.at(start, max_age)) is not None]:
            out.append((start, min(prices)))
        start += HOUR
    return out


async def async_import_prices(hass: HomeAssistant, entry: CarburantsConfigEntry, days: int) -> int:
    """Fill the best price sensors' statistics before their first one, over the last `days`. Returns the hours added.

    What Home Assistant recorded itself is never replaced. The stations followed now stand for the past too.
    """
    from homeassistant.components.recorder import get_instance  # noqa: PLC0415 - optional dependency
    from homeassistant.components.recorder.statistics import (  # noqa: PLC0415
        async_import_statistics,
        statistics_during_period,
    )

    coordinator = entry.runtime_data
    now = dt_util.utcnow()
    start = (now - timedelta(days=days)).replace(minute=0, second=0, microsecond=0)
    # The archive of the current year stops the day before.
    last = now.replace(hour=0, minute=0, second=0, microsecond=0)
    registry = er.async_get(hass)
    sensors = {
        fuel: entity_id
        for fuel in coordinator.fuels
        if (entity_id := registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_{fuel}_best"))
    }
    if not sensors:
        return 0
    recorded = await get_instance(hass).async_add_executor_job(
        statistics_during_period, hass, start, None, set(sensors.values()), "hour", None, {"mean"}
    )
    ends = {}
    for fuel, entity_id in sensors.items():
        rows = recorded.get(entity_id)
        end = min(last, dt_util.utc_from_timestamp(rows[0]["start"])) if rows else last
        if start < end:
            ends[fuel] = end
    if not ends:
        return 0
    max_age = timedelta(days=coordinator.max_price_age)
    archive, start = await async_download_archives(hass, set(coordinator.stations), start, max(ends.values()), max_age)
    added = 0
    for fuel, end in ends.items():
        prices = await hass.async_add_executor_job(best_prices, archive, fuel, start, end, max_age)
        if prices:
            rows = [{"start": when, "mean": price, "min": price, "max": price} for when, price in prices]
            async_import_statistics(hass, _metadata(sensors[fuel]), rows)
            added += len(rows)
    # Written before the next import looks for what is missing.
    await get_instance(hass).async_block_till_done()
    _LOGGER.info("%s: %d hours of past prices imported", entry.title, added)
    return added


def _metadata(entity_id: str) -> Any:
    """Statistic metadata of a price sensor, with the fields of the running Home Assistant version."""
    from homeassistant.components.recorder import models  # noqa: PLC0415

    from .sensor import PRICE_UNIT  # noqa: PLC0415

    metadata: dict[str, Any] = {
        "has_mean": True,
        "has_sum": False,
        "name": None,
        "source": "recorder",
        "statistic_id": entity_id,
        "unit_of_measurement": PRICE_UNIT,
    }
    fields = getattr(models.StatisticMetaData, "__annotations__", {})
    if "mean_type" in fields:
        metadata["mean_type"] = models.StatisticMeanType.ARITHMETIC
    if "unit_class" in fields:
        metadata["unit_class"] = None
    return metadata
