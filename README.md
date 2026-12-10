# Bevel Glass Theme for Home Assistant ✨

**Bevel Glass** spojuje tmavou biometrickou/telemetrickou estetiku **Bevel** s paletou **Midnight Cobalt × Royal Violet × Electric Rose** (`#080912` → `#19336B` → `#73327C` → `#EE367D`) a moderní architekturou **Frosted Glass** pro Home Assistant 2026.8+.

Vyber si **Dark** nebo **Light** (případně automatické přepínání), nebo sáhni po **Lite** edici bez real-time rozostření pro starší tablety a Raspberry Pi. Díky podpoře pro **UIX** i **card-mod** a nativním kontraktům pro **Bubble Card**, **Navbar Card** a **Mushroom** zůstává skleněný vzhled jednotný v celém rozhraní Home Assistant.

---

## ✨ Vlastnosti

- **Bevel × Frosted Glass estetika**: Izolovaná skleněná vrstva na `ha-card::before` s jemnými rohovými odlesky (`inset` reflections) a `22px` zaoblením — bez rozbíjení pozice vyskakovacích menu (`fixed`-position menus).
- **6 variant tématu v HACS struktuře**:
  - `Bevel Glass` — automatické přepínání Light / Dark (Full s blur efektem)
  - `Bevel Glass Dark` — podpisová tmavá varianta se soumrakovým pozadím
  - `Bevel Glass Light` — světlá denní varianta s mlžným přechodem
  - `Bevel Glass Lite`, `Bevel Glass Dark Lite`, `Bevel Glass Light Lite` — rychlé no-blur edice se zachovanými skleněnými hranami a čitelnými neprůhlednými dialogy
- **Home Assistant 2026.8+ Ready**: Plná sada tokenů (`ha-color-primary-05..95`, `ha-color-form-*`, `ha-border-radius-*`, `ha-switch-*`, `ha-bottom-sheet-*`, `wa-drawer`) a validované `modes:` deklarace.
- **Podpora dvou styling enginů**: Funguje s [`UIX`](https://github.com/Lint-Free-Technology/uix) i [`card-mod`](https://github.com/thomasloven/lovelace-card-mod).
- **Čisté statické CSS bez Jinja šablon**: Nulová zátěž backendu, žádné template subscriptions.
- **Nativní kontrakty pro HACS karty**: Bubble Card, Navbar Card, Mushroom, stack-in-card, room-summary-card, Hue-Like Light Card, Slider Button Card a Simple Swipe Card.

---

## 🚀 Rychlá instalace

### Krok 1: Styling engine (volitelné, ale doporučené pro sidebar a HACS karty)
Samotné skleněné karty (`backdrop-filter: blur`), vložená tapeta na pozadí, odznaky i odlesky hran fungují **přímo nativně v Home Assistantu i bez doplňků**.

Pro plný skleněný postranní panel (sidebar/drawer), opravu pozice vyskakovacích menu a podporu karet **Bubble Card / Navbar Card / Mushroom** nainstaluj přes HACS **právě jeden** engine:
- **[UIX](https://github.com/Lint-Free-Technology/uix)** (doporučený nástupce `card-mod` — plně podporuje `uix-theme` i `card-mod-*` klíče), nebo
- **[card-mod](https://github.com/thomasloven/lovelace-card-mod)**.

> ⚠️ Neinstaluj oba enginy současně. Aby skleněný vzhled fungoval i v Nastavení a postranním panelu, načti vybraný engine jako **frontend modul** (`extra_module_url` v `configuration.yaml`).

### Krok 2: Instalace tématu
- **Přes HACS (vlastní repozitář)**: Přidej tento repozitář jako vlastní repozitář kategorie **Theme** a nainstaluj.
- **Ručně**: Zkopíruj **všechny** `.yaml` soubory ze složky `themes/` do `/config/themes/` (důležité: pokud používáš kombinovaný `Bevel Glass.yaml`, potřebuje mít vedle sebe i `Bevel Glass Dark.yaml` a `Bevel Glass Light.yaml`) a v `configuration.yaml` povol:
  ```yaml
  frontend:
    themes: !include_dir_merge_named themes
  ```
- **Tapeta na pozadí**: HD WebP tapeta je **přímo vložená v YAML tématu** (funguje ihned bez kopírování do `/config/www/`). Plná 4K verze je navíc přiložená v `themes/bevel-glass-dark-background.jpg`, pokud bys ji chtěl hostovat lokálně.

### Krok 3: Aktivace
1. Restartuj Home Assistant (nebo zavolej `frontend.reload_themes`).
2. V profilu (vlevo dole) vyber **`Bevel Glass`** (automaticky Light/Dark), **`Bevel Glass Dark`** nebo **`Bevel Glass Lite`**.

---

## 📝 Čistě textové Markdown karty bez skla

Pro průhlednou hlavičku nebo čistý text bez rámečku stačí kartě přidat třídu `text-only` (případně `bevel-transparent`):

```yaml
type: markdown
content: "# Dobrý večer!"
card_mod:
  class: text-only
```

Pro plovoucí skleněnou pilulku (např. spodní vyhledávací/Assist lišta) použij třídu `bevel-pill`:

```yaml
card_mod:
  class: bevel-pill
```

---

## 🧩 Kompatibilita s HACS kartami

| Karta / integrace | Chování tématu |
| --- | --- |
| **Bubble Card** | Používá oficiální proměnné (`--bubble-*`). Blur sedí na `.bubble-container::before`, takže vyskakovací seznamy fungují bez ořezu a nevzniká dvojitý rámeček. |
| **Navbar Card** | Průhledné sklo s `blur(22px)`, `22px` zaoblením a levandulovým akcentem — ideální pro plovoucí boční lištu ze screenshotu. |
| **Mushroom** | `mushroom-title-card` a `mushroom-chips-card` zůstávají bez pozadí. `mushroom-template-card` ponechává `::before` / `::after` volné pro vlastní efekty. |
| **stack-in-card** | Respektuje `background: transparent` u vnořených karet bez odstranění explicitního `keep.background`. |
| **room-summary-card** | Dědí sdílené tokeny `--ha-card-glass-tint`, `--ha-card-backdrop-filter` a `--ha-card-glass-inset-shadow`. |
| **Hue-Like Light Card** | Průhledný povrch s automatickým kontrastem textu podle zvoleného režimu. |
| **Slider Button / Simple Swipe** | Používají paletu tématu (pro rozostřené karty v Simple Swipe zapni `enable_backdrop_filter: true`). |

---

## 🛠️ Vývoj a validace témat

Zdrojem pravdy jsou dva kombinované soubory:
- `themes/Bevel Glass.yaml`
- `themes/Bevel Glass Lite.yaml`

Po každé úpravě vygeneruj 4 single-mode soubory a spusť validaci:

```bash
python scripts/sync_themes.py
python scripts/validate_themes.py
```

Pro rychlý vizuální náhled všech 4 edic v prohlížeči otevři [preview.html](preview.html). Ukázkový Sections dashboard najdeš v [dashboard/bevel_dashboard_example.yaml](dashboard/bevel_dashboard_example.yaml).
