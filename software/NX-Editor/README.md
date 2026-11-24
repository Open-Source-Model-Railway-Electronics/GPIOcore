# NX-editor

Een webpagina om een sporenplan te tekenen voor een NX-schakeltableau (start- en stopknop).
De editor berekent zelf de rijwegen tussen de knoppen, laat ze in een simulatie zien en schrijft
ze via USB naar het board.

## Gebruik

1. Open `index.html` in **Chrome of Edge**. Tekenen en simuleren werken gewoon met een dubbelklik
   op het bestand. Web Serial (USB) vraagt een "veilige" pagina: Chrome rekent lokale bestanden
   daar normaal onder, maar is dat bij jou niet zo, gebruik dan een lokale server
   (`python -m http.server` in deze map, dan `http://localhost:8000`) of zet de map online
   (bijv. GitHub Pages). Firefox en Safari kunnen geen USB-poort openen.
2. **Tekenen**: kies links een onderdeel en klik of sleep in het raster.
   - Rechtermuisknop of `R` draait 45°, `Shift+R` terug, `Delete` verwijdert.
   - Met *Selecteer* klik je een vak aan en wijzig je rechts het adres of het knopnummer.
   - Nieuwe wissels en knoppen krijgen automatisch het eerstvolgende vrije nummer.
3. **Routes** worden na elke wijziging automatisch berekend. Rechts staat de lijst:
   - muis boven een route = route blauw in het plan;
   - ▶ = route in de simulatie stellen, ✎ = met de hand aanpassen, ✕ = verbergen/verwijderen;
   - *+ Nieuwe route* maakt een handmatige route, ook voor één knop (stopknop "geen").
   - Tijdens het bewerken klik je in het plan op wissels: 0 → 1 → weg.
4. **Simuleren**: klik een knop (blijft geel vastgehouden), daarna een tweede knop. De route wordt
   gesteld en kort groen getoond. Dezelfde knop nog een keer = enkele-knop-route. Klik op een
   wissel om hem met de hand om te zetten. `Esc` laat een knop los.
5. **Opslaan / Openen**: het plan als JSON-bestand. De editor bewaart het laatste plan ook zelf in
   de browser (localStorage).
6. **Board**: *Verbind USB* kiest de COM-poort; *Test-board* is een nagebootst board in de browser
   om zonder hardware te testen. Daarna *Schrijf naar board* of *Lees van board*.
   Het logboek toont alle bytes die over de lijn gaan.

Op de pc hoeft niets geïnstalleerd te worden behalve Chrome/Edge en, als Windows hem niet zelf
vindt, de CH340-driver van WCH.

## Regels voor routes

- Een route loopt van knop naar knop en gaat **nooit door een andere knop**. Langere rijwegen
  maak je door twee routes achter elkaar te zetten.
- Zijn er meerdere wegen tussen twee knoppen, dan kiest de editor de kortste (minste vakken).
- A → B en B → A zijn twee aparte routes (straks belangrijk voor seinbeelden).
- Maximaal 20 wissels per route; een Engelse wissel telt als 2 (twee adressen).
- Adressen 1–255 (de adressen van de board link en de IOcore-decoders), knoppen 1–64
  (een matrix van 8 × 8: knop = rij × 8 + kolom + 1).
- Maximaal 496 routes; het board meldt bij het verbinden hoeveel er passen.
- Handmatige routes winnen van automatische routes met dezelfde knoppen en blijven bewaard als
  het plan verandert. Een verborgen automatische route komt terug via *herstellen*.

## Bestanden

| Bestand | Inhoud |
|---|---|
| `index.html` | pagina-opbouw en CSS |
| `js/model.js` | richtingen, onderdeeltypen, plan-functies, JSON in/uit voor het plan |
| `js/protocol.js` | frame- en route-codering volgens het protocol van de NX-Controller |
| `js/routes.js` | zoeken van routes (breadth-first search), route-hulpfuncties |
| `js/render.js` | tekenen op het canvas |
| `js/serial.js` | Web Serial-poort, nagebootst NX-Controller-board (`MockLink`), protocol-client |
| `js/example.js` | ingebouwd voorbeeldplan (zelfde inhoud als `examples/voorbeeld.json`) |
| `js/app.js` | gebruikersinterface: tekenen, simulatie, routelijst, bestanden, board |
| `tests.html` + `js/tests.js` | automatische tests; open `tests.html` in de browser |
| `PROTOCOL.md` | verwijst naar `../NX-Controller/PROTOCOL.md`, het contract met de firmware |

Gewone `<script>`-bestanden, geen bouwstap, geen externe bibliotheken. Alles hangt aan het
globale object `NX`; de UI-state is in de console bereikbaar als `NXApp.st`.

## Datamodel

**Richtingen**: 0 = N, 1 = NO, 2 = O, 3 = ZO, 4 = Z, 5 = ZW, 6 = W, 7 = NW (y loopt omlaag).
Een vak heeft 8 aansluitpunten: 4 zijkanten en 4 hoeken. Diagonale sporen lopen van hoek tot hoek.

**Onderdelen** (`NX.TILE_TYPES`, in draaiing 0): een onderdeel is een lijst *paden* tussen twee
aansluitpunten. Een pad heeft een `set` met de wisselstand die het nodig heeft
(`s1` = `addr1`, `s2` = `addr2`). Draaiing `rot` (0–7) telt `rot` op bij elk aansluitpunt (45° per stap).

| Type | Paden in draaiing 0 |
|---|---|
| straight | W–O |
| curve | W–NO (45°) |
| curve90 | W–N |
| end | alleen aansluiting W (stootjuk) |
| button | W–O, met knopnummer |
| turnoutL | W–O (s1=0), W–NO (s1=1) |
| turnoutR | W–O (s1=0), W–ZO (s1=1) |
| cross45 | W–O en ZW–NO |
| cross90 | W–O en Z–N |
| dslip | W–O (0,0), ZW–NO (1,1), W–NO (0,1), ZW–O (1,0) |

Engelse wissel: `addr1` = linkerkant (0 = W-been, 1 = ZW-been), `addr2` = rechterkant
(0 = O-been, 1 = NO-been). Klopt dat niet met de aandrijving, dan pas je dat aan in de decoder.

**Routes zoeken** (`NX.findPath`): breadth-first search vanuit een knop door beide uiteinden.
Een stap is (vak, ingang, uitgang). Een knop met een ander nummer stopt de zoektocht. Een pad
dat hetzelfde vak opnieuw gebruikt met een andere wisselstand wordt overgeslagen.

## JSON-bestand

```json
{
  "format": "nx-editor", "version": 1,
  "grid": { "w": 18, "h": 10 },
  "tiles": [ { "x": 4, "y": 3, "type": "turnoutR", "rot": 0, "addr1": 1 } ],
  "routes": [ { "k1": 3, "k2": 255, "auto": false,
                "entries": [ { "addr": 1, "value": 0, "signal": false } ] } ],
  "suppressed": [ "1>3" ]
}
```

Bij openen worden alleen de handmatige routes (`auto: false`) overgenomen; de automatische worden
opnieuw berekend. `suppressed` bevat verborgen automatische routes als `"k1>k2"`.

## Nog te doen

- **Seinen**: tekenen (max. 4 lampen A–D), per route handmatig een aspect (0–255) kiezen.
  Protocol en datamodel houden hier al rekening mee (`signal`-bit in de entry).
- Firmware: `software/NX-Controller` (protocol: `../NX-Controller/PROTOCOL.md`).
