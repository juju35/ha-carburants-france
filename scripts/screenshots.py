"""Render the list and map cards with mock stations and save the README screenshots.

Usage: python scripts/screenshots.py  (needs `pip install playwright==1.64.1 pillow` and `playwright install chromium`;
CHROMIUM=/path/to/chrome to use another browser)
Every shot is in English, with 16 px of theme background around the card (list card 460 px wide, map card 520 px).
The clock is frozen on a Tuesday at 08:30 in Paris, so opening hours and price ages stay the same.
The map uses the OpenStreetMap tiles kept in scripts/tiles (committed, no network needed); a tile
missing there, after a change of stations or zoom, is downloaded once and should be committed too.
"""

import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
# The frontend files are assembled from their ES modules in src/ (build output, not committed).
subprocess.run(["node", "scripts/build-frontend.mjs"], cwd=ROOT, check=True)
FRONTEND = ROOT / "custom_components/carburants_france/frontend"
CARD_JS = (FRONTEND / "carburants-france-card.js").read_text()
TILES_DIR = Path(__file__).resolve().parent / "tiles"
# Pages are served from this made-up origin, so the card finds Leaflet at /carburants_france_static.
ORIGIN = "https://card.test"  # HTTPS: the browser only gives the position to secure pages
MAP_WIDTH = 520
USER_AGENT = "ha-carburants-france screenshots (+https://github.com/juju35/ha-carburants-france)"
VERSION = json.loads((ROOT / "custom_components/carburants_france/manifest.json").read_text())["version"]
NOW = "2026-10-20T08:30:00+02:00"
WIDTH = 460

THEMES = {
    "light": {
        "--primary-background-color": "#e8eaed",
        "--secondary-background-color": "#ececec",
        "--card-background-color": "#ffffff",
        "--primary-text-color": "#212121",
        "--secondary-text-color": "#727272",
        "--divider-color": "rgba(0,0,0,.12)",
    },
    "dark": {
        "--primary-background-color": "#111111",
        "--secondary-background-color": "#282828",
        "--card-background-color": "#1c1c1c",
        "--primary-text-color": "#e1e1e1",
        "--secondary-text-color": "#9b9b9b",
        "--divider-color": "rgba(225,225,225,.12)",
    },
}
COMMON = {
    "--primary-color": "#03a9f4",
    "--info-color": "#039be5",
    "--success-color": "#43a047",
    "--warning-color": "#ffa600",
    "--error-color": "#db4437",
    "--text-primary-color": "#ffffff",
}

