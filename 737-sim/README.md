# Boeing 737-800 home cockpit

Bouwplan voor een volledige 737-800 home cockpit: fysieke panelen en bediening,
gekoppeld aan bestaande simulatorsoftware. Deze map staat los van de
beregeningscomputer in de rest van deze repository.

Bedragen en maten hieronder zijn ruwe schattingen om te kunnen plannen, geen
offertes. Controleer prijzen bij de leverancier voordat je bestelt.

## 1. Drie keuzes die alles bepalen

### Simulatorsoftware

| Optie | Kosten | Geschikt voor |
|---|---|---|
| X-Plane 12 + Zibo 737-800 | X-Plane betaald, Zibo gratis | Goedkoop starten, zeer complete systemen, alles via datarefs uit te lezen |
| MSFS 2020/2024 + PMDG 737-800 | Beide betaald | Mooiste buitenbeeld, grote community, goede MobiFlight-ondersteuning |
| ProSim737 (met MSFS of Prepar3D voor het beeld) | Duur (licentie) | Volledige cockpit: systemen draaien buiten de sim, displays op losse schermen, gemaakt voor hardware |

Advies: begin met **MSFS + PMDG** of **X-Plane + Zibo**. Stap pas over op
ProSim737 wanneer je MIP, overhead en CDU's hebt en de losse displays en
instructeursstation echt nodig hebt. Panelen die je met MobiFlight bouwt, kun je
meenemen.

### Interface tussen hardware en sim

| Optie | Wat het is | Wanneer |
|---|---|---|
| **MobiFlight** (gratis) | Firmware + pc-programma. Je configureert schakelaars, encoders, leds en displays zonder zelf te programmeren. | Zelfbouw; aanbevolen als basis |
| Kant-en-klare panelen (CPflight, Flightdeck Solutions, Sismo, Opencockpits e.d.) | Plug-and-play modules, vaak met eigen driver | Als tijd schaarser is dan geld |
| Eigen firmware (ESP32/Arduino + eigen pc-koppeling) | Alles zelf schrijven | Alleen voor onderdelen die MobiFlight niet kan |

MobiFlight draait op onder meer de Arduino Mega 2560 en Raspberry Pi Pico en
ondersteunt knoppen, encoders, leds, 7-segmentdisplays (MAX7219), I2C-lcd's,
servo's, stappenmotoren, schuifregisters (74HC595 uit, 74HC165 in) en analoge
ingangen. Dat dekt vrijwel de hele cockpit.

### Zelf maken of kopen

- **Zelf**: panelen lasersnijden/graveren uit acrylaat, behuizing van MDF,
  3D-geprinte knoppen. Goedkoop, kost veel uren.
- **Kopen**: frontplaten of complete modules. Duur, snel resultaat.
- **Gemengd** (meest gekozen): zelf de constructie en elektronica, gekochte
  frontplaten en knoppen voor het echte uiterlijk.

## 2. Bouwvolgorde

Elke fase levert iets op waar je direct mee kunt vliegen. Bouw niet eerst de
complete shell: dan staat er een jaar lang een lege kist.

| Fase | Onderdeel | Inhoud | Indicatie |
|---|---|---|---|
| 0 | Basis | Pc, sim, yoke, throttle, pedalen op een bureau | € 500–1.500 excl. pc |
| 1 | **MCP + EFIS** | Autopilotpaneel en EFIS-bediening: grootste winst in bediening | € 150–400 zelfbouw |
| 2 | MIP captain-zijde | Frame, PFD/ND op een monitor achter het paneel, gear-hendel, autobrake, AFDS-lampjes | € 500–1.500 |
| 3 | CDU | FMC-toetsenbord met klein scherm | € 150–600 |
| 4 | Pedestal | Radio's, transponder, audio, fire panel, trim | € 300–1.500 |
| 5 | Throttle quadrant | Gashendels, reversers, flaps, speedbrake, trimwielen (gemotoriseerd is het duurste deel van de cockpit) | € 500–6.000 |
| 6 | Forward overhead | Elektra, brandstof, hydrauliek, lichten, start | € 600–4.000 |
| 7 | F/O-zijde + aft overhead | Tweede set displays, CDU, IRS-paneel | variabel |
| 8 | Shell en zicht | Cockpitromp, stoelen, yokes op kolom, drie projectoren of grote schermen | € 2.000–15.000 |

