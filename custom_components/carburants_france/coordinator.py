"""Data update coordinator for Carburants France."""

from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import CarburantsApi, CarburantsError, distance_km, empty_fuel, sold_fuels
from .const import (
    CONF_FUELS,
    CONF_MAX_PRICE_AGE,
    CONF_SCAN_INTERVAL,
    CONF_STATIONS,
    DEFAULT_FUELS,
    DEFAULT_MAX_PRICE_AGE,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    EVENT_PRICE_DROP,
    FUELS,
    MIN_SCAN_INTERVAL,
    PRICE_DROP_MIN,
    RUPTURE_DEFINITIVE,
    ST_BRAND,
    ST_ID,
    ST_LOGO,
    ST_NAME,
    ST_OSM_NAME,
)
from .names import async_get_names
from .registry_compat import get_device

_LOGGER = logging.getLogger(__name__)

type CarburantsConfigEntry = ConfigEntry[CarburantsCoordinator]


def station_device_id(entry_id: str, station_id: int | str) -> str:
    """Device identifier, and unique_id prefix, of a station in one entry."""
    return f"{entry_id}_{station_id}"


def parse_station_unique_id(entry_id: str, unique_id: str | None) -> tuple[int, str, str] | None:
    """(station id, fuel, kind) from a station entity's unique_id, or None for the entry's own sensors."""
    prefix = f"{entry_id}_"
    if not unique_id or not unique_id.startswith(prefix):
        return None
    parts = unique_id[len(prefix) :].split("_", 2)
    if len(parts) == 3 and parts[0].isdigit() and parts[1] in FUELS:
        return int(parts[0]), parts[1], parts[2]
    return None


def price_age_days(fuel: dict[str, Any], now: datetime | None = None) -> float | None:
    """Days since the price was last updated by the station, or None when the feed gives no date."""
    updated = dt_util.parse_datetime(fuel.get("updated") or "")
    if updated is None:
        return None
    if updated.tzinfo is None:
        updated = updated.replace(tzinfo=UTC)
    return max(0.0, ((now or dt_util.utcnow()) - updated).total_seconds() / 86400)


def is_stale(fuel: dict[str, Any], max_days: float, now: datetime | None = None) -> bool:
    """The price was last updated more than max_days ago (a price without a date is not stale)."""
    age = price_age_days(fuel, now)
    return age is not None and age > max_days


def pretty_city(city: str) -> str:
    """The feed mixes "Rennes" and "RENNES"."""
    return city.title() if city.isupper() else city


GENERIC_NAMES = {"station", "station service", "stationservice", "carburant", "carburants", "essence", "fuel"}


def _key(text: str) -> str:
    return "".join(ch for ch in text.lower() if ch.isalnum() or ch == " ").replace("  ", " ").strip()


def useful_osm_name(name: str | None, brand: str | None) -> str | None:
    """The OpenStreetMap name, unless it says "Station-service" or is just the brand.

    "Just the brand" includes a short or long form of it: "Total" for TotalEnergies,
    "TotalEnergies" for Total, "E. Leclerc" for Leclerc.
    """
    if not name:
        return None
    key = _key(name.replace("-", " "))
    if key in GENERIC_NAMES:
        return None
    if brand:
        compact = key.replace(" ", "")
        brand_compact = _key(brand.replace("-", " ")).replace(" ", "")
        # Shorter than the brand, or the brand plus a few letters ("Energies", an initial).
        if (
            compact
            and brand_compact
            and (compact in brand_compact or (brand_compact in compact and len(compact) - len(brand_compact) <= 8))
        ):
            return None
    return name.strip()


def community_entry(station: dict[str, Any], names: dict[str, dict[str, str]] | None) -> dict[str, str]:
    """The station's line in the community names file (see names.py), or {}."""
    return (names or {}).get(str(station.get(ST_ID, station.get("station_id", ""))), {})


def station_brand(stored: dict[str, Any], names: dict[str, dict[str, str]] | None = None) -> str | None:
    """Brand from the community file, the main source, else from OpenStreetMap."""
    return community_entry(stored, names).get("brand") or stored.get(ST_BRAND) or None


def station_title(stored: dict[str, Any], names: dict[str, dict[str, str]] | None = None) -> str:
    """Name shown: custom, community file, OpenStreetMap, then brand + town, then address."""
    if stored.get(ST_NAME):
        return stored[ST_NAME]
    if community_name := community_entry(stored, names).get("name"):
        return community_name
    if osm_name := useful_osm_name(stored.get(ST_OSM_NAME), stored.get(ST_BRAND)):
        return osm_name
    city = pretty_city(stored.get("city") or "")
    if brand := station_brand(stored, names):
        return f"{brand} {city}".strip()
    return f"{stored.get('address') or 'Station'} {city}".strip()