# Material Design Icons used by the card (@mdi/js).
ICONS = {
    "arrow-collapse": "M19.5,3.09L15,7.59V4H13V11H20V9H16.41L20.91,4.5L19.5,3.09M4,13V15H7.59L3.09,19.5L4.5,20.91L9,16.41V20H11V13H4Z",
    "arrow-expand": "M10,21V19H6.41L10.91,14.5L9.5,13.09L5,17.59V14H3V21H10M14.5,10.91L19,6.41V10H21V3H14V5H17.59L13.09,9.5L14.5,10.91Z",
    "clock-outline": "M12,20A8,8 0 0,0 20,12A8,8 0 0,0 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20M12,2A10,10 0 0,1 22,12A10,10 0 0,1 12,22C6.47,22 2,17.5 2,12A10,10 0 0,1 12,2M12.5,7V12.25L17,14.92L16.25,16.15L11,13V7H12.5Z",
    "chevron-down": "M7.41,8.58L12,13.17L16.59,8.58L18,10L12,16L6,10L7.41,8.58Z",
    "chevron-up": "M7.41,15.41L12,10.83L16.59,15.41L18,14L12,8L6,14L7.41,15.41Z",
    "directions": "M14,14.5V12H10V15H8V11A1,1 0 0,1 9,10H14V7.5L17.5,11M21.71,11.29L12.71,2.29H12.7C12.31,1.9 11.68,1.9 11.29,2.29L2.29,11.29C1.9,11.68 1.9,12.32 2.29,12.71L11.29,21.71C11.68,22.09 12.31,22.1 12.71,21.71L21.71,12.71C22.1,12.32 22.1,11.68 21.71,11.29Z",
    "eye-off-outline": "M2,5.27L3.28,4L20,20.72L18.73,22L15.65,18.92C14.5,19.3 13.28,19.5 12,19.5C7,19.5 2.73,16.39 1,12C1.69,10.24 2.79,8.69 4.19,7.46L2,5.27M12,9A3,3 0 0,1 15,12C15,12.35 14.94,12.69 14.83,13L11,9.17C11.31,9.06 11.65,9 12,9M12,4.5C17,4.5 21.27,7.61 23,12C22.18,14.08 20.79,15.88 19,17.19L17.58,15.76C18.94,14.82 20.06,13.54 20.82,12C19.17,8.64 15.76,6.5 12,6.5C10.91,6.5 9.84,6.68 8.84,7L7.3,5.47C8.74,4.85 10.33,4.5 12,4.5M3.18,12C4.83,15.36 8.24,17.5 12,17.5C12.69,17.5 13.37,17.43 14,17.29L11.72,15C10.29,14.85 9.15,13.71 9,12.28L5.6,8.87C4.61,9.72 3.78,10.78 3.18,12Z",
    "eye-outline": "M12,9A3,3 0 0,1 15,12A3,3 0 0,1 12,15A3,3 0 0,1 9,12A3,3 0 0,1 12,9M12,4.5C17,4.5 21.27,7.61 23,12C21.27,16.39 17,19.5 12,19.5C7,19.5 2.73,16.39 1,12C2.73,7.61 7,4.5 12,4.5M3.18,12C4.83,15.36 8.24,17.5 12,17.5C15.76,17.5 19.17,15.36 20.82,12C19.17,8.64 15.76,6.5 12,6.5C8.24,6.5 4.83,8.64 3.18,12Z",
    "gas-station": "M18,10A1,1 0 0,1 17,9A1,1 0 0,1 18,8A1,1 0 0,1 19,9A1,1 0 0,1 18,10M12,10H6V5H12M19.77,7.23L19.78,7.22L16.06,3.5L15,4.56L17.11,6.67C16.17,7 15.5,7.93 15.5,9A2.5,2.5 0 0,0 18,11.5C18.36,11.5 18.69,11.42 19,11.29V18.5A1,1 0 0,1 18,19.5A1,1 0 0,1 17,18.5V14C17,12.89 16.1,12 15,12H14V5C14,3.89 13.1,3 12,3H6C4.89,3 4,3.89 4,5V21H14V13.5H15.5V18.5A2.5,2.5 0 0,0 18,21A2.5,2.5 0 0,0 20.5,18.5V9C20.5,8.31 20.22,7.68 19.77,7.23Z",
    "crosshairs-gps": "M12,8A4,4 0 0,1 16,12A4,4 0 0,1 12,16A4,4 0 0,1 8,12A4,4 0 0,1 12,8M3.05,13H1V11H3.05C3.5,6.83 6.83,3.5 11,3.05V1H13V3.05C17.17,3.5 20.5,6.83 20.95,11H23V13H20.95C20.5,17.17 17.17,20.5 13,20.95V23H11V20.95C6.83,20.5 3.5,17.17 3.05,13M12,5A7,7 0 0,0 5,12A7,7 0 0,0 12,19A7,7 0 0,0 19,12A7,7 0 0,0 12,5Z",
    "crosshairs-off": "M1,4.27L2.28,3L21,21.72L19.73,23L16.95,20.22C15.79,20.61 14.43,20.89 13,20.95V23H11V20.95C6.83,20.5 3.5,17.17 3.05,13H1V11H3.05C3.13,10.18 3.33,9.39 3.63,8.65L1,4.27M5.15,9.92C5.05,10.27 5,10.63 5,11V12A7,7 0 0,0 12,19C12.58,19 13.15,18.93 13.69,18.8L5.15,9.92M20.95,13C20.89,13.62 20.74,14.22 20.5,14.79L19,13.28V12A7,7 0 0,0 12,5H10.72L9.21,3.5C9.78,3.26 10.38,3.11 11,3.05V1H13V3.05C17.17,3.5 20.5,6.83 20.95,11H23V13H20.95Z",
    "home": "M10,20V14H14V20H19V12H22L12,3L2,12H5V20H10Z",
    "refresh": "M17.65,6.35C16.2,4.9 14.21,4 12,4A8,8 0 0,0 4,12A8,8 0 0,0 12,20C15.73,20 18.84,17.45 19.73,14H17.65C16.83,16.33 14.61,18 12,18A6,6 0 0,1 6,12A6,6 0 0,1 12,6C13.66,6 15.14,6.69 16.22,7.78L13,11H20V4L17.65,6.35Z",
    "storefront-outline": "M5.06 3C4.63 3 4.22 3.14 3.84 3.42S3.24 4.06 3.14 4.5L2.11 8.91C1.86 10 2.06 10.95 2.72 11.77L3 12.05V19C3 19.5 3.2 20 3.61 20.39S4.5 21 5 21H19C19.5 21 20 20.8 20.39 20.39S21 19.5 21 19V12.05L21.28 11.77C21.94 10.95 22.14 10 21.89 8.91L20.86 4.5C20.73 4.06 20.5 3.7 20.13 3.42C19.77 3.14 19.38 3 18.94 3H5.06M18.89 4.97L19.97 9.38C20.06 9.81 19.97 10.2 19.69 10.55C19.44 10.86 19.13 11 18.75 11C18.44 11 18.17 10.9 17.95 10.66C17.73 10.43 17.61 10.16 17.58 9.84L16.97 5L18.89 4.97M5.06 5H7.03L6.42 9.84C6.3 10.63 5.91 11 5.25 11C4.84 11 4.53 10.86 4.31 10.55C4.03 10.2 3.94 9.81 4.03 9.38L5.06 5M9.05 5H11V9.7C11 10.05 10.89 10.35 10.64 10.62C10.39 10.88 10.08 11 9.7 11C9.36 11 9.07 10.88 8.84 10.59S8.5 10 8.5 9.66V9.5L9.05 5M13 5H14.95L15.5 9.5C15.58 9.92 15.5 10.27 15.21 10.57C14.95 10.87 14.61 11 14.2 11C13.89 11 13.61 10.88 13.36 10.62C13.11 10.35 13 10.05 13 9.7V5M7.45 12.05C8.08 12.67 8.86 13 9.8 13C10.64 13 11.38 12.67 12 12.05C12.69 12.67 13.45 13 14.3 13C15.17 13 15.92 12.67 16.55 12.05C17.11 12.67 17.86 13 18.8 13H19.03V19H5V13H5.25C6.16 13 6.89 12.67 7.45 12.05Z",
    "star": "M12,17.27L18.18,21L16.54,13.97L22,9.24L14.81,8.62L12,2L9.19,8.62L2,9.24L7.45,13.97L5.82,21L12,17.27Z",
}

