# Changelog

## 1.26.0 - 2027-01-01

### Features
- **`animations: false`**: stops everything that moves in one card, its animations and its transitions, and keeps its states and its buttons. In YAML and in the visual editor, for the three cards. Nothing changes without it, and the reduced motion setting of the system still stops them everywhere.

## 1.25.1 - 2026-12-30

### Fixes
- **Past prices**: when the archive of a year cannot be read, the `carburants_france.import_prices` action still imports the years after it instead of nothing; run it again later for the rest
- **Past prices**: two imports started at the same time no longer download the same archives twice

### Performance
- The JavaScript files of the release are minified: they are about a quarter smaller, so dashboards download and read them faster. Nothing else changes.

## 1.25.0 - 2026-12-30

### Features
- **Past prices**: the `carburants_france.import_prices` action fills the history of the Best price sensors with the official archives, for the time before Home Assistant recorded them (the last 365 days by default). What is already recorded is never replaced.

### Performance
- The cards without an `entity` option no longer search every entity of Home Assistant at each state change.

## 1.24.1 - 2026-12-30

### Performance
- The card shows faster the first time after an update, away from home above all: Home Assistant now sends the files of the integration compressed, 140 KB instead of 470 KB

## 1.24.0 - 2026-12-28

### Features
- **Header**: the car at the pump can be yours on the list, mini and map cards, one of the 456 cars of the catalogue, in a factory paint or any other colour, picked in the visual editor (search, brands, paints) or in YAML (`model` and `paint`). A line of `vehicles` can have its own. The drawings are served by jsDelivr and loaded only when a car is chosen; without a choice nothing changes.

## 1.23.2 - 2026-12-27

### Fixes
- **Header**: the car of the picture is a new, more detailed green one.

## 1.23.1 - 2026-12-25

### Fixes
- Map card: pinching on a trackpad zooms the map, in Safari too, instead of the page. Scrolling with two fingers still scrolls the page.

## 1.23.0 - 2026-12-22

