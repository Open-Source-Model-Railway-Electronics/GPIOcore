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
2. **Tekenen**: er is geen "geladen gereedschap" meer; je overschrijft nooit per ongeluk iets.
   - **Slepen** uit de lijst links naar het raster zet een onderdeel neer. **Klikken** in de lijst
     neemt het mee: klik in het raster om het neer te zetten, Shift+klik om er nog een te zetten.
   - Tijdens het slepen of meenemen draai je met **← →**, **R** of het muiswiel: één onderdeel 45°,
     een groep (selectie of geplakt blok) 90° als geheel, zodat alles op elkaar blijft aansluiten.
     De lijst links draait niet mee.
   - **Klik** een onderdeel om het te kiezen (rechts de eigenschappen), **sleep** het om het te
     verplaatsen (groen = vrij, rood = bezet). **Ctrl+klik** zet er meer bij.
   - **Slepen over leeg raster** kiest een blok. Klik daarna een onderdeel in de lijst om de lege
     vakken te vullen (Shift+klik: alles overschrijven).
   - **Shift+klik** trekt recht spoor vanaf het vorige stuk: horizontaal, verticaal of 45° schuin.
   - **Ctrl+C / X / V**: kopiëren, knippen, plakken (het geplakte blok hangt aan de muis; wissels,
     seinen en knoppen krijgen nieuwe nummers). **Ctrl+A**: alles. **Delete**: weg.
     **Pijltjes**: de selectie één vak verschuiven. **R / Shift+R / rechtermuisknop**: draaien
     (één onderdeel 45°, een selectie 90° als groep).
   - **Ctrl+Z / Ctrl+Y** (of ↶ ↷ bovenaan): alles ongedaan maken en opnieuw doen, ook routes,
     seinbeelden en een geopend bestand.
   - Een **rood stipje** is een spooreinde dat nergens op aansluit.
   - Nieuwe wissels, seinen en knoppen krijgen automatisch het eerstvolgende vrije nummer.
3. **Routes** worden na elke wijziging automatisch berekend. Rechts staat de lijst:
   - muis boven een route = route blauw in het plan;
   - ▶ = route in de simulatie stellen, ✎ = met de hand aanpassen, ✕ = verbergen/verwijderen;
   - *+ Nieuwe route* maakt een handmatige route, ook voor één knop (stopknop "geen").
   - Tijdens het bewerken klik je in het plan op wissels (0 → 1 → weg) en op seinen (erin / eruit).
4. **Simuleren**: klik een knop (blijft geel vastgehouden), daarna een tweede knop. De route wordt
   gesteld en kort groen getoond. Dezelfde knop nog een keer = enkele-knop-route. Klik op een
   wissel om hem met de hand om te zetten. `Esc` laat een knop los.
5. **Opslaan / Openen**: het plan als JSON-bestand. De editor bewaart het laatste plan ook zelf in
   de browser (localStorage).
6. **Board**: *Verbind USB* kiest de COM-poort; *Test-board* is een nagebootst board in de browser
   om zonder hardware te testen. Daarna *Schrijf naar board* of *Lees van board*.
   Wat er over de lijn gaat staat in de browserconsole (F12); fouten ook in de statusbalk.

Op de pc hoeft niets geïnstalleerd te worden behalve Chrome/Edge en, als Windows hem niet zelf
vindt, de CH340-driver van WCH.

## Seinen

Een sein is een recht stuk spoor met een sein eraan. Het **pijltje op het spoor** wijst de rijrichting
aan waarvoor het geldt (draaien met R). Eigenschappen: adres (een eigen adres, niet dat van een
wissel), 2–4 lampen en het **beeld in de route**.

**Lampen:** A groen, B geel, C wit, **D rood**. Rood (stop) zit altijd op D, ook bij 2- en 3-lichts
(A + D, A + B + D): op de blokprint schakelt D ook het relais dat het spoor voor het sein afschakelt.
D knippert daarom nooit. De kleur van A, B en C kun je wijzigen.

**Wat een route met de seinen doet** (de editor rekent het uit, het board stuurt gewoon de lijst):