# Minimal stand-ins for Home Assistant's <ha-card>, <ha-icon> and <ha-icon-button>.
HA_ELEMENTS = """
const ICONS = %s;
customElements.define("ha-card", class extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" }).innerHTML =
      "<style>:host{display:block;background:var(--card-background-color);border-radius:12px;" +
      "border:1px solid var(--divider-color);color:var(--primary-text-color);overflow:hidden}</style><slot></slot>";
  }
});
customElements.define("ha-icon", class extends HTMLElement {
  connectedCallback() {
    const path = ICONS[(this.getAttribute("icon") || "").replace("mdi:", "")] || "";
    this.style.display = "inline-flex";
    this.innerHTML = '<svg viewBox="0 0 24 24" style="width:var(--mdc-icon-size,24px);height:var(--mdc-icon-size,24px);fill:currentColor"><path d="' + path + '"/></svg>';
  }
});
customElements.define("ha-icon-button", class extends HTMLElement {
  connectedCallback() {
    this.style.cssText = "display:inline-flex;align-items:center;justify-content:center;width:48px;height:48px;color:var(--secondary-text-color)";
  }
});
""" % json.dumps(ICONS)  # noqa: UP031 - percent-format keeps the embedded JS braces un-escaped


def hours(open_, close, days=range(1, 8)):
    return [{"day": d, "closed": False, "ranges": [[open_, close]]} for d in days]


def fuel(price, updated):
    return {
        "price": price,
        "updated": updated,
        "available": True,
        "rupture": None,
        "rupture_since": None,
        "rupture_end": None,
    }


def out(since):
    return {
        "price": None,
        "updated": None,
        "available": False,
        "rupture": "temporaire",
        "rupture_since": since,
        "rupture_end": None,
    }


STATIONS = [
    {
        "station_id": 35000021,
        "station_name": "Relais Rennes Alma",
        "brand": "Total Access",
        "address": "Alma shopping centre",
        "postcode": "35200",
        "city": "Rennes",
        "distance": 2.3,
        "latitude": 48.083,
        "longitude": -1.676,
        "logo": None,
        "highway": False,
        "automate_24_24": True,
        "hours": hours("07:00", "21:00"),
        "services": ["Parcel pickup", "Truck lane", "24/7 card payment"],
        "fuels": {
            "gazole": fuel(2.249, "2026-10-19T16:30:00Z"),
            "e10": fuel(2.259, "2026-10-19T16:30:00Z"),
            "sp98": fuel(2.319, "2026-10-19T16:30:00Z"),
        },
    },
    {
        "station_id": 35510001,
        "station_name": "Intermarché Cesson-Sévigné",
        "brand": "Intermarché",
        "address": "Rue de Rennes",
        "postcode": "35510",
        "city": "Cesson-Sévigné",
        "distance": 4.6,
        "latitude": 48.118,
        "longitude": -1.606,
        "logo": None,
        "highway": False,
        "automate_24_24": True,
        "hours": hours("08:00", "20:00"),
        "services": ["Food shop", "Automatic car wash"],
        "fuels": {
            "gazole": fuel(2.265, "2026-10-19T09:00:00Z"),
            "e10": fuel(2.239, "2026-10-19T09:00:00Z"),
            "sp98": out("2026-10-18T09:00:00Z"),
        },
    },
    {
        "station_id": 35000023,
        "station_name": "Relais Malifeu",
        "brand": "Total Access",
        "address": "100-102 Route de Saint-Brieuc",
        "postcode": "35000",
        "city": "Rennes",
        "distance": 2.1,
        "latitude": 48.116,
        "longitude": -1.709,
        "logo": None,
        "highway": False,
        "automate_24_24": True,
        "hours": [{"day": d, "closed": False, "ranges": []} for d in range(1, 8)],
        "services": ["Parcel pickup"],
        "fuels": {"gazole": fuel(2.299, "2026-10-20T01:30:00Z"), "sp98": fuel(2.349, "2026-10-20T01:30:00Z")},
    },
    {
        "station_id": 35760004,
        "station_name": "Relais Saint-Grégoire",
        "brand": "Total",
        "address": "Rue du Général de Gaulle",
        "postcode": "35760",
        "city": "Saint-Grégoire",
        "distance": 6.8,
        "latitude": 48.159,
        "longitude": -1.689,
        "logo": None,
        "highway": False,
        "automate_24_24": False,
        "hours": hours("10:00", "19:30"),
        "services": ["Parcel pickup", "Hand car wash"],
        "fuels": {
            "gazole": fuel(2.319, "2026-10-20T03:30:00Z"),
            "e10": fuel(2.299, "2026-10-20T03:30:00Z"),
            "sp98": fuel(2.369, "2026-10-20T03:30:00Z"),
        },
    },
    {
        "station_id": 35510005,
        "station_name": "Relais Cesson-Sévigné",
        "brand": "Total",
        "address": "27 Route de Rennes",
        "postcode": "35510",
        "city": "Cesson-Sévigné",
        "distance": 6.4,
        "latitude": 48.114,
        "longitude": -1.614,
        "logo": None,
        "highway": False,
        "automate_24_24": True,
        "hours": hours("07:00", "20:00"),
        "services": [],
        "fuels": {
            "gazole": out("2026-10-17T07:50:00Z"),
            "e10": out("2026-10-18T10:20:00Z"),
            "sp98": out("2026-10-17T07:50:00Z"),
        },
    },
]

