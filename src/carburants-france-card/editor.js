// ── carburants-france-card-editor ─────────────────────────────────────────────
import { CARBURANTS_CARD_VERSION, pickerDefine } from "./card-picker.js";
import { CARBURANTS_DEFAULTS, CARBURANTS_MINI_DEFAULTS, carbLang, carbLanguageOptions, carbSetSchema } from "./i18n-helpers.js";
import { carbIllustrationThemes } from "./illustrated-header.js";
import { CarburantsFranceCard, carbVehicle } from "./card.js";
import { cbCarOf, cbPickers, cbWithCar } from "./car-picker.js";
import { CarburantsI18n } from "./i18n/strings.js";

// The car of the illustrated header, after the form (the map card's editor too).
export function carbEditorCars(editor) {
  var c = editor._config;
  var lang = carbLang(editor._hass, c?.language);
  var cars = c.illustration === false ? [] : [{ value: cbCarOf(c), write: (value) => cbWithCar(c, value) }];
  cbPickers(editor, cars, (k) => CarburantsI18n[lang].editor[k] || k, lang);
}

export class CarburantsFranceCardEditor extends HTMLElement {
  // The mini card's editor adds its fuel and detail button options.
  static get mini() {
    return false;
  }

  _defaults() {
    return Object.assign({}, CARBURANTS_DEFAULTS, this.constructor.mini ? CARBURANTS_MINI_DEFAULTS : {});
  }

