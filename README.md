# Bevel Glass Theme Collection for Home Assistant ✨

Kolekce **5 automatických (Light / Dark) skleněných témat** pro Home Assistant 2026.8+ inspirovaná **Bevel**, **Apple VisionOS** a **macOS Monterey / Sonoma** estetikou, postavená na čisté architektuře `Frosted Glass` s jemnými minimalistickými mikro-animacemi, vyladěná pro desktop i mobilní aplikaci (iOS / Android) a s podporou pro **UIX** i **card-mod**.

Žádné Lite verze ani oddělené Light/Dark soubory — každé téma je **jeden samostatný YAML soubor**, který automaticky přepíná mezi světlým a tmavým režimem a má přímo v sobě vestavěnou jemně rozmazanou HD WebP tapetu.

---

## 🎨 Zahrnutá témata (5 automatických variant)

| Téma | Soubor | Styl & barevná paleta |
| --- | --- | --- |
| **Bevel Glass** | `themes/Bevel Glass.yaml` | **Midnight Rose & Cobalt** — tmavé kouřové sklo (`rgba(42, 40, 50, 0.72)`), elektrická růžová `#EE367D` a královská fialová `#8A6CF5` nad růžovo-modrými vlnami. |
| **Bevel Glass Amethyst** | `themes/Bevel Glass Amethyst.yaml` | **Ultraviolet Canyon** — VisionOS sametové ametystové sklo (`rgba(34, 24, 56, 0.70)`), zářivá orchidej `#B87DFF` a fialový kaňon (v Light režimu pastelová ranní levandule). |
| **Bevel Glass Canyon** | `themes/Bevel Glass Canyon.yaml` | **Sunset Coral & Nordic Mist** — v Light režimu originální korálově-mlžný kaňon s jasným perleťovým sklem a akcentem `#E54E32`, v Dark režimu soumrakový sopečný kaňon s žhavým korálem `#FF6B4A`. |
| **Bevel Glass Coast** | `themes/Bevel Glass Coast.yaml` | **Emerald Hills & Azure Coast** — v Light režimu jasné azurové pobřeží a smaragdové kopce (`#1A76E0` / `#349E38`), v Dark režimu měsíční noční pobřeží s hlubokým modrozeleným sklem (`#3EA6FF` / `#76DA56`). |
| **Bevel Glass Aurora** | `themes/Bevel Glass Aurora.yaml` | **Nordic Emerald-Teal & Fjord Canyon** — hluboký smaragdově-fjordový kaňon se sklem (`rgba(14, 34, 42, 0.72)`), čitelným smaragdovým akcentem `#0E8270` pro tlačítka/štítky a zářivou polární mátou `#3CE2C2` pro ikony a odkazy (v Light režimu ledovcová máta `#0B8470`). |

### 🖼️ Ukázka pozadí témat

| Bevel Glass (Dark) | Bevel Glass Amethyst (Dark) |
| :---: | :---: |
| ![Bevel Glass](themes/bevel-glass-dark-background.jpg) | ![Bevel Glass Amethyst](themes/bevel-glass-amethyst-background.jpg) |
| **Bevel Glass Canyon (Light)** | **Bevel Glass Coast (Light)** |
| ![Bevel Glass Canyon](themes/bevel-glass-canyon-background.jpg) | ![Bevel Glass Coast](themes/bevel-glass-coast-background.jpg) |
| **Bevel Glass Aurora (Dark)** | **Bevel Glass Aurora (Light)** |
| ![Bevel Glass Aurora](themes/bevel-glass-aurora-background.jpg) | ![Bevel Glass Aurora Light](themes/bevel-glass-aurora-light-background.jpg) |

---

## ✨ Vlastnosti

- **Profesionální GPU-akcelerované VisionOS animace (čisté CSS, 60/120fps)**:
  - **Všechny animace používají výhradně GPU kompozitor (`transform3d` & `opacity`)** — nulové překreslování `backdrop-filter` ani stínů, žádné poskakování při skrolování.
  - **VisionOS optický odlesk skla & podsvícení aktivních dlaždic**: na desktopu se při najetí myší po horní hraně skla plynule rozsvítí jemný optický odlesk (`ha-card::after`), karta se pružně nadzvedne (`-2px`) a aktivní dlaždice (`ha-card.active`) zevnitř jemně probarví skutečnou barvou entity (`--tile-color`).
  - **Fyzikální doménové animace ikon** (plynulé na PC i mobilu): světla klidně dýchají, ventilátory se plynule otáčejí, topení lehce stoupá, chlazení krystalicky kolísá, aktivní senzory vysílají dvojitý radarový puls, přehrávač jemně pulzuje v rytmu, vysavač lehce přejíždí, odemčený zámek diskrétně upozorní nakloněním a ikona počasí se plynule vznáší.
  - **Plynulost na telefonech**: samotné karty a odznaky zůstávají na dotykových displejích (`max-width: 768px`, `pointer: coarse`) bez animací polohy (žádné skákání při skrolování), zatímco lehké GPU animace ikon běží plynule. Plně respektuje `prefers-reduced-motion: reduce`.