STATES = {
    "sensor.carburants_stations": {
        "entity_id": "sensor.carburants_stations",
        "state": str(len(STATIONS)),
        "attributes": {
            "config_entry_id": "mock",
            "fuels": [
                {"key": "gazole", "name": "Gazole"},
                {"key": "e10", "name": "E10"},
                {"key": "sp98", "name": "SP98"},
            ],
            "stations": STATIONS,
            "friendly_name": "Fuel Stations",
        },
    },
}


def empty_fuel(rupture_end=None):
    return {
        "price": None,
        "updated": None,
        "available": False,
        "rupture": None,
        "rupture_since": None,
        "rupture_end": rupture_end,
    }


ALL_FUELS = [
    {"key": "gazole", "name": "Gazole"},
    {"key": "sp95", "name": "SP95"},
    {"key": "e10", "name": "E10"},
    {"key": "sp98", "name": "SP98"},
    {"key": "e85", "name": "E85"},
    {"key": "gplc", "name": "GPLc"},
]

# Every fuel the feed knows, with a shortage and a fuel without price yet.
ALL_FUEL_STATIONS = [
    {
        **STATIONS[0],
        "fuels": {
            "gazole": fuel(2.249, "2026-10-19T16:30:00Z"),
            "sp95": fuel(2.289, "2026-10-19T16:30:00Z"),
            "e10": fuel(2.259, "2026-10-19T16:30:00Z"),
            "sp98": fuel(2.319, "2026-10-19T16:30:00Z"),
            "e85": fuel(0.899, "2026-10-19T16:30:00Z"),
            "gplc": fuel(1.049, "2026-10-19T16:30:00Z"),
        },
    },
    {
        **STATIONS[1],
        "fuels": {
            "gazole": fuel(2.265, "2026-10-19T09:00:00Z"),
            "sp95": fuel(2.279, "2026-10-19T09:00:00Z"),
            "e10": fuel(2.239, "2026-10-19T09:00:00Z"),
            "sp98": out("2026-10-18T09:00:00Z"),
            "e85": fuel(0.879, "2026-10-19T09:00:00Z"),
            "gplc": empty_fuel("2026-10-19T20:00:00Z"),
        },
    },
    {
        **STATIONS[3],
        "fuels": {
            "gazole": fuel(2.319, "2026-10-20T03:30:00Z"),
            "sp95": fuel(2.309, "2026-10-20T03:30:00Z"),
            "e10": fuel(2.299, "2026-10-20T03:30:00Z"),
            "sp98": fuel(2.369, "2026-10-20T03:30:00Z"),
            "e85": fuel(0.919, "2026-10-20T03:30:00Z"),
            "gplc": fuel(1.029, "2026-10-20T03:30:00Z"),
        },
    },
]

ALL_FUEL_STATES = {
    "sensor.carburants_stations": {
        **STATES["sensor.carburants_stations"],
        "state": str(len(ALL_FUEL_STATIONS)),
        "attributes": {
            **STATES["sensor.carburants_stations"]["attributes"],
            "fuels": ALL_FUELS,
            "stations": ALL_FUEL_STATIONS,
        },
    },
}

SHOTS = [
    {"file": "card", "theme": "light", "config": {}, "expand": None},
    {"file": "card-dark", "theme": "dark", "config": {}, "expand": None},
    # The car at the pump from the catalogue.
    {"file": "card-catalogue", "theme": "light", "config": {"model": "renault-captur"}, "expand": None},
    {"file": "card-catalogue-dark", "theme": "dark", "config": {"model": "renault-captur"}, "expand": None},
    {
        "file": "card-expanded",
        "theme": "light",
        "config": {"title": "Around home", "sort": "distance"},
        "expand": "35000021",
    },
    {
        "file": "card-expanded-dark",
        "theme": "dark",
        "config": {"title": "Around home", "sort": "distance"},
        "expand": "35000021",
    },
    {
        "file": "card-all-fuels",
        "theme": "light",
        "config": {"title": "All fuels"},
        "expand": None,
        "states": ALL_FUEL_STATES,
    },
    {
        "file": "card-all-fuels-dark",
        "theme": "dark",
        "config": {"title": "All fuels"},
        "expand": None,
        "states": ALL_FUEL_STATES,
    },
    # The mini card: cheapest Gazole and its station, at the width of half a Sections view.
    {"file": "mini-card", "theme": "light", "config": {"fuel": "gazole"}, "expand": None, "card": "mini", "width": 280},
    {
        "file": "mini-card-dark",
        "theme": "dark",
        "config": {"fuel": "gazole"},
        "expand": None,
        "card": "mini",
        "width": 280,
    },
    # The mini card expanded (its detail button pressed): the full list card, at the width of the list card.
    {
        "file": "mini-card-zoom",
        "theme": "light",
        "config": {"fuel": "gazole"},
        "expand": None,
        "card": "mini",
        "zoom": True,
    },
    {
        "file": "mini-card-zoom-dark",
        "theme": "dark",
        "config": {"fuel": "gazole"},
        "expand": None,
        "card": "mini",
        "zoom": True,
    },
]


# ── Map card ──────────────────────────────────────────────────────────────────
# Position of "Locate me", in Rennes.
HERE = {"latitude": 48.112, "longitude": -1.68}
HOME_STATE = {
    "zone.home": {"entity_id": "zone.home", "state": "0", "attributes": {"latitude": 48.105, "longitude": -1.66}}
}
MAP_STATES = {**STATES, **HOME_STATE}


