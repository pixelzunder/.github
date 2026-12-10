# Agent Guide — pixelzunder/.github

> Onboarding für einen Teammate mit Amnesie. Targeted context, nicht eine Wand aus Text.

## Zweck (1 Satz)
Öffentliches Org-Profil von Pixelzunder auf GitHub: `profile/README.md` plus self-contained, animierte SVGs in `assets/`.

## Stack & Baseline
**Stack-Cluster:** YAML+Bash (hier: ein Python-Generator ohne Abhängigkeiten).
Standard-Regeln: siehe `pixelzunder-doc/github/agents-baseline.md`.

## Repo-spezifische Commands
```bash
python3 -I scripts/build.py     # assets/*-{light,dark}.svg + variants/README-1..4.md
python3 -I scripts/preview.py   # preview/index.html (Galerie, nicht committet)
```

## Repo-spezifische Konventionen
- SVGs werden nur generiert, nie von Hand editiert. Jede Änderung läuft über `scripts/build.py`.
- SVGs müssen self-contained sein (GitHub lädt sie über den camo-Proxy in einem `<img>`): keine Web-Fonts, keine externen Bilder, kein JS. `prefers-reduced-motion` wird respektiert.
- Brand: Zunder-Rot `#e6312f`, wird nie umgefärbt. Anthrazit `#2a2a2a`, Hell `#f5f5f5`, Inter. Das Logo kommt aus `brand/logo.svg` (pixelzunder.de).
- Copy: Deutsch, „du“, eine englische Zeile. Nicht verwenden: „Manufaktur“, „ex-AWS“, Logo-Wände früherer Arbeitgeber. Die Kennzahlen 4.000 (MHP-Riesen-Spiel) und 16.000 (3x3 Marktplatz Open) nicht vermischen.
- Dieses Repo ist die einzige **public**-Ausnahme vom Ruleset `pxz-repo-hygiene`. Hier liegen keine Kundendaten und keine internen Pfade.

## Was du anfassen darfst — Repo-spezifisch
- ✅ `scripts/`, `profile/README.md`, `assets/` (nur über den Generator)
- ❌ Repo-Visibility und Ruleset-Ausnahmen nur mit Carstens OK

## Wenn du blockierst
README → `agents-baseline.md` → `pixelzunder-doc/` → Mensch fragen.