Totaal: volledig zelfbouw vanaf ongeveer € 5.000–10.000; met gekochte modules
loopt het snel op naar € 20.000–50.000 of meer.

Ruimte: een volledige shell met stoelen vraagt ruwweg 2,5 × 2,5 m vloer, plus
ruimte voor projectie. Alleen MIP + pedestal past op zo'n 1,5 × 1,5 m.

## 3. Fase 1 uitgewerkt: MCP

Het Mode Control Panel is het beste eerste project: klein, alle soorten
componenten komen erin voor, en je gebruikt het elke vlucht.

### Onderdelen op het paneel

| Type | Aantal | Functies |
|---|---|---|
| Draai-encoders | 6 | CRS 1, IAS/MACH, HDG, ALT, V/S (duimwiel), CRS 2 |
| 7-segmentdisplays | 6 vensters, 24 cijfers | CRS 1 (3), IAS/MACH (5), HDG (3), ALT (5), V/S (5), CRS 2 (3) |
| Drukknoppen met led | 14 | N1, SPEED, LVL CHG, VNAV, HDG SEL, LNAV, VOR LOC, APP, ALT HLD, V/S, CMD A, CMD B, CWS A, CWS B |
| Drukknoppen zonder led | 3 | C/O, SPD INTV, ALT INTV |
| Tuimelschakelaars | 3 | F/D links, F/D rechts, A/T ARM (in het echt magnetisch vastgehouden) |
| Overig | 2 | Disengage-bar, bank angle-keuzeschakelaar (5 standen) |
| Losse leds | 3 | MA links, MA rechts, A/T ARM |

### Elektronica

- 1× Arduino Mega 2560 met MobiFlight-firmware
- 3× MAX7219-module (elk tot 8 cijfers), in serie: 3 pinnen voor alle displays
- 24× 7-segmentcijfer, common cathode
- 6× encoder (EC11 of vergelijkbaar), 2 pinnen per stuk + drukfunctie
- 2× 74HC595 voor de 17 leds, zodat de Mega-pinnen vrij blijven voor ingangen
- Gevoede USB-hub; reken op een aparte 5 V-voeding zodra er meer panelen bijkomen

Pinbudget op de Mega: encoders 12, displays 3, schuifregisters 3, knoppen en
schakelaars circa 25. Dat past op één bord.

### Stappen

1. Sim en toestel kiezen, MobiFlight installeren en de Mega flashen.
2. Op een breadboard één encoder en één MAX7219 aansluiten en HDG werkend
   krijgen. Daarmee is de hele keten bewezen.
3. De rest op het breadboard uitbreiden en de MobiFlight-configuratie opslaan
   in deze map.
4. Frontplaat ontwerpen en laten snijden; pas daarna solderen en inbouwen.

## 4. Structuur van deze map

Wordt gevuld naarmate het project vordert:

```
737-sim/
  README.md            dit plan
  mobiflight/          MobiFlight-configuraties (.mcc/.mfmc) per paneel
  panelen/             tekeningen van frontplaten (SVG/DXF)
  elektronica/         schema's, pinlijsten, bestellijsten
  firmware/            eigen firmware, alleen waar MobiFlight niet volstaat
```

Let op: `platformio.ini` in de hoofdmap hoort bij de beregeningscomputer. Eigen
firmware voor de cockpit krijgt een eigen PlatformIO-project onder `firmware/`.

## 5. Nog te beslissen

- Sim: MSFS + PMDG of X-Plane + Zibo
- Budget en beschikbare ruimte, die bepalen hoe ver de fases gaan
- Alleen captain-zijde of tweepersoons
- Zelf frontplaten maken of kopen