def station(station_id, name, brand, address, city, distance, lat, lon, fuels, followed=False):
    return {
        "station_id": station_id,
        "station_name": name,
        "brand": brand,
        "address": address,
        "postcode": "35000",
        "city": city,
        "distance": distance,
        "latitude": lat,
        "longitude": lon,
        "logo": None,
        "highway": False,
        "automate_24_24": True,
        "hours": hours("07:00", "21:00"),
        "services": [],
        "fuels": fuels,
        "followed": followed,
    }


def three(gazole, e10, sp98, updated="2026-10-20T05:00:00Z"):
    return {"gazole": fuel(gazole, updated), "e10": fuel(e10, updated), "sp98": fuel(sp98, updated)}


# "Locate me", 2 km: a followed station nearby, and others the integration doesn't follow.
NEARBY = [
    station(
        35000033,
        "Esso Rennes Nord",
        "Esso",
        "Boulevard d'Armorique",
        "Rennes",
        1.5,
        48.1255,
        -1.676,
        three(2.289, 2.279, 2.349),
    ),
    station(
        35000035,
        "Carrefour Market Thabor",
        "Carrefour Market",
        "Rue de Paris",
        "Rennes",
        1.2,
        48.1188,
        -1.6921,
        three(2.259, 2.249, 2.329),
    ),
    station(
        35000031,
        "Leclerc Rennes Colombier",
        "E.Leclerc",
        "Boulevard de la Liberté",
        "Rennes",
        1.3,
        48.112,
        -1.6575,
        three(2.199, 2.209, 2.289),
    ),
    {**STATIONS[2], "distance": 1.3, "latitude": 48.1052, "longitude": -1.6935, "followed": True},
    station(
        35000034,
        "Super U Rennes Sud",
        "Super U",
        "Rue de Châtillon",
        "Rennes",
        1.6,
        48.0985,
        -1.6733,
        three(2.219, 2.215, 2.299),
    ),
]
# Search "Cesson": the stations of Cesson-Sévigné only.
CESSON = [
    {**STATIONS[1], "followed": True},
    {**STATIONS[4], "followed": True},
    station(
        35510009,
        "Leclerc Cesson-Sévigné",
        "E.Leclerc",
        "Rue de la Rigourdière",
        "Cesson-Sévigné",
        5.9,
        48.124,
        -1.597,
        three(2.205, 2.199, 2.279),
    ),
    station(
        35510010,
        "Avia Cesson-Sévigné",
        "Avia",
        "Route de Paris",
        "Cesson-Sévigné",
        6.9,
        48.130,
        -1.585,
        three(2.279, 2.269, 2.339),
    ),
]
MAP_FUELS = STATES["sensor.carburants_stations"]["attributes"]["fuels"]
SEARCH_RESULTS = {
    "near": {"place": None, **HERE, "fuels": MAP_FUELS, "stations": NEARBY},
    "city": {"place": "Cesson-Sévigné", **HERE, "fuels": MAP_FUELS, "stations": CESSON},
}
MAP_CONFIG = {
    # OpenStreetMap raster tiles, like map_style: osm, served from the local cache.
    "map_style": "custom",
    "tile_url": f"{ORIGIN}/tiles/{{z}}/{{x}}/{{y}}.png",
    "tile_attribution": "&copy; OpenStreetMap contributors",
}
MAP_SHOTS = [
    {"file": "map", "theme": "light", "config": {}, "action": None},
    {"file": "map-dark", "theme": "dark", "config": {}, "action": None},
    {"file": "map-nearby", "theme": "light", "config": {"radius": 2}, "action": "near"},
    {"file": "map-nearby-dark", "theme": "dark", "config": {"radius": 2}, "action": "near"},
    {"file": "map-search", "theme": "light", "config": {}, "action": "city"},
    {"file": "map-search-dark", "theme": "dark", "config": {}, "action": "city"},
]


class TileError(RuntimeError):
    """An OpenStreetMap tile could not be downloaded: no blank map in the README."""


# Playwright's own HTTP client (set in main): it has its own certificates, unlike python.org's
# Python on macOS, which can't verify HTTPS until "Install Certificates.command" has run.
HTTP = {}