### Features
- Stations card: the fuels follow the order of the `fuels` option, and the visual editor lets you drag them into place (#103). The first one is also the default fuel to sort by price and the first on the header's totem. Without the option, every fuel stays in the usual order.
- Mini card: without `fuel` nor `sort_fuel`, it shows the first fuel of the `fuels` option, like its full view.

## 1.22.0 - 2026-12-22

### Features
- Add detail to the fuel station and car in the illustrated header.

## 1.21.0 - 2026-12-22

### Features
- Stations card: a vehicle's fuel is now optional. Without one, the card keeps its fuels side by side, each with the cost of filling or topping up this vehicle's tank (#103).

## 1.20.0 - 2026-12-21

### Features
- Stations card: set your vehicles in the visual editor (name, fuel and tank capacity) and switch between them on the card; the browser remembers the choice (#98). Cards without a vehicle keep the Tank capacity entity.
- Stations card: an optional fuel level sensor per vehicle (% or L remaining) estimates the cost of the top-up instead of a full tank.

## 1.19.0 - 2026-12-21

### Features
- Show the estimated full tank cost above each available fuel on the stations card and highlight the cheapest fill per fuel when tank capacity is set (#98).

## 1.18.0 - 2026-12-13

### Features
- New icon, in the shared style of the ha-* integrations: a rounded tile in the colour of its family, a white pictogram that says what it does and a round badge for the detail (mdi:gas-station + mdi:currency-eur).

## 1.17.10 - 2026-12-12

### Fixes
- Cards: a card built while its language file was loading, before being attached to the page (masonry view, cached view, cold start of the iOS app), is redrawn once the file is in instead of staying in English. A file that fails to load is fetched again (after 1, 2, 4, 8 then 16 s), and the language picked in Home Assistant is fetched as soon as the card loads, along with the page's.
- Visual editors: field labels are translated again with the choices once the language's file is in.
- Cards: no filled button, like the other ha-* cards — "Directions" (list card and map popup) outlined in the accent colour on a see-through face, the show / hide stations button outlined, 18 px radius, 13 px medium text; the map's button keeps the card background under its outline.

## 1.17.9 - 2026-12-10

### Fixes
- Status pill: placed again whenever the card's width changes, even by a fraction of a pixel. The width was rounded, so a card crossing a CSS breakpoint by a quarter of a pixel kept the old placement, the title cut beside the label.

## 1.17.8 - 2026-12-05

### Fixes
- Cards: a fuel in permanent shortage (no longer sold) shows again, as a shortage like a temporary one ("Out of stock" and since when), instead of disappearing: in the list card (with `show_out_of_stock`), the map card's pins and popups.

## 1.17.7 - 2026-12-05

### Fixes
- A fuel in permanent shortage (no longer sold) keeps its In stock binary sensor, off, instead of losing it as 1.17.6 did: only its Price sensor goes. Every followed fuel the station lists in the feed now has an In stock sensor, so the ones removed by 1.17.6 come back, off; it stays off if the feed later drops the fuel.

## 1.17.6 - 2026-12-05

### Fixes
- A fuel a station no longer sells (definitive shortage in the feed) loses its price and in stock entities: at once when the shortage shows up, and at setup for entities left from before, which Home Assistant otherwise kept as "no longer provided". They come back only if the station sells the fuel again, not when the station is missing from an answer nor when the feed later drops the fuel (it no longer reappears as an empty, unknown price); a station missing from the feed still keeps the entities of the fuels it sells.

## 1.17.5 - 2026-11-24

### Maintenance
- The frontend sources (`carburants-france-card.js`) are split into ES modules (`src/carburants-france-card/`, translations one file per language), assembled at build by `scripts/build-frontend.mjs` into the same single files, which are no longer committed. No behaviour change.

## 1.17.4 - 2026-11-22

### Performance
- Card picker: the previews are back (`preview: true`), and light. Each card's preview is drawn only once it scrolls into view of Home Assistant's card picker, which otherwise builds the preview of every card at once: until then it holds Home Assistant's state (no render, no history request, no animation). On a dashboard or in the card editor the card is drawn as before.

## 1.17.3 - 2026-11-22

### Performance
- Card picker: the cards no longer ask Home Assistant for a live preview (`preview: false` in `window.customCards`). The picker drew every card at once (history requests, animations), which made the list slow to open; it now shows each card's description instead.

## 1.17.2 - 2026-11-20

### Fixes
- Cards: a tap elsewhere on the page folds them back on iOS too (Safari and the companion app send no click for a tap on something that is not clickable): the unfolded station and the out of stock stations of the list card, the mini card's full view, the map card's station popup.
- Cards: leaving the page (another dashboard view, a conditional card hidden) brings the list and mini cards back to their default state, and closes the map card's station popup.
- Cards: a state update no longer makes the page jump. The list, mini and map cards patch their header and rows in place instead of drawing them again (brand logos, the banner picture and its animations are kept, so no row loses its height for a frame and the sections grid does not reflow); an update of another entity changes nothing in the map card either (its status pill was measured again and its locate button rewritten on every update).

### Maintenance
- Tests: the coverage of the cards is now measured (`node --test --experimental-test-coverage`).
- Tests: the map card is tested with a Leaflet stand-in (map built once, Home Assistant tile proxy and its fallback, custom tiles, markers, out of stock toggle, popup kept over a redraw, nearby search area, home, fit).

## 1.17.1 - 2026-11-18

### Fixes
- Illustrated header: `auto` now follows the Home Assistant theme alone — a light theme keeps the day picture after sunset, a dark theme still shows the night one.

## 1.17.0 - 2026-11-17

### Features
- Animated illustrated header on the list, mini and map cards: a 90 px banner with the title and subtitle on the sky and a fuel station on the right — price totem showing the card's cheapest prices, canopy, pumps and a car filling up — on a 10 px road strip, with day and night pictures (follows `sun.sun` or the dark theme, `illustration_theme: day | night` to force one) and still under reduced motion. The header icon colour follows the data (primary when prices are in stock, amber when every fuel is out of stock, grey with no station, red when unavailable), and the mini card shows the cheapest station's brand logo on it. `illustration: false` keeps the classic header; both options are in the visual editors, translated in every language.
- Status pill after the title on the list, mini and map cards (banner and classic header), in the header icon's colour: the stations count, Out of stock or Data unavailable; it stays beside the title only while the title stays whole and the pill keeps its whole label (measured by the card in every language, no fixed width threshold), otherwise it drops under a one-line subtitle, and keeps its dot alone when even that does not fit the banner, and at 200 px or less. The count moved from the subtitle to the pill. At 300 px and below the fuel station shrinks to the right of the banner. The refresh and expand / collapse buttons are 24 px frosted discs on the banner's top-right line, the detail button in the corner.
- Map card: the search field (shorter placeholder, "Town or postcode") and the radius list now sit over the map at its top left, the zoom, full screen and **Locate me** buttons in one bar at its bottom right, and **Show the out of stock station** at its bottom left.
- Night picture with the dark theme even while the sun is up (it used to wait for sunset when `sun.sun` exists).

### Documentation
- README: screenshots of the mini card expanded to the full list card, light and dark.

## 1.16.0 - 2026-11-15

### Features
- The configuration can now be completed without following any station: a new **Follow stations** switch on the first step lets you set up the integration with the map card alone, which shows every station around you (asked in #68). Stations stay optional in the options too, so you can stop following all of them and keep only the map card.

## 1.15.0 - 2026-11-12

### Features
- `show_title` and `show_subtitle` options (also in the visual editor) hide the stations card header's title and its subtitle (the number of stations), separately, for a card placed under a section heading of its own (asked in juju35/ha-vehicle-card#72).

## 1.14.1 - 2026-11-09

### Maintenance
- No code change: released again to check the installation from the Marketplace.

## 1.14.0 (2026-11-09)

### Features
- **Tank capacity** number entity (litres, set once, kept across restarts) and a **Full tank** sensor per fuel: what a full tank costs at the best price, with the station as attributes.
- **`carburants_france_price_drop` event** when the best price of a followed fuel goes down by at least 0.01 €/L from its highest since the last event, with the fuel, the new and previous prices, the drop and the station: a notification on each fall needs no template.

## 1.13.0 (2026-11-09)

### Performance
- **Translations load on demand**: in the release zip, the frontend files keep English only (`carburants-france-card.js` 210 KB → 175 KB) and each other language is its own `<file>.i18n.<lang>.js` file next to them, fetched the first time a card or the panel needs it. Home Assistant loads the card on every dashboard, so each page used to download and parse all 22 languages to use one. The cards and panel are defined once the page's language has arrived (a few milliseconds), so they render translated from the start.

### Maintenance
- The Marketplace now installs the release zip (`zip_release`), like the other ha-* integrations: the split files are only in it.
- The repository keeps every language in the sources: the release runs `scripts/split-frontend.mjs` before building the zip, and the Validate workflow checks the split on a copy (every table is rebuilt from the split files and compared).

## 1.12.2 (2026-11-09)

### Fixes
- The card's cache-busting hash no longer fails on a Python built in FIPS mode, where a plain `md5()` is refused: it is computed with `usedforsecurity=False`, as in ha-parcel and ha-reverse-proxy.

## 1.12.1 (2026-11-08)

### Fixes
- The Target price entities stay available and settable while the fuel price feed is down.
- List and mini cards with `language: auto` follow a change of the Home Assistant language without a page reload.

## 1.12.0 (2026-11-07)

### Changes
- **Maximum price age** option (7 days by default): a price the station has not updated for longer is left out of the best price, the low price sensor and the 30-day trend. Price sensors show its age (`age_days`) and whether it is too old (`stale`).

### Fixes
- Removing a fuel in the options also removes its Low price and Target price entities, instead of leaving them orphaned.
- Cards: the open or closed status and today's hours use the station's local time (mainland France, or the overseas department's time zone), not the browser's clock.

## 1.11.0 (2026-11-07)

### Changes
- **Mini card** (`custom:carburants-france-mini-card`): the cheapest price of one fuel (`fuel` option) and the station selling it on one line; its detail button shows the full list card, and a click outside brings the compact view back. In the card picker and the visual editor, translated in every language of the cards.
- **Diagnostics**: the integration's diagnostics download gives the options and the last data of the feed, with station addresses, positions and distances, any search text and any key redacted.

## 1.10.0 (2026-11-07)

### Changes
- **Target price** per fuel (`number` entity, €/L, kept across restarts) and **Low price** binary sensor, on while the best price is at or below the target — a ready-made trigger for a "cheap fuel" notification, with the price and the station as attributes.
- **30-day trend** on the Best price sensors: `average_30d`, `lowest_30d`, `highest_30d` from the recorder's daily statistics (read at start and every 6 hours), and `change_30d`, today's best price against that average.
- Translated in every language of the integration.

## 1.9.8 (2026-11-04)

### Documentation
- README: images and links use absolute URLs, so the screenshots, icons, badges and links display in HACS (relative paths broke there).
- README: screenshots get a display size, so cards no longer show oversized in HACS and on GitHub.

## 1.9.7 (2026-11-04)

### Changes
- Added Romanian, Danish, Swedish, Bulgarian, Russian, Ukrainian, Hungarian, Slovak, Czech, Slovenian, Latvian and Greek translations: configuration and options forms, entity names, the refresh action, and both cards (list and map, with their visual editors). The `language` option offers `ro`, `da`, `sv`, `bg`, `ru`, `uk`, `hu`, `sk`, `cs`, `sl`, `lv` and `el`. In the list card, the station count agrees with its number where the language needs it (Romanian, Slovak, Czech, Slovenian dual, Latvian).

## 1.9.6 (2026-11-01)

### Fixes
- List card: when the Stations sensor is unavailable or unknown (feed unreachable at startup, integration reloading), the header says "Data unavailable" in the card language instead of "unavailable stations", and the list explains that the prices are unavailable for now instead of "No station to show". The map card shows the same message above the map.
- List card: the station count agrees with its number in every language: "1 station" in English and French, "1 Tankstelle", "1 estación", and in Serbian "2 станице" / "2 stanice" for 2-4, 22-24…
- List and map cards: the status texts (Open, Closed, 24/7 automat, Out of stock, best price, and the coloured prices and labels on the map) are now readable in light and dark themes (contrast of at least 4.5:1); borders and map pins keep their state colour. Out of stock fuel tiles are no longer faded.
- List card on a narrow card: the fuel tiles wrap under the station instead of overflowing, the opening status goes under the station name, and the opening hours stay inside the card. In a Sections view the card now takes at least 9 of the 12 columns (about 240 px), where the station names stay readable.
- List and map cards on a narrow card: the title keeps a few letters visible; the refresh button, the radius list and the "locate me" button go to a second line instead of leaving the card.
- Map card: the map attribution is small print again (11 px) instead of the card's text size.
- List and map cards without `entity`: an unavailable Stations sensor is still found (through the entity registry), so the cards say the data is unavailable instead of "Stations sensor not found".
- List card: the header subtitle wraps instead of being cut ("Data unavailable" in Serbian or Polish on a phone).
- List card on a narrow card: a fuel the station does not sell no longer leaves a hole among the fuel tiles.
- List card: the title gives up its room to the refresh button first, and the card takes a usable width (220 px) in a container sized by its content (layout-card, a grid column set to `auto`) instead of shrinking to nothing, while still fitting its half of a two-column grid (layout-card, grid card, horizontal stack) instead of overflowing it.
- Map card: it no longer overflows its half of a two-column grid set to `1fr 1fr` (layout-card, custom grids) on a phone or a narrow dashboard, and it keeps a usable width (280 px) in a container sized by its content even without title or search bar.
- List and map cards: giving the focus back to a station row after a refresh, or to the search field after clearing it, no longer scrolls the page.

### Maintenance
- Screenshots are saved as 256-colour PNGs (about a third of the size), so refreshing them adds much less to the repository.
- The screenshot script only rewrites a screenshot (PNG or GIF) whose pixels changed, comparing every colour channel.

## 1.9.5 (2026-11-01)

### Changes
- Added Italian, Dutch, European Portuguese and Polish translations: configuration and options forms, entity names, the refresh action, and both cards (list and map, with their visual editors). The `language` option offers `it`, `nl`, `pt` and `pl`; pt-BR uses the European Portuguese texts, in the integration (`pt-BR.json`, a copy of `pt.json`) and in the cards (`language: auto`), with Brazilian date and number formats in the cards.

## 1.9.4 (2026-11-01)

### Changes
- Added Serbian (Cyrillic and Latin) translations: configuration and options forms, entity names, the refresh action, and both cards (list and map, with their visual editors). The cards pick `sr-Latn` when Home Assistant is set to Serbian Latin, and the `language` option offers `sr` and `sr-Latn`.
- List and map cards: with `language: auto`, a regional Home Assistant language falls back to its base language (`fr-FR` → French), and an unknown one to English.

## 1.9.3

### Fixes
- List card: stations can be expanded with the keyboard. A station row is now a button: Tab reaches it, Enter or Space expands or collapses it (so the opening hours, services and Directions link can be reached), and it keeps the focus when the list is redrawn.
- Map card: in a dark theme, the zoom, full screen and attribution controls follow the theme's colours instead of staying white, and the popup's close button follows the theme too.
- List and map cards: with "reduce motion" set on the device, the refresh and "locate me" icons no longer spin or pulse (they are dimmed while busy), and the station chevron no longer animates.
- Map card: the search bar lines up with the header, and the halo around the search position follows the theme's primary colour.

### Maintenance
- Lint workflow: ruff and Biome run the versions pinned in `.pre-commit-config.yaml` (ruff 0.17.3, Biome 2.6.3), so the CI and the pre-commit hooks always check with the same linters.

## 1.9.2

### Fixes
- Map card: when a single station is shown, its popup no longer shows the price in green as the best price, like its pin. The best price is only highlighted when several stations are shown, as in the list card.

## 1.9.1

### Fixes
- Map card: the search bar and the full screen button now switch language at once when the `language` option changes in the visual editor, or when Home Assistant's language changes with `language: auto`, instead of after reloading the dashboard. The text being typed in the search bar is kept.

## 1.9.0

### Changes
- List and map cards: new `language` option (Home Assistant's language by default, or English, French, German, Spanish), also in the visual editors.
- Station search: the setup and options forms say that a search shows at most 50 stations, to narrow it when a station is missing; the `carburants_france/search` websocket answer gets a `truncated` flag when its results were cut at that limit.

### Fixes
- List card: opening hours crossing midnight are read on the right day. A station open Friday 22:00 to 02:00 is shown open on Saturday at 01:00, even when closed on Saturdays, and no longer open on Friday at 01:00 when closed on Thursdays.
- List card: the next opening day is abbreviated in the card's language ("Mon", "Mo", "lun.") instead of "mon.".
- Community station names that could not be downloaded at startup now reach the stations and their devices at a later update, without reloading the integration.
- German and Spanish: the refresh action's entry field uses Home Assistant's term ("Konfigurationseintrag", "Entrada de configuración").

### Maintenance
- Screenshots workflow: works on pull requests from forks, Playwright pinned, fails clearly when the apt steps fail three times. After committing refreshed screenshots to a pull request, it re-runs the Lint, Validate and HACS checks on that commit (a push made with the workflow token does not start them).
- Unused translation strings removed from the cards.

## 1.8.0

### Changes
- German and Spanish translations: configuration and options forms, entity names, the refresh action, and both cards (list and map, with their visual editors).

## 1.7.1

### Fixes
- List card: a station whose opening hours cross midnight (e.g. 22:00 to 02:00, or closing at 00:00) is now shown as open during those hours.
- Search: three-digit overseas departments (971 to 976) search the department instead of a town.
- Best price: a station at an unknown distance no longer wins a price tie over a nearby one; the list card's best-price star follows the map card (more than one visible station).
- Brand names: a failed download with nothing cached is retried after 1 hour instead of staying empty for 7 days.
- Cards: a logo that fails to load is drawn as initials right away (list and map markers) instead of being requested again at every refresh; the 60 s refresh no longer redraws an unchanged list, so selected text is kept.

### Maintenance
- New refresh animation GIF in the README; the locate GIF is recorded on the map card.
- Screenshots workflow hardened (retried apt steps, no commits from forks or manual runs); lint fixes.

## 1.7.0
### Changes
- List and map cards: the header icon is now the fuel pump in a round badge tinted with the theme's primary colour, like the other cards.
- List card: the Opening hours and Services titles of an opened station are small uppercase section titles with a leading icon, like the other cards.
- List card: the Directions button, and the one in the map card's station popup, are tinted with the theme's primary colour instead of filled; the active "Locate me" button of the map card is tinted too.
- List card: the header sits 12 px from the card's top edge (was 16 px) and the first station starts 8 px below it (was 18 px).

## 1.6.2

### Fixes
- Map card: leaving the view while the map is in browser full screen no longer brings the card back stretched to the window size with an "Exit full screen" button.

### Maintenance
- New tests for the full screen fix and the dashboard resource; the duplication check runs on Node 22.

## 1.6.1

### Fixes
- Compatible with Home Assistant 2026.8 and later (2026.10 included): devices are looked up with the new device registry API, which gives a device a single config entry, so the "update before 2027.8" repair no longer shows. Home Assistant 2024.12 is still supported.
- A station renamed while the background brand lookup was running keeps its new name.
- Renaming the entry renames its device and the sensors named after it, without a reload.
- On Home Assistant 2024.12 to 2025.3, the card is added to the dashboard resources again, and removed with the last entry.
- Map card: leaving the view while in pseudo full screen (iOS) no longer leaves the card stuck covering the window.

### Maintenance
- Tests on Home Assistant 2026.10 and on the minimum version (2024.12), failing on any deprecated call.

## 1.6.0

### Changes
- Requires Home Assistant 2024.12 or later.
- Station entities and devices now belong to their entry, so a station followed by two entries works in both. Existing entities and devices are migrated automatically at the first start: entity ids, history and devices are kept.
- Stations and fuels removed from the options lose their entities and devices, and a stale station device can be deleted from the UI.
- Entities come from the followed stations: a station missing from the feed at startup keeps its entities (unavailable), and a fuel a station starts selling gets its entities at the next update, without a reload.
- Brand, name and logo updates (startup lookup, renames in the options) apply without reloading the integration.
- The card resource is removed from the dashboards when the last entry is removed.

### Fixes
- Map card: full screen works again after switching views, and the map is released when the card stays hidden.
- Map card: the open station popup stays open across updates, with the new prices; `show_fullscreen` applies without reloading the page; a hidden card no longer sends a pending town search.
- Map card: failed logos fall back to initials without an inline handler, so the card works under a strict CSP. `tile_attribution` is documented as HTML.
- List card: the out of stock footer is hidden when the entity disappears, a refresh error stays in the button tooltip and shows as a toast, and the card size counts the stations shown.
- Card editors no longer redraw the form while you type.
- Options: after an error, the form keeps what you entered.

### Maintenance
- Card tests (`node --test`) with a CI job, and new pytest tests for the migration and the fixes.
- CI hardening: actions pinned by commit SHA, read-only token, Dependabot for actions, duplication check with PR annotations.

## 1.5.2

### Changes
- Card: fuel codes of the small white badges in bold (700) instead of extra bold (800), the weights used by the other ha-* cards.

## 1.5.1

### Changes
- Map card: same compact header as the other ha-* cards (36 px icon, 16 px title, 12 px padding).

### Maintenance
- CHANGELOG headings aligned on the other ha-* repositories.

## 1.5.0

### What's new
- 42 brand logos shipped with the integration (the aaos-carburants pack): Leclerc, Intermarché, Carrefour, U, Auchan, TotalEnergies, Total Access, Esso, Shell, BP, Avia… Found from the brand, then the station name, and used before the Wikidata logo, on the list card, the map markers and in the nearby and town searches. White logos (Roady) get a dark tile.
- The two Total logos built into the card are replaced by those of the pack, served as files: the card is 18 KB lighter.
- Map markers: the logo sits on a tile with small rounded corners instead of a pill, which cut the corners of wide logos (Avia).

### Fixes
- Map card: "Locate me" and the town search are exclusive. Typing a town turns "Locate me" off at the first letter (before, it stayed on until the search answered, and for good under two letters). "Locate me" empties the search field and drops a town search still running.

## 1.4.0

### What's new
- Map card: **Locate me** button in the title. Shows the stations within a radius around you (browser position, else your person, else home), the radius being picked in a list next to the button (5 km by default, `radius` option). The title becomes "Stations within 5 km", the search area and your position are drawn. Click again to go back to the followed stations.
- Map card: **search by town** (or postcode) under the title, with a clear button as in ha-system-monitor-card. The map focuses on the town found, its name goes in the title.
- Nothing is added to the integration: the stations are only shown. Stations already followed keep their name and logo and are marked "Followed station" in their popup.
- New `show_locate`, `show_search` and `radius` options, also in the visual editor.
- New websocket command `carburants_france/search` behind both.

## 1.3.3

### Fixes
- Dark theme: the header icon gets a lighter navy tile with a thin light outline, so it no longer melts into the card background. Follows the theme switch without reloading.

## 1.3.2

### Changes
- Fuel tiles back on two lines when they are wide enough (one or two fuels): the price age sits next to the badge again. Narrow tiles (three fuels and more) keep the age under the price.
- With one or two fuels, the tiles keep a fixed width (150 px) instead of stretching across the card.
- README: screenshots with every fuel (light and dark).
- With four fuels, the tiles go 2 × 2 on a narrow card instead of four squeezed tiles, and back in a row once there is room.

## 1.3.1

### Fixes
- Map markers: compact fuel badge, so the markers keep their previous height and overlap less.
- Map markers without the arrow, centred on the station.

## 1.3.0

### Changes
- Fuel names replaced by badges in the pump colours with their EU identifier: Gazole (B7, yellow), SP95 (E5), SP95-E10 (E10), SP98 (E5) in greens, E85 in blue, GPLc in red. Used in the list card tiles, the map markers and the map popups; the full name stays in the tooltip.
- Price age moved under the price in the fuel tiles, so it no longer collides with the badge.

## 1.2.1

### Maintenance
- Tooling only, no functional change: ruff/Biome/pre-commit, a Lint CI with duplication and dead-code checks, and internal modernizations.

## 1.2.0

### Changes
- More compact layout with the same information, like the other ha-* cards: 12 px card padding, 36 px header icon, 16 px name and 12 px subtitle, 11 px pills, tighter tiles and sections.
- Fuel tiles on two lines instead of three: fuel name and price age on top, price underneath; 36 px logos; 12 px station details.

## 1.1.4

### Changes
- The card picker links both cards to their documentation (`documentationURL`), like the other ha-* cards.

### Maintenance
- README: Home Assistant 2024.11 or later under **Prerequisites**.
- The release is not published when its CHANGELOG section is empty.
- LICENSE held by juju35, like the other ha-* repositories.

## 1.1.3

### Changes
- Card text sizes in px and weights 500/700, like the other ha-* cards, instead of em sizes and 600.
- The light README screenshot is in English, the dark one in French.

### Fixes
- "Refresh failed: …" in English, without the French space before the colon.

### Maintenance
- The older CHANGELOG entries are in English, with the same headings as the other ha-* repositories.

## 1.1.2

### Changes
- README screenshots show the new chevron. Nothing changes for users.

## 1.1.1

### Changes
- Station chevron like the other ha-* cards: pointing right when the station is folded, down when it is unfolded, with a short rotation.

## 1.1.0

### Changes
- Card headers aligned with the other ha-* cards: title 18px, with the number of stations as a subtitle on the list card, and the same padding on the map card.
- Fuel tiles, directions buttons and service pills use the shared radii (10px tiles and buttons, 12px pills); best-price and shortage tints follow the theme colors.
- README in English. Screenshots are now named `card.png` and `card-dark.png`, without the version.

## 1.0.4

### What's new
- README screenshots updated with the new logo. They are now generated by `scripts/screenshots.py`, with fictitious stations and a frozen time.

## 1.0.3

### What's new
- Bigger logo at the top of the cards: 40 px instead of 28, as on the Roborock card.

## 1.0.2

### Fixes
- The card shows the new logo at the top: it kept the old one in 1.0.1.

## 1.0.1

### What's new
- New integration logo: a flat fuel pump with a price curve on its screen.

## 1.0.0

First stable release: it takes over 0.11.1, which it replaces.

### Fixes
- Full screen on a computer: the map went full screen but kept the dashboard's height. In a dashboard the map is nested in several components and the browser didn't report it directly as the full-screen element; it now detects it itself.

## 0.11.0

### What's new
- Map card: **full screen** button, under the zoom buttons (`show_fullscreen` option, on by default). On iPhone, where Safari and the app don't allow an element to go full screen, the map covers the whole page. Escape or the same button closes it; the stations are fitted again on every size change.

## 0.10.0

### What's new
- Map card: new **Home Assistant** background (`map_style: ha`), now the default. It is the background of Home Assistant's native map from 2026.9: OpenStreetMap vector tiles and a light or dark style served by your instance, following the theme live.
- Without WebGL2, or with a Home Assistant version older than 2026.9, the map falls back to OpenStreetMap raster tiles.
- MapLibre GL 6.14.0 and its Leaflet adapter 0.1.4 (Home Assistant's versions) ship with the integration.

## 0.9.5

### Fixes
- A station missing from the community file could be named just "Total": its OpenStreetMap name was only a short form of its TotalEnergies brand. These names (short or long form of the brand, such as "Total", "TotalEnergies", "Leclerc") are ignored in favour of the brand and the town: "TotalEnergies Rennes".

## 0.9.4

### Fixes
- Map card: a marker showed "Out of stock" as soon as the first tracked fuel was, even when another one was available (Relais Rennes Alma: SP98 out of stock, E10 at €1.990). Without a fuel chosen in the editor, each marker now shows the cheapest available fuel, with its name; "Out of stock" only shows when every tracked fuel is out of stock.
- Both cards redraw right after an option changes, without waiting for Home Assistant's next update.

## 0.9.3

### Changes
- Total, TotalEnergies and Total Contact stations show the current TotalEnergies logo, bundled in the card like the Total Access one (no external request).
- README screenshots updated.

## 0.9.2

### Changes
- Sub-brand labels (CONTACT, EXPRESS, MARKET, CITY) removed from logos and markers. The Total Access logo and the brand written in full remain.
- README screenshots updated.

## 0.9.1

### Changes
- Total Access stations show their own logo, bundled in the card (no external request), instead of the TotalEnergies logo with an ACCESS label. The label remains for the other sub-brands (Contact, Express, Market, City).

## 0.9.0

### What's new
- Sub-brands are told apart: TotalEnergies and Total Access share the same logo, so an **ACCESS** label is added under the logo (list card) and next to the name (map card markers). Same for Contact, Express, Market and City (Intermarché Contact, Esso Express, Carrefour Market…).
- List card: the brand is written in full before the address (`show_brand` option, on by default).
- Map card: the brand shows under the name in the station's popup.

## 0.8.2

### What's new
- Map card: the integration icon shows left of the title, as on the list card, and opens the data page on data.economie.gouv.fr (`show_icon` option, on by default).

## 0.8.1

### Fixes
- A fuel could disappear from a station (tiles and entities) when the feed published neither a price nor a shortage, for example right after a shortage ended, before a new price was entered. A fuel that already had entities now stays tracked: it shows **No price** (with "shortage ended … ago" when the feed says so), and its price and availability are unknown until the next published price.
- The raw shortage details of the feed are read, to detect a shortage that just ended (`rupture_end` attribute).

## 0.8.0

### Changes
- AI names removed (Gemini or another `ai_task` entity): the community names file makes them unnecessary. The option and the names obtained by AI are removed from the configuration automatically at startup.
- Name order: custom name, community file, OpenStreetMap, brand and town, address.

## 0.7.1

### Changes
- The community file also becomes the main source of the brand; OpenStreetMap is only a fallback, and still used for the logo.

## 0.7.0

### What's new
- Stations take their official name from the community file `stations_name.json` of the [hass-prixcarburant](https://github.com/Aohzan/hass-prixcarburant) project (about 9,200 stations, updated weekly): for example "Relais les Trois Marches" instead of "Route de Lorient Vezin-le-Coquet". Upper-case names are formatted.
- The file is downloaded at most once a week and cached: without access to GitHub, the cached copy is used.
- Name order: custom name, community file, OpenStreetMap, AI, brand and town, address. AI is no longer asked for stations found in the file.
- The file's brand is used when OpenStreetMap has none.

## 0.6.0

### What's new
- **AI for missing names** option: a Home Assistant AI entity (Google Gemini or another, through `ai_task.generate_data`) is asked for the name of the stations OpenStreetMap doesn't know. Each station is asked once; an uncertain answer is ignored and the automatic name is kept. Turning on Google search on the Gemini entity gives verified names rather than guesses.
- Name order: custom name, then OpenStreetMap, then AI, then brand and town, then address.

## 0.5.1

### What's new
- Options: **Rename stations** to give each station your own name. Left empty, the automatic name is kept.

### Fixes
- The name and brand are looked up in OpenStreetMap within 300 m instead of 120 m: the feed's coordinates are rounded and sometimes placed on the street. Stations still without a name (shown with their address) are looked up again once, at the next startup.

## 0.5.0

### What's new
- Stations have their real name, taken from OpenStreetMap (for example "TotalEnergies Access Rennes Saint-Malo"), on both cards, in the search form and for the devices. When OpenStreetMap has no name, or only "Station-service" or the brand name, the brand and town remain.
- Map card: the station name shows on each marker, above the price (`show_name` option, on by default).
- Stations already set up get their name once, at the next startup. Entity IDs don't change.

## 0.4.3

### Changes
- A click outside a card hides again the out-of-stock stations that had been shown, on the list card as on the map card.
- Folding on an outside click happens once the click is over: it no longer shifts the page under the finger when several cards are stacked.

## 0.4.2

### Changes
- List card: unfolding a station folds the others, and a click outside the card folds everything. A click inside the unfolded details no longer closes them.
- Map card: a station's popup closes on a click outside the map.

## 0.4.1

### Changes
- The **Directions** link becomes a filled button in the theme colours, in a station's details and in the map card's popup.

## 0.4.0

### What's new
- Map card: choice of background (`map_style`), all without an API key: OpenStreetMap (through Home Assistant), OpenStreetMap France, IGN map, IGN aerial photos, OpenTopoMap, CyclOSM, Esri satellite, or your own tiles (`tile_url`, `tile_attribution`).
- The light / dark theme stays separate; aerial photos are never darkened.
- Changing the background in the visual editor updates the map right away, without reloading it.

## 0.3.2

### Fixes
- Map card: wide logos (TotalEnergies, E.Leclerc…) overflowed the markers; they now fit, keeping their proportions.
- The brand's current logo is chosen when Wikidata keeps several (the old "TOTAL" logo showed instead of TotalEnergies). Logos of stations already set up are looked up again once at startup.

## 0.3.1

### Fixes
- Map card: the background showed "API key required", CARTO now requiring a key. It now comes from OpenStreetMap through Home Assistant's built-in tile service (2026.9 and later), like the native map, without a key; directly from OpenStreetMap on older versions. The dark theme darkens the background.
- The map card resizes correctly after being moved in the dashboard.

## 0.3.0

### What's new
- Stations where every tracked fuel is out of stock are hidden on both cards. A **Show out-of-stock stations** button brings them back, and hides them again.
- `hide_out_of_stock_stations` option (on by default) in both cards' visual editor to always show everything.
- A click on the card icon opens the data page on data.economie.gouv.fr.

## 0.2.0

### What's new
- New `custom:carburants-france-map-card` card: the tracked stations on a map, with the brand logo and the price of the chosen fuel on each marker (green for the best price, orange for a shortage), home, and on click every price, opening hours and directions.
- Visual editor for the map card: fuel, height, zoom, light or dark background, home, logos.
- Leaflet ships with the integration: no CDN to load.

### Fixes
- An unexpected error during the station search now shows a message in the form and the full trace in the log, instead of "Unknown error".

## 0.1.0

First public release of the Carburants France integration for Home Assistant, with its Lovelace card.

### What's new
- Fuel prices and availability from the v2 real-time feed of data.economie.gouv.fr, without an API key, in a single request for all stations.
- Setup from the UI: choice of fuels (Diesel, SP95, SP98, E10, E85, LPG), then search for stations around home, by postcode, town, department or ID, with prices and distance shown in the list.
- Several searches in the same form; the selection is kept.
- Options: fuels, tracked stations, adding stations, update interval (15 minutes by default, 5 minimum).
- **Price** sensors (€/L) and **Available** binary sensors per station and fuel, with the type and start date of shortages.
- **Best price** sensor per fuel among the tracked stations.
- Brand and logo of each station found through OpenStreetMap and Wikidata, retried at startup when it failed.
- `carburants_france.refresh` action to force an update.
- `custom:carburants-france-card` card bundled with the integration and added to the dashboard resources automatically: logo, name, address, distance and live opening status (open, closed, 24/7, 24/7 automat), price of each fuel with its age, shortages in orange, best price in green, details on click (opening hours, services, directions), sorting by price, distance, name or configuration order, full visual editor, light and dark themes.
- Installation through HACS (custom repository, Integration category) or by copying `custom_components/carburants_france/`; `carburants_france.zip` is attached to the release.
- French and English.