class CarburantsCoordinator(DataUpdateCoordinator[dict[int, dict[str, Any]]]):
    """Fetch every followed station in one request."""

    config_entry: CarburantsConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: CarburantsConfigEntry,
        api: CarburantsApi,
        names: dict[str, dict[str, str]] | None = None,
    ) -> None:
        minutes = max(MIN_SCAN_INTERVAL, int(entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)))
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(minutes=minutes),
        )
        self.api = api
        # Community station names, {id: {name, brand}} (names.py).
        self.names = names or {}
        self.fuels: list[str] = list(entry.options.get(CONF_FUELS, DEFAULT_FUELS))
        # Target price per fuel (the Target price number entities): the Low price binary sensors compare to it.
        self.targets: dict[str, float | None] = {}
        # Tank capacity in litres (the Tank capacity number entity), for the Full tank sensors; None until set.
        self.tank_capacity: float | None = None
        # Per fuel, the best price the next drop is measured from: the highest since the last drop event.
        # Not kept across restarts: the first update after a start only sets it.
        self._drop_reference: dict[str, float] = {}
        self.stations: dict[int, dict[str, Any]] = {int(s[ST_ID]): s for s in entry.options.get(CONF_STATIONS, [])}
        # (station id, fuel) pairs sold at some point: those with an entity, plus those seen since.
        # A fuel can briefly have neither price nor shortage in the feed (shortage just lifted,
        # no new price yet); it must not vanish from the card nor lose its entities.
        # Fuels, station ids and interval the entry was set up with (see _async_reload).
        self.options_key: tuple = ()
        # From the price entities: a fuel withdrawn for a definitive shortage keeps only its in stock entity.
        self.registered_fuels: set[tuple[int, str]] = self._registered_fuels("price")
        self.known_fuels: set[tuple[int, str]] = set(self.registered_fuels)
        # (station id, fuel) pairs with an in stock entity: kept through a definitive shortage (off).
        self.registered_in_stock: set[tuple[int, str]] = self._registered_fuels("in_stock")

    @property
    def max_price_age(self) -> int:
        """Read from the options each time: changing it applies without reloading the entry."""
        return int(self.config_entry.options.get(CONF_MAX_PRICE_AGE, DEFAULT_MAX_PRICE_AGE))

    def _registered_fuels(self, kind: str | None = None) -> set[tuple[int, str]]:
        """(station id, fuel) pairs with a registered entity, of one kind if given."""
        known = set()
        entry_id = self.config_entry.entry_id
        for reg_entry in er.async_entries_for_config_entry(er.async_get(self.hass), entry_id):
            if (parsed := parse_station_unique_id(entry_id, reg_entry.unique_id)) and kind in (None, parsed[2]):
                known.add(parsed[:2])
        return known

    def entity_pairs(self) -> list[tuple[int, str]]:
        """(station id, fuel) pairs that get entities: followed fuels the station sells.

        A followed station missing from the last answer keeps the pairs it had entities for.
        """
        pairs = []
        data = self.data or {}
        for station_id in self.stations:
            station = data.get(station_id)
            if station is not None:
                pairs += [(station_id, fuel) for fuel in sold_fuels(station) if fuel in self.fuels]
            else:
                pairs += [(station_id, fuel) for fuel in self.fuels if (station_id, fuel) in self.registered_fuels]
        return pairs

    def in_stock_pairs(self) -> list[tuple[int, str]]:
        """Pairs with an in stock entity: every followed fuel the station lists, sold or in definitive shortage.

        A fuel the station no longer sells loses its price entity but keeps an in stock one, off; it stays
        if the feed later drops the fuel. A followed station missing from the answer keeps its entities.
        """
        pairs = []
        data = self.data or {}
        for station_id in self.stations:
            station = data.get(station_id)
            for fuel in self.fuels:
                pair = (station_id, fuel)
                if station is not None:
                    keep = fuel in station["fuels"] or pair in self.registered_in_stock
                else:
                    keep = pair in self.registered_fuels or pair in self.registered_in_stock
                if keep:
                    pairs.append(pair)
        return pairs

    @callback
    def async_set_stations(self, stations: list[dict[str, Any]]) -> None:
        """New brands, names or logos for the followed stations: applied without reloading the entry."""
        self.stations = {int(s[ST_ID]): s for s in stations}
        for station_id, station in (self.data or {}).items():
            self._apply_stored(station_id, station)
        self._async_update_devices()
        self.async_update_listeners()

    @callback
    def _async_update_devices(self, data: dict[int, dict[str, Any]] | None = None) -> None:
        """Device names and manufacturers from the stored stations and the community names."""
        data = self.data if data is None else data
        device_registry = dr.async_get(self.hass)
        for station_id, stored in self.stations.items():
            entry_id = self.config_entry.entry_id
            device = get_device(device_registry, (DOMAIN, station_device_id(entry_id, station_id)), entry_id)
            if device:
                live = (data or {}).get(station_id, {})
                device_registry.async_update_device(
                    device.id,
                    name=station_title(stored or live, self.names),
                    manufacturer=station_brand(stored or live, self.names) or "Station-service",
                )

    def _apply_stored(self, station_id: int, station: dict[str, Any]) -> None:
        stored = self.stations.get(station_id, {})
        station["name"] = station_title(stored or station, self.names)
        station["brand"] = station_brand(stored or station, self.names)
        station["logo"] = stored.get(ST_LOGO)

    async def _async_update_data(self) -> dict[int, dict[str, Any]]:
        if not self.stations:
            return {}
        try:
            data = await self.api.get_stations(list(self.stations))
        except CarburantsError as err:
            raise UpdateFailed(str(err)) from err
        # Community names: cached by names.py (a week, an hour after a failed download), so cheap
        # here; picks up names that were missing at setup without reloading the entry.
        names = await async_get_names(self.hass)
        names_changed = names != self.names
        self.names = names
        home = (self.hass.config.latitude, self.hass.config.longitude)
        for station_id, station in data.items():
            for fuel in self.fuels:
                pair = (station_id, fuel)
                if fuel in station["fuels"]:
                    if station["fuels"][fuel]["rupture"] == RUPTURE_DEFINITIVE:
                        # No longer sold: forgotten, so it neither comes back empty once the feed drops it
                        # nor gets its entities again while the station is missing from an answer.
                        self.known_fuels.discard(pair)
                        self.registered_fuels.discard(pair)
                    else:
                        self.known_fuels.add(pair)
                elif pair in self.known_fuels:
                    station["fuels"][fuel] = empty_fuel()
            station["distance"] = distance_km(home[0], home[1], station["latitude"], station["longitude"])
            self._apply_stored(station_id, station)
        if names_changed:
            self._async_update_devices(data)
        self._check_drops(data)
        return data

    @callback
    def _check_drops(self, data: dict[int, dict[str, Any]]) -> None:
        """Fire carburants_france_price_drop for each fuel whose best price went down by PRICE_DROP_MIN or more.

        Measured from the highest best price since the last event, so a slow fall of a few tenths of a cent at a
        time fires once it adds up to a cent, and a price going back up then down again fires again.
        """
        for fuel in self.fuels:
            best = self.best(fuel, data)
            if best is None:
                continue
            price = best["fuels"][fuel]["price"]
            reference = self._drop_reference.get(fuel)
            if reference is None or price > reference:
                self._drop_reference[fuel] = price
                continue
            if round(reference - price, 3) >= PRICE_DROP_MIN:
                self._drop_reference[fuel] = price
                self.hass.bus.async_fire(
                    EVENT_PRICE_DROP,
                    {
                        "entry_id": self.config_entry.entry_id,
                        "fuel": fuel,
                        "fuel_name": FUELS[fuel],
                        "price": price,
                        "previous_price": reference,
                        "drop": round(reference - price, 3),
                        "station_id": best["id"],
                        "station_name": best.get("name"),
                    },
                )

    def best(self, fuel: str, data: dict[int, dict[str, Any]] | None = None) -> dict[str, Any] | None:
        """The followed station selling this fuel cheapest right now, among prices updated recently.

        data: the stations to choose from, the last update's by default.
        """
        now = dt_util.utcnow()
        offers = [
            (s["fuels"][fuel]["price"], s)
            for s in ((self.data if data is None else data) or {}).values()
            if fuel in s["fuels"]
            and s["fuels"][fuel]["available"]
            and not is_stale(s["fuels"][fuel], self.max_price_age, now)
        ]
        if not offers:
            return None

        def by_price_then_distance(offer: tuple[float, dict[str, Any]]) -> tuple[float, float]:
            # On a price tie, a station at an unknown distance goes last, not first.
            distance = offer[1].get("distance")
            return offer[0], float("inf") if distance is None else distance

        return min(offers, key=by_price_then_distance)[1]