def osm_tile(z, x, y):
    """One OpenStreetMap tile, from scripts/tiles or downloaded once (tile usage policy: identify, cache)."""
    path = TILES_DIR / str(z) / str(x) / f"{y}.png"
    if not path.exists():
        url = f"https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        try:
            resp = HTTP["client"].get(url, headers={"User-Agent": USER_AGENT}, timeout=30000)
        except Exception as err:  # noqa: BLE001 - any network failure means the same thing here
            raise TileError(f"{url}: {err}") from err
        if not resp.ok or not resp.body().startswith(b"\x89PNG"):
            raise TileError(f"{url}: HTTP {resp.status}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(resp.body())
        print(f"downloaded scripts/tiles/{z}/{x}/{y}.png")
    return path.read_bytes()


def retina_tile(z, x, y):
    """Tile z/x/y at 512 px from its four children, so the map stays sharp at device_scale_factor 2."""
    from PIL import Image

    tile = Image.new("RGB", (512, 512), "#f2efe9")
    for dx in (0, 1):
        for dy in (0, 1):
            child = Image.open(io.BytesIO(osm_tile(z + 1, 2 * x + dx, 2 * y + dy))).convert("RGB")
            tile.paste(child, (256 * dx, 256 * dy))
    out = io.BytesIO()
    tile.save(out, "PNG", optimize=True)
    return out.getvalue()


ERRORS: list[str] = []


# The cars of the catalogue (juju35/vehicle-images), from a fixed release: a later one must not change the captures.
CATALOGUE = "https://cdn.jsdelivr.net/gh/juju35/vehicle-images@1/"


def serve_catalogue(route):
    url = route.request.url.replace("@1/", "@1.0.1/")
    with urllib.request.urlopen(url, timeout=30) as answer:  # noqa: S310 - a fixed https address
        body = answer.read()
    route.fulfill(body=body, content_type="image/svg+xml", headers={"Access-Control-Allow-Origin": "*"})


# Waits for the car of the catalogue: in the scene, then loaded. It comes from the network, no fixed delay is enough.
# A car that never comes stops the script: never a capture without it.
CARS_DRAWN = """async (expected) => {
  const cars = () => {
    const found = [];
    const walk = (root) => {
      for (const el of root.querySelectorAll("*")) {
        if (el.localName === "image" && /vehicle-images@|^blob:/.test(el.getAttribute("href"))) found.push(el);
        if (el.shadowRoot) walk(el.shadowRoot);
      }
    };
    walk(document);
    return found;
  };
  // Counted in frames, about 20 s: the scripts can freeze the page's clock.
  for (let frame = 0; cars().length < expected; frame += 1) {
    if (frame > 1200) throw new Error(`${cars().length} of ${expected} cars of the catalogue drawn`);
    await new Promise((r) => requestAnimationFrame(r));
  }
  await Promise.all(cars().map((el) => el.decode()));
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
}"""


def wait_for_cars(page, config):
    if config.get("model"):
        page.evaluate(CARS_DRAWN, 1)


def serve(route):
    """The made-up origin: pages (/light or /dark, ?width=), the integration's static files and the map tiles."""
    path, _, query = route.request.url[len(ORIGIN) :].partition("?")
    if path in ("/light", "/dark"):
        width = int(re.search(r"width=(\d+)", query).group(1)) if "width=" in query else WIDTH
        route.fulfill(body=page_html(path[1:], width), content_type="text/html")
    elif match := re.fullmatch(r"/tiles/(\d+)/(\d+)/(\d+)\.png", path):
        try:
            route.fulfill(body=retina_tile(*map(int, match.groups())), content_type="image/png")
        except TileError as err:
            ERRORS.append(str(err))
            route.abort()
    elif path.startswith("/carburants_france_static/"):
        file = FRONTEND / path[len("/carburants_france_static/") :]
        types = {".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".png": "image/png"}
        route.fulfill(body=file.read_bytes(), content_type=types.get(file.suffix, "application/octet-stream"))
    else:
        route.fulfill(status=404, body="")


def mount_map(context, shot):
    """Mount the map card for one shot on a fresh page and return it (shared by the stills and the locate GIF)."""
    page = context.new_page()
    page.on("pageerror", lambda err: print(f"pageerror: {err}"))
    page.goto(f"{ORIGIN}/{shot['theme']}?width={MAP_WIDTH}")
    page.add_script_tag(content=HA_ELEMENTS)
    page.add_script_tag(content=CARD_JS)
    page.evaluate(
        """({config, states, dark, results}) => {
          const el = document.createElement("carburants-france-map-card");
          el.setConfig({type: "custom:carburants-france-map-card", ...config});
          el.hass = {states, language: "en", locale: {language: "en"}, themes: {darkMode: dark}, user: {id: "u"},
                     callService: () => Promise.resolve(),
                     callWS: (msg) => Promise.resolve(msg.type === "carburants_france/search"
                       ? structuredClone(msg.query ? results.city : results.near) : {})};
          document.getElementById("root").appendChild(el);
        }""",
        {
            "config": {**MAP_CONFIG, **shot["config"]},
            "states": MAP_STATES,
            "dark": shot["theme"] == "dark",
            "results": SEARCH_RESULTS,
        },
    )
    card = page.locator("carburants-france-map-card")
    card.locator(".leaflet-marker-icon").first.wait_for(state="attached")
    return page


def wait_tiles(page):
    """The map settled on its final view: no zoom or pan animation, the tiles of the final zoom all loaded and
    faded in, and the scaled-up tiles of the zooms passed through on the way pruned (they would show blurry),
    the view unchanged for 600 ms."""
    if ERRORS:
        raise TileError(ERRORS[0])
    page.wait_for_function(
        """() => {
          const map = document.querySelector("carburants-france-map-card")._map;
          const grid = map && Object.values(map._layers).find((l) => l._levels && l._tiles);
          if (!grid || map._animatingZoom || map._panAnim?._inProgress || grid._loading) return false;
          const levels = Object.values(grid._levels).filter((l) => l.el.querySelector(".leaflet-tile"));
          const tiles = levels.flatMap((l) => [...l.el.querySelectorAll(".leaflet-tile")]);
          const settled = levels.length === 1 && levels[0].zoom === grid._tileZoom && tiles.length
            && tiles.every((t) => t.complete && t.naturalWidth && t.classList.contains("leaflet-tile-loaded")
                                  && getComputedStyle(t).opacity === "1");
          const view = `${map.getCenter().lat},${map.getCenter().lng},${map.getZoom()}`;
          const now = performance.now();
          if (!settled || window.__view !== view) {
            window.__view = view;
            window.__since = now;
            return false;
          }
          return now - window.__since > 600;
        }""",
        timeout=60000,
        polling=100,
    )
    if ERRORS:
        raise TileError(ERRORS[0])


def map_shot(context, shot, out_dir):
    page = mount_map(context, shot)
    card = page.locator("carburants-france-map-card")
    if shot["action"] == "near":
        card.locator(".locate").click()
        card.locator(".locate.active").wait_for()
    elif shot["action"] == "city":
        card.locator(".searchbar input").fill("Cesson")
        card.locator(".searchbar input").press("Enter")
        card.locator(".searchbar .clear:not(.empty)").wait_for()
    wait_tiles(page)
    name = f"{shot['file']}.png"
    framed_shot(page, out_dir / name, MAP_WIDTH)
    print(f"screenshots/{name}")
    page.close()


def page_html(theme, width=WIDTH):
    variables = "".join(f"{k}:{v};" for k, v in {**THEMES[theme], **COMMON}.items())
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
  :root {{ {variables} }}
  body {{ margin: 0; padding: 16px; background: var(--primary-background-color); color: var(--primary-text-color);
         font-family: Roboto, Inter, "Segoe UI", Helvetica, Arial, sans-serif; width: {width}px; }}
</style></head><body><div id="root"></div></body></html>"""


def shrink_png(path):
    """Rewrite a screenshot as a 256-colour palette PNG: about a quarter of the size, no visible loss on a card,
    so each refresh of the screenshots adds little to the repository history. Deterministic (same image, same file)."""
    from PIL import Image

    with Image.open(path) as image:
        small = image.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    small.save(path, optimize=True)


def same_pixels(a, b):
    """True when two images (every frame of a GIF) decode to the same pixels, whatever their bytes."""
    from PIL import Image, ImageChops, ImageSequence

    if not Path(a).exists() or not Path(b).exists():
        return False
    with Image.open(a) as image_a, Image.open(b) as image_b:
        frames_a = [frame.convert("RGBA") for frame in ImageSequence.Iterator(image_a)]
        frames_b = [frame.convert("RGBA") for frame in ImageSequence.Iterator(image_b)]
    if len(frames_a) != len(frames_b):
        return False
    # alpha_only=False: on an RGBA image getbbox() only looks at the alpha channel by default, so two opaque
    # screenshots of different colours would count as the same.
    return all(
        x.size == y.size and ImageChops.difference(x, y).getbbox(alpha_only=False) is None
        for x, y in zip(frames_a, frames_b, strict=True)
    )


def replace_if_changed(new, path):
    """Move a fresh render over the committed screenshot only when its pixels differ: an unchanged screenshot keeps
    its file (no commit of new bytes for the same image)."""
    new, path = Path(new), Path(path)
    if same_pixels(new, path):
        new.unlink()
        return False
    shutil.move(new, path)
    return True


def framed_shot(page, path, width):
    """The card with 16 px of theme background around it."""
    box = page.locator("#root").bounding_box()
    fresh = Path(tempfile.mkdtemp()) / Path(path).name
    page.screenshot(
        path=str(fresh),
        clip={"x": 0, "y": 0, "width": width + 32, "height": int(box["height"] + 0.999) + 32},
        animations="disabled",
    )
    shrink_png(fresh)
    replace_if_changed(fresh, path)


def mount(context, shot):
    """Mount the list card for one shot on a fresh page and return it (shared by the stills and the GIF)."""
    # A new page per shot: the card script is evaluated once per page (no "already declared").
    page = context.new_page()
    page.on("pageerror", lambda err: print(f"pageerror: {err}"))
    page.clock.set_fixed_time(NOW)
    page.goto(f"{ORIGIN}/{shot['theme']}?width={shot.get('width', WIDTH)}")
    page.add_script_tag(content=HA_ELEMENTS)
    page.add_script_tag(content=CARD_JS)
    page.evaluate(
        """({config, states, dark, tag}) => {
          const el = document.createElement(tag);
          el.setConfig({type: `custom:${tag}`, ...config});
          el.hass = {states, language: "en", locale: {language: "en"}, themes: {darkMode: dark},
                     callService: () => Promise.resolve(), callWS: () => Promise.resolve({})};
          document.getElementById("root").appendChild(el);
        }""",
        {
            "config": shot["config"],
            "states": shot.get("states", STATES),
            "dark": shot["theme"] == "dark",
            "tag": "carburants-france-mini-card" if shot.get("card") == "mini" else "carburants-france-card",
        },
    )
    return page


# Every animation of the page, in the document and in every shadow root (document.getAnimations() does not see the
# cards' shadow roots, where the spinner and the pulse run): a finite one (a CSS transition) is finished, a looping
# one is paused at t ms. Returns how many looping animations were stepped.
STEP_ANIMATIONS = """(t) => {
  const all = [];
  const walk = (root) => {
    all.push(...root.getAnimations());
    for (const el of root.querySelectorAll("*")) if (el.shadowRoot) walk(el.shadowRoot);
  };
  walk(document);
  let looping = 0;
  for (const a of all) {
    if (a.effect?.getComputedTiming().iterations !== Infinity) { a.finish(); continue; }
    a.pause();
    a.currentTime = t;
    looping += 1;
  }
  return looping;
}"""


def step_animations(page, t):
    """Freeze every animation of the page (shadow roots included) at t ms; returns the looping ones stepped."""
    return page.evaluate(STEP_ANIMATIONS, t)


def encode_gif(frame_dir, fps, width, out):
    """The frames f000.png… of frame_dir as a looping GIF. Deterministic: the palette is computed from the frames
    alone and the dithering is ordered (Bayer), never error diffusion or random, on one thread, so the same
    frames always give the same file."""
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-filter_threads",
            "1",
            "-framerate",
            str(fps),
            "-i",
            f"{frame_dir}/f%03d.png",
            "-vf",
            f"scale={width}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
            "-threads",
            "1",
            "-bitexact",
            "-loop",
            "0",
            str(out),
        ],
        check=True,
    )


def animate(context, shot, *, fps=20, seconds=2, prime="el._refreshing = true;"):
    """Record a card animation as a looping screenshots/<file>.gif (needs ffmpeg). `prime` is the JS that puts the
    card in its animated state. The clock is frozen and every animation (shadow roots included) is paused and
    stepped frame by frame, so the GIF is identical whatever the machine's speed and from one run to the next."""
    if shot.get("card") == "map":
        page = mount_map(context, shot)
        wait_tiles(page)
        # Frozen only now: Leaflet needs a running clock to fade the tiles in. The clock is the whole context's, so
        # the caller gives this GIF a context of its own (see main()).
        page.clock.set_fixed_time(NOW)
        render = "el._renderHeader();"
    else:
        page = mount(context, shot)
        render = "el._render();"
    page.evaluate(f"""() => {{ const el = document.getElementById("root").firstElementChild; {prime} {render} }}""")
    page.wait_for_timeout(200)
    width = shot.get("width", WIDTH)
    box = page.locator("#root").bounding_box()
    clip = {"x": 0, "y": 0, "width": width + 32, "height": int(box["height"] + 0.999) + 32}
    frames = round(fps * seconds)
    with tempfile.TemporaryDirectory() as frame_dir:
        for i in range(frames):
            if not step_animations(page, (i * 1000) / fps):
                raise SystemExit(f"{shot['file']}.gif: no animation to step")
            page.screenshot(path=f"{frame_dir}/f{i:03d}.png", clip=clip)
        page.close()
        out = f"{frame_dir}/{shot['file']}.gif"
        encode_gif(frame_dir, fps, clip["width"], out)
        replace_if_changed(out, ROOT / "screenshots" / f"{shot['file']}.gif")
    print(f"screenshots/{shot['file']}.gif")


def map_context(browser):
    """A browser context for the map card: Leaflet and the tiles come from the made-up origin, the position from
    the browser."""
    context = browser.new_context(
        device_scale_factor=2,
        viewport={"width": 1000, "height": 1400},
        locale="en-US",
        timezone_id="Europe/Paris",
        geolocation=HERE,
        permissions=["geolocation"],
    )
    context.route(f"{ORIGIN}/**", serve)
    return context


def main():
    out_dir = ROOT / "screenshots"
    with sync_playwright() as p:
        # --disable-partial-raster: whole tiles are redrawn, so anti-aliased edges never depend on the frames before.
        browser = p.chromium.launch(
            executable_path=os.environ.get("CHROMIUM") or None, args=["--disable-partial-raster"]
        )
        context = browser.new_context(
            device_scale_factor=2, viewport={"width": 1000, "height": 2400}, locale="en-US", timezone_id="Europe/Paris"
        )
        # Served from the made-up origin too, so the cards find the brand logos.
        context.route(f"{ORIGIN}/**", serve)
        context.route(f"{CATALOGUE}**", serve_catalogue)
        for shot in SHOTS:
            page = mount(context, shot)
            if shot["expand"]:
                page.locator(f'.station[data-id="{shot["expand"]}"] .row').click()
            if shot.get("zoom"):
                page.locator("ha-card.mini .zoom").click()
            # Every logo loaded (lazy images: scrolled into view by the tall viewport).
            page.wait_for_function(
                """() => [...document.getElementById("root").firstElementChild.shadowRoot.querySelectorAll("img")]
                  .every((img) => img.complete)"""
            )
            page.wait_for_timeout(600)
            wait_for_cars(page, shot["config"])
            name = f"{shot['file']}.png"
            framed_shot(page, out_dir / name, shot.get("width", WIDTH))
            page.close()
            print(f"screenshots/{name}")

        # The refresh button spinning while prices reload, as a looping GIF (same mount as the plain card shot),
        # in both themes.
        for theme, file in (("light", "refreshing"), ("dark", "refreshing-dark")):
            animate(context, {"file": file, "theme": theme, "config": SHOTS[0]["config"]})

        # The map card: Leaflet and the tiles come from the made-up origin, the position from the browser.
        context = map_context(browser)
        HTTP["client"] = p.request.new_context()
        # No frozen clock here: Leaflet fades the tiles in with the current time, a fixed one
        # leaves them transparent. The map shows no time, the popups stay closed.
        try:
            for shot in MAP_SHOTS:
                map_shot(context, shot, out_dir)
            # The "locate me" button pulsing while the map looks up the nearby stations (map card only), both themes.
            # Each GIF in its own context: animate() freezes the clock once the tiles settled, and the clock belongs
            # to the whole context (a frozen one would leave the next map's tiles transparent).
            for theme, file in (("light", "locate"), ("dark", "locate-dark")):
                gif_context = map_context(browser)
                animate(
                    gif_context,
                    {"file": file, "theme": theme, "config": {}, "card": "map", "width": MAP_WIDTH},
                    prime="el._busy = 'near';",
                )
                gif_context.close()
        except Exception as err:
            raise SystemExit(
                f"Map screenshots not made, OpenStreetMap tiles unreachable: {ERRORS[0] if ERRORS else err}"
            ) from err
        browser.close()


if __name__ == "__main__":
    main()