  setConfig(config) {
    if (JSON.stringify(this._config?.vehicles) !== JSON.stringify(config.vehicles)) this._drafts = null;
    this._config = Object.assign({}, config);
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._form) {
      this._form.hass = hass;
      this._setSchema();
      this._renderVehicles();
    } else {
      this._render();
    }
  }

  // A new schema array re-renders ha-form: only when it changes, not on every hass update.
  // Read at each render: the labels follow the `language` option picked in this editor.
  _setSchema() {
    carbSetSchema(this._form, this._schema(), (field) => CarburantsI18n[carbLang(this._hass, this._config?.language)].editor[field.name] || field.name);
    carbEditorCars(this);
  }

  _fuelOptions() {
    var entity = this._config.entity || CarburantsFranceCard._findEntity(this._hass);
    var st = entity && this._hass.states[entity];
    var fuels = (st?.attributes.fuels) || [];
    return fuels.map((f) => ({ value: f.key, label: f.name }));
  }

  _schema() {
    var t = CarburantsI18n[carbLang(this._hass, this._config?.language)];
    var fuels = this._fuelOptions();
    var sorts = ['price', 'distance', 'name', 'config'].map((k) => ({ value: k, label: t.sort_options[k] }));
    return [
      { name: 'entity', selector: { entity: { domain: 'sensor', integration: 'carburants_france' } } },
      { name: 'title', selector: { text: {} } },
      { name: 'language', selector: { select: { mode: 'dropdown', options: carbLanguageOptions(t.editor.language_auto) } } },
      ...(this.constructor.mini ? [{ name: 'fuel', selector: { select: { mode: 'dropdown', options: fuels } } }] : []),
      // Chips to drag: their order is the one of the fuels on the card.
      { name: 'fuels', selector: { select: { multiple: true, reorder: true, mode: 'dropdown', options: fuels } } },
      {
        type: 'grid',
        name: '',
        schema: [
          { name: 'sort', selector: { select: { mode: 'dropdown', options: sorts } } },
          { name: 'sort_fuel', selector: { select: { mode: 'dropdown', options: fuels } } },
        ],
      },
      { name: 'max_stations', selector: { number: { min: 0, max: 50, mode: 'box' } } },
      {
        type: 'grid',
        name: '',
        schema: [
          { name: 'illustration', selector: { boolean: {} } },
          { name: 'animations', selector: { boolean: {} } },
          { name: 'illustration_theme', selector: { select: { mode: 'dropdown', options: carbIllustrationThemes(t.editor) } } },
        ],
      },
      {
        type: 'grid',
        name: '',
        schema: [
          { name: 'show_title', selector: { boolean: {} } },
          { name: 'show_subtitle', selector: { boolean: {} } },
          { name: 'show_icon', selector: { boolean: {} } },
          { name: 'show_logo', selector: { boolean: {} } },
          { name: 'show_brand', selector: { boolean: {} } },
          { name: 'show_address', selector: { boolean: {} } },
          { name: 'show_distance', selector: { boolean: {} } },
          { name: 'show_hours', selector: { boolean: {} } },
          { name: 'show_updated', selector: { boolean: {} } },
          { name: 'show_out_of_stock', selector: { boolean: {} } },
          { name: 'highlight_best', selector: { boolean: {} } },
          { name: 'show_refresh', selector: { boolean: {} } },
          { name: 'hide_out_of_stock_stations', selector: { boolean: {} } },
          ...(this.constructor.mini ? [{ name: 'zoom', selector: { boolean: {} } }] : []),
        ],
      },
    ];
  }

  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement('ha-form');
      this._form.addEventListener('value-changed', this._valueChanged.bind(this));
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._setSchema();
    // Show the defaults as set, so the toggles match what the card does.
    this._form.data = Object.assign(this._defaults(), this._config);
    this._renderVehicles();
  }

  _saveVehicles(drafts) {
    // Preserve the last saved value while a required field is being edited.
    // Other vehicles can still be saved or removed independently.
    this._drafts = drafts;
    var rows = drafts.map(d => d.saved).filter(Boolean);
    if (JSON.stringify(rows) === JSON.stringify(this._config.vehicles || [])) {
      this._renderVehicles();
      return;
    }
    var config = { ...this._config };
    if (rows.length) config.vehicles = rows;
    else delete config.vehicles;
    this._valueChanged({ detail: { value: config } });
    this._render();
  }

  _renderVehicles() {
    if (this.constructor.mini) return;
    if (!this._drafts) {
      var configured = Array.isArray(this._config.vehicles) ? this._config.vehicles : [];
      this._drafts = configured.map(row => ({ data: carbVehicle(row) || row || {}, saved: row }));
    }
    var rows = this._drafts;
    var lang = carbLang(this._hass, this._config.language);
    var fuels = this._fuelOptions();
    var labels = CarburantsI18n[lang].vehicle;
    var key = JSON.stringify([labels, fuels, rows.length]);
    if (this._vehicleKey !== key) {
      this._vehicleKey = key;
      if (!this._garage) {
        this._garage = document.createElement('section');
        this.prepend(this._garage);
      }
      var heading = document.createElement('h3');
      heading.textContent = labels.title;
      this._garage.replaceChildren(heading);
      var button = (text, action) => {
        var b = document.createElement('ha-button');
        b.setAttribute('appearance', 'plain');
        b.textContent = text;
        b.onclick = action;
        this._garage.appendChild(b);
      };
      this._vehicleForms = rows.map((row, i) => {
        var form = document.createElement('ha-form');
        form.computeLabel = field => labels[field.name];
        form.schema = [
          { name: 'name', required: true, selector: { text: {} } },
          { name: 'fuel', selector: { select: { mode: 'dropdown', options: fuels } } },
          { name: 'capacity', required: true, selector: { number: { min: 0.1, step: 0.1, mode: 'box', unit_of_measurement: 'L' } } },
          { name: 'level_entity', selector: { entity: { domain: 'sensor' } } },
        ];
        form.addEventListener('value-changed', ev => {
          ev.stopPropagation();
          var next = this._drafts.slice();
          var data = ev.detail.value;
          next[i] = { data, saved: carbVehicle(data) || next[i].saved };
          this._saveVehicles(next);
        });
        this._garage.appendChild(form);
        form.warning = document.createElement('ha-alert');
        form.warning.setAttribute('alert-type', 'warning');
        this._garage.appendChild(form.warning);
        button(labels.remove, () => this._saveVehicles(this._drafts.filter((_, n) => n !== i)));
        return form;
      });
      button(labels.add, () => this._saveVehicles([...this._drafts, { data: {} }]));
    }
    this._vehicleForms.forEach((form, i) => {
      form.hass = this._hass;
      var v = carbVehicle(rows[i].data);
      form.data = rows[i].data;
      var missing = v?.fuel && fuels.length && !fuels.some(f => f.value === v.fuel);
      form.warning.hidden = !!v && !missing;
      form.warning.textContent = missing ? labels.missing : labels.incomplete;
    });
  }

  _valueChanged(ev) {
    var value = Object.assign({}, ev.detail.value);
    // Keep the YAML short: drop options left at their default.
    var defaults = this._defaults();
    Object.keys(defaults).forEach((key) => {
      if (value[key] === defaults[key]) delete value[key];
    });
    ['title', 'entity', 'sort_fuel', 'fuel'].forEach((key) => { if (!value[key]) delete value[key]; });
    if (Array.isArray(value.fuels) && !value.fuels.length) delete value.fuels;
    var rebuild = value.entity !== this._config.entity || value.language !== this._config.language;
    this._config = value;
    if (rebuild) this._render();
    this.dispatchEvent(new CustomEvent('config-changed', { detail: { config: value }, bubbles: true, composed: true }));
  }
}

if (!customElements.get('carburants-france-card-editor')) {
  pickerDefine('carburants-france-card-editor', CarburantsFranceCardEditor);
}

if (!customElements.get('carburants-france-card')) {
  pickerDefine('carburants-france-card', CarburantsFranceCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: 'carburants-france-card',
    name: 'Carburants France',
    description: 'Fuel prices and availability of the followed stations, with brand logos.',
    preview: true,
    documentationURL: 'https://github.com/juju35/ha-carburants-france',
  });
  console.info(`%c CARBURANTS-FRANCE-CARD %c v${CARBURANTS_CARD_VERSION} `, 'color:#fff;background:#0e7c66;font-weight:700', 'color:#0e7c66;background:#fff');
}
