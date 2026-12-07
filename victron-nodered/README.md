# Energiedashboard voor Victron (Node-RED op de Cerbo GX)

Een eigen webdashboard in Node-RED op Venus OS Large, met:

- **Huidige bediening** en de laadstand van de accu (ring)
- **Netstroomprijs van dit kwartier**
- Tegels voor **net-, accu-, verbruiks- en zonnevermogen**
- **Accubediening** met zes standen (zie hieronder), met de melding "Bevestigd"
  zodra de Victron-instellingen echt overeenkomen
- **Stroomprijzen** voor vandaag en morgen als staafgrafiek
  (goedkoper/duurder dan gemiddeld, huidig kwartier gemarkeerd)
- Lichte en donkere weergave

![voorbeeld](voorbeeld.png)

## Installeren

1. Zorg dat op de Cerbo **Venus OS Large** draait en Node-RED aan staat
   (Instellingen → Integraties → Venus OS Large-functies → Node-RED).
2. Open Node-RED: `https://<ip-van-je-cerbo>:1881/`.
3. Kies **Menu (☰) → Importeren**, plak de inhoud van
   [`energie-dashboard-flow.json`](energie-dashboard-flow.json) en klik **Importeren**.
   Krijg je een melding dat de node *Victron Energy Client* al bestaat? Kies dan
   om de **bestaande** te houden.
4. Open in het nieuwe tabblad **Energiedashboard**:
   - **Instellingen**: vul je laad- en ontlaadvermogen, je normale net-setpoint
     en de opslag en energiebelasting van je contract in.
   - **vebusMode** en **Omvormer-modus**: dubbelklik en kies je eigen
     MultiPlus of Quattro in de lijst. Het standaardnummer 276 klopt niet altijd.
5. Klik **Deploy**.
6. Open het dashboard: `https://<ip-van-je-cerbo>:1881/energie`

Wil je eerst zonder Victron-data kijken hoe het eruitziet? Open dan
`/energie?demo=1`.

## De zes accustanden

Elke stand zet eerst alles terug naar "normaal" (DESS uit, setpoint naar je
normale waarde, geen laad- of ontlaadlimiet, omvormer *Aan*). Daarna past de stand
zijn eigen instellingen toe:

| Stand | Wat er op de Cerbo wordt ingesteld |
|---|---|
| (DESS) Automatisch | `Settings/DynamicEss/Mode` = 1 (Auto) |
| Geforceerd laden | Net-setpoint = +laadvermogen, MaxChargePower = laadvermogen |
| Geforceerd ontladen | Net-setpoint = −ontlaadvermogen, MaxDischargePower = ontlaadvermogen |
| Accupauze (passthrough) | MaxDischargePower = 0, DVCC max. laadstroom = 0 A |
| Eilandbedrijf (offgrid) | Omvormer (`vebus /Mode`) = 2, *Inverter only* |
| Noodstroomreserve | ESS-stand = 9, *Keep batteries charged* |

Let op:
- **Geforceerd ontladen naar het net** werkt alleen als teruglevering is
  toegestaan (ESS → *Grid feed-in*, en `MaxFeedInPower` is niet 0).
- **Eilandbedrijf** koppelt het net echt los. Alles draait dan op de accu.
- **DESS Automatisch** werkt alleen als Dynamic ESS al in VRM is ingesteld.
- Het dashboard kan je omvormer bedienen. Zet daarom **beveiliging** aan op
  Node-RED (Venus OS: Instellingen → Algemeen → toegangsniveau en wachtwoord) en
  maak de Cerbo niet zonder wachtwoord bereikbaar vanaf internet.

## Stroomprijzen

De prijzen komen van de gratis EnergyZero-API (marktprijs inclusief btw,
geen account nodig). Ze worden elk kwartier ververst. In **Instellingen** tel je
de opslag van je leverancier en de energiebelasting erbij op, zodat je je echte
contractprijs ziet. Controleer die bedragen voor jouw contract. Geeft EnergyZero
uurprijzen, dan verdeelt het dashboard elk uur over vier kwartieren.

## Aanpassen

Het dashboard zelf staat in [`dashboard.html`](dashboard.html). Na een wijziging
maak je de flow opnieuw met:

```bash
python3 build_flow.py
```

Daarna importeer je `energie-dashboard-flow.json` opnieuw. Kies bij de vraag
over bestaande nodes voor **vervangen**.