- **Optimalizace pro telefon (iOS & Android Companion App) & stabilní postranní panel**:
  - **Opravené pozadí postranního panelu (PC i mobil)**: na PC je tapeta ukotvena na statickém kontejneru `.layout` (při otevírání, zavírání či sbalování menu se neroztahuje ani neposkakuje); na mobilu a úzkých oknech se vysouvací panel (`wa-drawer`) vykresluje jako čisté matné sklo přímo nad obsahem bez zdvojené tapety.
  - Harmonické zaoblení karet `18px` na telefonech, kompaktnější rozestupy mřížky (`10px`), čistá horní šipka záložek bez tmavého čtverce, lehčí blur (`16px`) a mode-aware mobilní stíny, plynule posuvná hodinová předpověď počasí a kompaktnější popisky v Glance kartě.

- **Ostré Full HD tapety a čisté podstránky**:
  - Každý YAML soubor obsahuje přímo vloženou ostrou **Full HD (`1920×1080`) WebP** tapetu s vyhlazením JPEG artefaktů (bez rozmazané mazanice a bez nutnosti kopírovat soubory do `/config/www/`).
  - Podstránky nastavení (`Aplikace`, `Zařízení`, `Automatizace`, `Historie`…) mají ztmavené kouřové pozadí (`--bevel-glass-subpage-scrim`) pro perfektní čitelnost, zatímco hlavní dashboard si ponechává plnou živou tapetu.
  - Horní lišta, vyhledávací lišta (`--ha-panel-toolbar-background`) i boční panel jsou barevně sjednocené bez rušivého přechodu.
- **Automatický Light / Dark režim**: Jedno téma se samo přizpůsobí nastavení profilu / systému.
- **Podpora UIX & card-mod**: Každé téma definuje `card-mod-theme` i `uix-theme` samo na sebe, přesouvá blur na `ha-card::before` (oprava pozice `fixed` dropdownů), styluje sidebar/drawer i odznaky a drží čisté statické CSS bez Jinja šablon.
- **Nativní kontrakty pro HACS karty**: Bubble Card, Navbar Card, Mushroom, stack-in-card, room-summary-card, Hue-Like Light Card, Slider Button Card a Simple Swipe Card.
- **Home Assistant 2026.8+ Ready**: Plné škály `ha-color-primary-05..95`, `ha-color-form-*`, `ha-border-radius-*`, `ha-switch-*`, `ha-bottom-sheet-*` i `wa-drawer`.

---

## 🚀 Rychlá instalace

### 1. Instalace témat
- **Přes HACS (vlastní repozitář)**: Přidej tento repozitář jako vlastní repozitář kategorie **Theme** a nainstaluj.
- **Ručně**: Zkopíruj všech 5 `.yaml` souborů ze složky `themes/` do `/config/themes/` a v `configuration.yaml` povol:
  ```yaml
  frontend:
    themes: !include_dir_merge_named themes
  ```

### 2. Volitelné: UIX nebo card-mod (pro skleněný sidebar & HACS karty)
Samotné rozmazané karty, odznaky i tapeta fungují nativně. Pro průhledný skleněný sidebar, opravy `fixed` menu a plnou podporu Bubble Card / Navbar Card nainstaluj přes HACS **právě jeden** engine (jako frontend modul `extra_module_url`):
- **[UIX](https://github.com/Lint-Free-Technology/uix)**, nebo
- **[card-mod](https://github.com/thomasloven/lovelace-card-mod)**.

### 3. Aktivace
1. Zavolej **Nástroje pro vývojáře → YAML → Témata** (`frontend.reload_themes`) a dej v prohlížeči `Ctrl+F5`.
2. Ve svém profilu (vlevo dole) vyber **`Bevel Glass`**, **`Bevel Glass Amethyst`**, **`Bevel Glass Canyon`**, **`Bevel Glass Coast`** nebo **`Bevel Glass Aurora`** a režim nech na **Auto** (nebo vyber Dark / Light).

---

## 📝 Užitečné třídy pro `card_mod`

- **Čistý text bez skla** (např. hlavička v Markdown kartě): `card_mod: { class: text-only }`
- **Plovoucí skleněná pilulka**: `card_mod: { class: bevel-pill }`

---

## 🛠️ Validace a náhled

```bash
python scripts/validate_themes.py
```

Pro okamžité srovnání všech 5 témat v Dark i Light režimu (pro Desktop i Mobil) otevři [preview.html](preview.html). Ukázkový Sections dashboard najdeš v [dashboard/bevel_dashboard_example.yaml](dashboard/bevel_dashboard_example.yaml).