1. **Stop eerst**, rood (alleen D):
   - **tegensein**: een sein op de rijweg dat de andere kant op kijkt;
   - **flank**: een sein dat naar een wissel van deze rijweg kijkt die nu de verkeerde kant op ligt
     (één van zijn eigen routes wil die wissel anders).
2. **Dan de wissels.**
3. **Als laatste de seinen in de rijrichting**, met het beeld in de route.

Bij tien sporen die samenkomen tot één, gaan dus de seinen van de negen andere sporen op rood.
Seinen tellen mee in het maximum per route (20 voor de NX-Controller, 14 voor IOcore).

In de routelijst staat elk sein met zijn lampjes en een label (*tegensein*, *flank*): **klik een
lampje** om het uit / aan / knipperend te zetten, **✕** haalt het sein uit deze route, **↺** zet het
terug. Zo'n aanpassing blijft bewaard, ook als je het plan verder tekent en de route opnieuw berekend
wordt.

Let op: een sein valt pas terug op rood als een volgende route dat doet. Terugvallen zodra de trein
voorbij is, vraagt bezetmelders (later).

Het beeld is een DCC-extended-waarde: lamp A = 1, B = 2, C = 4, D = 8 opgeteld; knipperend 16, 32, 64.
Over de board link gaat het als extended frame.

## IOcore (export)

Kies bovenaan **IOcore (export)**. Op IOcore is er één knop per rijweg (maximaal 16). Een rijweg maak je
op twee manieren, door elkaar te gebruiken:

1. **Rijwegknop inleren.** Sleep een **Rijwegknop** (R1–R16, alleen in de IOcore-stand in de lijst) ergens
   op het paneel; hij hoort niet op het spoor. **Klik** hem: je zit in inleren. Klik in het plan de
   **wissels** (0 = recht, 1 = afbuigend, nog eens = eruit) en de **seinen** (erin / eruit); wat erbij hoort
   kleurt oranje. Rechts zet je een wissel om of stel je het seinbeeld in. **Enter** = opslaan, **Esc** =
   annuleren; een andere rijwegknop klikken slaat op en gaat verder met die. Met *Begin met* neem je een
   berekende route over en vul je die aan. **Slepen** verplaatst de knop (dan geen inleren).
2. **Een berekende route kiezen** met de **IO**-knop in de routelijst (knoppen op het spoor als begin en eind).

Een rijwegknop R*n* is altijd IOcore-route *n*; de IO-routes vullen de vrije nummers, in de volgorde
waarin je ze kiest. In de simulatie klik je een rijwegknop om zijn rijweg te stellen.

*Exporteer IOcore-bestand* maakt een bordbestand voor de IOcore Configurator (openen, of via
*Bestand → Importeren* bij een bestaand board):

- route 1–8 op een weerstandsladder op **A6**, 9–16 op **A7** (1 kΩ-stappen, 4k7 pull-up);
- route *n* ook op DCC-adres *eerste adres* + *n* − 1 (standaard 201): elke richting start hem;
- een **LED per route** op P1–P15 (single steady): aan als eerste stap, uit als laatste, dus hij brandt
  zolang de rijweg gesteld wordt. **Route 16 heeft geen LED**: IOcore heeft 16 uitgangen en één is de
  board link;
- de wissels en seinen als stappen naar één uitgang **Board link (TX)**; interlocking *aan*.

Een route mag op IOcore maximaal 14 wissels en seinen hebben (16 stappen met de LED), alle routes
samen 254 stappen. Lege rijwegknoppen en te lange routes geven een melding in plaats van een bestand.

## Regels voor routes

- Een route loopt van knop naar knop en gaat **nooit door een andere knop**. Langere rijwegen
  maak je door twee routes achter elkaar te zetten.
- Zijn er meerdere wegen tussen twee knoppen, dan kiest de editor de kortste (minste vakken).
- A → B en B → A zijn twee aparte routes, elk met hun eigen seinen.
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
| `js/iocore.js` | export naar een IOcore-bordbestand (rijwegknoppen, LED per route, board link) |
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
| curve | W–NO (45°, *grote bocht*) |
| curve90 | W–N (90°, *kleine bocht*: recht getekend tussen de twee aansluitingen) |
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
