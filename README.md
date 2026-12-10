# DE Power Spread

Systematische Day-Ahead/Intraday-Spread-Strategie für DE-LU auf Viertelstundenbasis.
Positioniert wird je Viertelstunde in der Day-Ahead-Auktion (Entscheidung 11:00 D-1, vor
Gate Closure 12:00), glattgestellt im kontinuierlichen Intraday-Handel, bewertet zum ID-AEP.
Das Signal kommt ausschließlich aus frei verfügbaren Daten, im Kern aus NWP-Prognosen
(ICON-EU, ECMWF IFS). Evaluiert walk-forward gegen naive Baselines mit vorab festgelegtem
Erfolgskriterium, seit Oktober 2026 zusätzlich als Live-Track-Record mit öffentlichem
Zeitstempel.

**Hypothese.** Der DA-Preis bildet die Erwartung zum Auktionszeitpunkt ab; der Spread
ID − DA wird vor allem von Prognosefehlern bei Wind und PV getrieben (Ex-post-Regression
unten). Geprüft wird, ob die um 11:00 verfügbaren Prognosen (Wetterlage, Revisionen,
Dissens zwischen ICON und ECMWF) systematische Information über das Vorzeichen des Spreads
enthalten, die nach Kosten verwertbar ist.

## Ergebnis

<!-- RESULTS:START -->
Out-of-sample 2026-01-01 bis 2026-12-04 (338 Liefertage), Walk-forward mit monatlichem Refit, 10 MW je gehandelter Viertelstunde, Kosten 0,25 €/MWh je Leg plus 1,0 €/MWh Slippage gegen ID-AEP. Stand 2026-12-06.

| Kennzahl | Modell |
|---|---:|
| Netto-PnL | +156 016 € |
| Netto je gehandelter MWh | +4,04 € |
| Gehandeltes Volumen | 38 655 MWh |
| t-Wert Tages-PnL (Newey-West) | 1,99 |
| Sharpe p. a. (Tages-PnL) | 2,05 |
| Max. Drawdown | -69 591 € |
| Break-even-Slippage gegen ID-AEP | 5,0 €/MWh |
| Netto-PnL, Spread auf ±200 €/MWh gekappt | +154 778 € (t 3,32) |

**Vorab festgelegtes Kriterium** (Tages-PnL schlägt jede Baseline mit HAC-t > 2): **nicht erfüllt**. Signifikant besser als „Immer short“ (t 3,33); nicht signifikant gegen „Immer long“ (t -0,25), „Vorzeichen je Viertelstunde (28 T)“ (t 0,64), „Letztes bekanntes Vorzeichen“ (t 0,99).

- „Immer long“ liegt ungekappt bei +196 159 €, mit Spread-Cap ±200 €/MWh bei +10 323 €: überwiegend Spike-Prämie. Mit gekappten Spreads liegt das Modell vorn, aber nicht signifikant (t 1,23).
- Der Edge kommt aus den NWP-Features: ohne sie -45 139 € (t -0,70).
- Asymmetrisch und konzentriert: Long +152 066 €, Short +3 950 €; ohne die 10 besten Tage +5 512 €.
- Die vor dem ersten Backtest fixierte Erstversion liegt bei +193 196 € (t 2,62); die Änderungen danach sind unten dokumentiert.

**Einordnung:** Messbarer, aber schwacher Edge, statistisch nicht von einfachen Baselines zu trennen und abhängig von der Ausführungsqualität gegen den Index.

![Kumulierter Netto-PnL, Modell gegen Baselines](reports/pnl.png)

| Strategie | Netto € | €/MWh | t (HAC) | Max. DD € | Netto €, Spread ±200 gekappt |
|---|---:|---:|---:|---:|---:|
| **Modell** | +156 016 | +4,04 | 1,99 | -69 591 | +154 778 |
| Immer long | +196 159 | +2,42 | 1,30 | -129 624 | +10 323 |
| Immer short | -439 519 | -5,42 | -2,92 | -490 198 | -253 683 |
| Vorzeichen je Viertelstunde (28 T) | +101 044 | +1,25 | 1,12 | -57 401 | +38 529 |
| Letztes bekanntes Vorzeichen | +39 512 | +0,49 | 0,43 | -66 427 | -31 676 |

**Robustheit** (Auszug; gleiche Splits, gleiche Kosten):

| Variante | Netto € | t (HAC) |
|---|---:|---:|
| Erstversion (vor dem ersten Backtest fixiert) | +193 196 | 2,62 |
| **Hauptmodell** | +156 016 | 1,99 |
| mit DA-Lastprognose als Feature | +170 670 | 2,22 |
| ohne NWP-Features | -45 139 | -0,70 |
| NWP nur im Vintage des Previous-Runs-Archivs | +135 880 | 1,73 |
| fixe Schwelle 2 €/MWh statt Auswahl | +34 947 | 0,28 |
| Teststart Dezember 2025 | +134 315 | 1,67 |
| Einzel-Fit statt Seed-Mittel (Seeds 0–4) | +35 233 bis +145 396 | 0,45 bis 1,90 |

Alle 27 Varianten, Kostensensitivität, Long/Short, Monatswerte, Ex-post-Regression und Datenprüfung: [reports/REPORT.md](reports/REPORT.md).

**Ex post:** 1 GW positiver Prognosefehler (Ist minus ÜNB-Day-Ahead-Prognose) verschiebt den Spread um -8,2 €/MWh Solar (t -14,1), -5,2 €/MWh Wind onshore (t -6,6), -6,0 €/MWh Wind offshore (t -5,6) (Spread auf ±200 €/MWh gekappt, Newey-West).

<!-- RESULTS:END -->

## Setup

### Trade und PnL

- **Entry:** preisunabhängiges Gebot in der SDAC-Auktion, 10 MW je Viertelstunde, long (Kauf)
  oder short (Verkauf). MTU 15 Minuten seit dem 1. Oktober 2025; ab dann beginnt die Historie.
- **Exit:** Close-out im Continuous Intraday vor Lieferung, bewertet zum ID-AEP. Der ID-AEP ist
  der mengengewichtete Preis der letzten Geschäfte des Viertelstundenprodukts bis 500 MW,
  bei zu wenig Umsatz mit dem Stundenprodukt aufgefüllt, also der Index der reBAP-Kopplung
  (inhaltlich ID500).
- **PnL je Viertelstunde:** Position × (ID-AEP − DA) × 2,5 MWh, abzüglich 0,25 €/MWh je Leg
  und 1 €/MWh Slippage gegen den Index. Fehlt der ID-AEP (unter 500 MW Umsatz), werden
  10 €/MWh Verlust gebucht statt die Position zu verwerfen.
- **Kein Imbalance-Exposure:** Der Bilanzkreis ist vor Lieferung immer ausgeglichen; es gibt
  keine Spekulation auf den reBAP.
- **Kritische Annahme:** Ausführung zum Index plus Slippage. Der ID-AEP ist nicht handelbar;
  echte Fills hängen von Timing, Orderbuchtiefe und Geld-Brief-Spanne ab. Die
  Break-even-Slippage im Ergebnis zeigt, wie viel Ausführungsverlust gegen den Index der Edge
  verträgt. Intraday-Tickdaten (EPEX) würden die Annahme ersetzen; frei verfügbar ist nur der
  Index.

### Informationsstand um 11:00 D-1

| Daten | Quelle | verwendet ab |
|---|---|---|
| DA-Preise DE-LU je Viertelstunde | ENTSO-E A44, ohne Key SMARD über Energy-Charts | 13:30 am Tag vor Lieferung; als Feature die Kurve von D-1 |
| ID-AEP je Viertelstunde | netztransparenz.de (WebAPI oder CSV-Download) | 00:00 an D+2 (konservativ, beobachtet: D+1); jüngstes Label zur Entscheidung ist D-3 |
| NWP ICON-EU und ECMWF IFS an 16 Punkten (Wind in Nabenhöhe, GHI, Temperatur, Bewölkung) | [de-power-forecast-data](https://huggingface.co/datasets/akderekaan/de-power-forecast-data) (Open-Meteo) | laut `available_at`, nur Vorlauf ≥ 24 h; Previous-Runs-Archiv bis 30.09.2026, vollständige Läufe ab 10.06.2026 |
| Installierte Leistung Wind und PV | Energy-Charts | Monat M−2 |
| Ist-Erzeugung (A75), ÜNB-DA-Prognose Wind/PV (A69, 18:00 D-1) | ENTSO-E über das Dataset | nur ex post, nie als Feature |
| Last und DA-Lastprognose (A65) | ENTSO-E, ohne Key Energy-Charts | nur ex post; kein Feature, weil Veröffentlichungs- und Revisionszeitpunkt nicht belegbar sind |

### Features

- **NWP je Modell:** Kapazitätsfaktor-Proxy onshore und offshore (generische Leistungskurve),
  GHI, Clear-Sky-Index, Temperatur, Bewölkung; Revision gegenüber dem Stand 24 h zuvor;
  Dissens ECMWF − ICON.
- **Leistungs-Proxy:** Wind- und PV-MW aus Kapazitätsfaktor bzw. GHI und installierter Leistung.
- **DA-Kurve D-1:** Preis der Viertelstunde, Tagesmittel, Standardabweichung, Shape.
- **Spread-Historie** (nur veröffentlichte Tage): Slot-Mittel über 14 und 28 Tage, letzter
  bekannter Slot, 7-Tage-Mittel und -Betragsmittel.
- **Kalender:** Viertelstunde, Wochentag, Wochenende oder bundesweiter Feiertag, Sonnenstand.

### Modell und Entscheidungsregel

- **Modell:** HistGradientBoostingRegressor auf den Spread, Trainingsziel auf das
  1./99. Perzentil winsorisiert, feste Hyperparameter. Die Prognose ist das Mittel aus fünf
  Seeds. Der Seed steuert nur den Early-Stopping-Holdout, Einzel-Fits streuen aber stark
  (Robustheit).
- **Signal:** Position = Vorzeichen der Prognose, wenn |Prognose| die Schwelle übersteigt. Die
  Schwelle kommt aus {2, 5, 10, 15, 20, 30} €/MWh, liegt also nie unter den Round-trip-Kosten
  von 1,5 €/MWh, und wird monatlich auf den letzten 28 gelabelten Tagen gewählt, mit einem
  Modell, das diese Tage nicht gesehen hat.
- **Walk-forward:** monatlicher Refit; Labels nur, soweit sie zur Entscheidung für den ersten
  Liefertag des Monats veröffentlicht waren. Erster Testmonat mit mindestens 60 gelabelten
  Tagen ist Januar 2026. Live genauso: Das erste Signal eines Liefermonats fittet Modell und
  Schwelle und legt beides in `live/models/JJJJ-MM.pkl.gz` ab (mit Datenstand, Code-Commit und
  Schwelle in der `.json` daneben); alle weiteren Signale des Monats laden genau dieses Objekt.
- **Data Guard:** Kein Handel ohne DA-Preise von D-1, Spread-Historie und beide NWP-Modelle
  oder wenn die jüngste Prognose älter als 30 h ist. Im Backtest und live identisch.

## Validierung

- **Baselines:**

  | Baseline | Regel |
  |---|---|
  | Immer long / Immer short | jede Viertelstunde dieselbe Richtung |
  | Vorzeichen je Viertelstunde (28 T) | Vorzeichen des mittleren Spreads im selben Slot über die letzten 28 bekannten Tage |
  | Letztes bekanntes Vorzeichen | Vorzeichen des Spreads im selben Slot am jüngsten bekannten Tag (D-3) |

- **Erfolgskriterium,** seit dem ersten Commit festgelegt: Das Modell schlägt jede Baseline im
  Tages-PnL mit HAC-t > 2 (Newey-West, 5 Lags).
- **Lookahead-Test:** Alle nach der Entscheidung veröffentlichten Daten werden verfälscht: DA
  ab Liefertag, ID-AEP ab D-2, Lastprognosen späterer Tage, noch nicht nutzbare
  Kapazitätsmonate, NWP aller Vintages und Variablen. Die Features müssen identisch bleiben.
  Geprüft werden auch der Tag der Zeitumstellung (100 Viertelstunden) und eine frühe
  Live-Entscheidung. Per Mutationstest ist belegt, dass der Test eingebaute Fehler findet.
- **NWP-Zeitstempel gegen die Daten verifiziert:** Archivwerte lassen sich exakt einzelnen
  Modellläufen zuordnen; keiner stammt aus einem Lauf mit kürzerem Vorlauf als angegeben. Die
  gemessenen Veröffentlichungszeiten der live mitgeschnittenen Läufe liegen unter den
  angesetzten Grenzen.
- **Robustheit:** alle getesteten Varianten auf denselben Splits: Schwellenregeln, Sizing, Loss,
  Regularisierung, Bagging, ein zweistufiges Modell über die ÜNB-Prognosefehler,
  Feature-Ablationen, NWP-Vintage, Teststart, Seeds. Vollständig in
  [reports/REPORT.md](reports/REPORT.md).
- **Reproduzierbarkeit:** `reports/backtest.json` hält Code-Commit, Revision des Datasets und
  Stand des Datencaches fest.

### Änderungen nach dem ersten Backtest

1. **DA-Lastprognose als Feature entfernt.** Ihr Zeitstempel ist nicht belegbar, ihr Beitrag
   nicht messbar.
2. **Seed-Mittel statt Einzel-Fit.** Im Backtest vom Oktober 2026 streute ein Einzel-Fit über
   die Seeds zwischen etwa +45k € und +176k €.
3. **Schwelle nie unter den Kosten** (seit 9. Oktober 2026). Vorher enthielt das Grid 0 €/MWh;
   in drei Testmonaten wurde damit jede Viertelstunde gehandelt, auch bei Prognosen von wenigen
   Cent und damit erwarteter Marge unter den Kosten. Effekt damals: rund 8 % weniger Volumen,
   höhere Marge je MWh, PnL praktisch unverändert.
4. **Bugfix:** Die installierte Leistung wurde nach UTC-Monat statt nach lokalem Liefermonat
   nachgeschlagen.
5. **Live ein Modell je Monat** (ab Liefermonat Dezember 2026). Bis 30.11.2026 hat jedes
   Live-Signal Modell und Schwelle neu gefittet: mit dem Trainingsfenster des Monats, aber auf
   dem jeweils neuesten Datenstand. Datenrevisionen allein konnten sie so mitten im Monat
   verschieben; am 03.11.2026 sprang die Schwelle bei unveränderten 394 Trainingstagen von 20
   auf 30 €/MWh. Das widersprach der dokumentierten Regel. Backtest und Regel bleiben
   unverändert, nur die Umsetzung folgt ihr jetzt. Ein einmaliger Vergleich auf einem fixierten
   Datenstand (`c91a7e43`, 01.01.–22.11.2026) zeigt, dass der Takt den PnL nicht bestimmt:
   monatlicher Refit +134,6k €, wöchentlich +99,8k €, täglich mit jeweils allen bekannten
   Labels +134,2k € (täglich minus monatlich −1 € je Tag, t = −0,01). Die Schwelle reagiert
   dabei empfindlich: Beim täglichen Refit wechselt sie an 144 von 326 Tagen.
6. **Live-Signal erst nach 11:00** (ab Dezember 2026). Bis dahin lief das Signal um 10:47 mit
   dem Datenstand von 10:47, der Backtest rechnet mit allem, was bis 11:00 veröffentlicht war.
   Im Winter liegt dazwischen der ICON-EU-Lauf von 06 UTC: veröffentlicht gegen 10:30, im
   Datensatz aber erst mit dem nächsten Upload des Recorders, meist zwischen 10:35 und 10:55.
   Live hatte ihn deshalb vom 26.10. bis 29.11.2026 an 12 von 35 Tagen, der Backtest an
   praktisch allen. Das Signalfenster öffnet jetzt um 11:10 (der Upload mit Stand 11:00 kam an den
   geprüften Tagen zwischen 11:04 und 11:10 an), der Informationsstand bleibt 11:00; live sieht damit dasselbe
   wie der Backtest. Modell und Backtest ändern sich nicht. Viel wert ist der Lauf laut Backtest
   nicht (ohne ihn an diesen 35 Tagen −5,2k €, t = −0,6), es geht um die Gleichheit von Live und
   Backtest. Ein später Start hilft nicht, wenn ein Lauf ganz fehlt: Für die Liefertage 02. und
   03.12.2026 fehlten die ICON-Läufe von 00, 03 und 06 UTC, gerechnet wurde mit dem Lauf von
   21 UTC am Vorabend. Seitdem vermerkt jedes Signal, wenn ein Lauf fehlt, der um 11:00 sicher
   draußen ist (ICON-EU 03 UTC, ECMWF 00 UTC); der Live-Block listet diese Tage. Gehandelt wird
   trotzdem, wie im Backtest.
7. **Ab 30.09.2026 nur noch mitgeschnittene Wetterläufe** (ab Dezember 2026). Das Archiv mit
   älteren Vorhersagen kommt für einen Monat erst nach dessen Ende ins Dataset. Mit seinem
   pauschalen Zeitstempel hat es im Backtest für manche Stunden die mitgeschnittenen Läufe
   verdrängt, obwohl live es nie hatte. Für November verschob das die Bewölkung um bis zu 13
   Prozentpunkte und die Temperatur um bis zu 1,2 °C; das Dezember-Modell wählte live Schwelle 5,
   im Backtest 20. Seit dem 30.09. wird jeder Lauf mitgeschnitten, Lücken werden mit ihrer
   Ankunftszeit nachgeladen; das Archiv zählt nur noch davor. Das ändert Backtest-Zahlen ab
   Oktober, nicht das Modell, und zwar kräftig, weil die Dezember-Schwelle kippt: Mit Datenstand
   10.12. wählt der Backtest für Dezember 30 statt 15 €/MWh und handelt den 07.12. nicht mehr
   (vorher +142k an diesem Tag). Netto bis 08.12. sinkt dadurch von +305k auf +148k, mit auf
   ±200 €/MWh gekappten Spreads von +172k auf +151k. Live hatte das Dezember-Modell schon am
   30.11. trainiert, mit Schwelle 5; das bleibt so. Ab Januar trainiert live mit derselben Regel.

Punkte 1–4 sind bei der Prüfung der Testergebnisse aufgefallen, Punkte 5 bis 7 im Live-Betrieb; begründet
ist alles unabhängig von der Höhe des PnL. Ob die drei Modelländerungen den Test-PnL erhöht oder
gesenkt haben, lässt sich nicht sagen: Einzelne Modelle streuen je nach Startwert um ein
Vielfaches der Unterschiede (Robustheitstabelle). Die Erstversion ist im Ergebnis und in der
Robustheitstabelle ausgewiesen, die alte Schwellenregel als eigene Variante. Weitere Änderungen am Modell sind nicht vorgesehen; ab hier
entscheidet der Live-Track-Record.

Zum Jahresende wurden die offensichtlichen Schwachstellen als Varianten gerechnet: getrennte
Regeln für Long und Short, Kalibrierung, stärkere Gewichtung neuer Tage, kürzere
Trainingsfenster, tägliche Bias-Korrektur, Ziel ohne Winsorizing. Auf denselben Splits schlägt
keine Variante das Hauptmodell über das Rauschen hinaus, mehrere sind klar schlechter. Details in
[research/2026-12-review](research/2026-12-review/README.md).

## Grenzen

- **Ausführung:** Index statt Fills. Die Break-even-Slippage ist die entscheidende Zahl. Ob sie
  erreichbar ist, lässt sich nur mit Orderbuchdaten beantworten.
- **Stichprobe:** gut neun Monate out-of-sample, ein Saisonzyklus, fette Ränder. Ein t um 2 ist
  wenig belastbar.
- **Profil:** Der Edge ist long-lastig und hängt an wenigen Spike-Tagen.
- **NWP-Vintage nicht homogen:** Ab Mitte Juni 2026 gibt es vollständige Läufe mit frischeren
  Prognosen, seit Oktober nur noch diese. Die Variante, die das auf das Archiv-Vintage
  zurückschneidet, liegt nahe am Hauptergebnis.
- **Signal, kein Handelssystem:** Das Setup prüft, ob ein Edge existiert. Für den Handel
  fehlen eine Kalibrierung der Prognose auf den erwarteten Spread (im Mittel kommt nur etwa ein
  Viertel der prognostizierten Abweichung an), Positionsgrößen nach Erwartungswert und Risiko,
  Limits und eine explizite Behandlung des Tail-Risikos, etwa über Quantilprognosen. Bewusst
  nicht nachgerüstet: Jede dieser Stellschrauben auf denselben neun Monaten zu justieren, wäre
  Fitting am Testzeitraum.
- **Kleinere Punkte:** Die installierte Leistung ist der heutige Datenstand (Nachmeldungen sind
  klein). Es gibt nur bundesweite Feiertage. Marktwirkung wird nicht modelliert (10 MW
  gegenüber einem 500-MW-Index). Es gibt keinen Portfoliokontext und keine Intraday-Auktionen
  (IDA).

## Live-Track-Record

- **Ablauf:** Täglich um 11:15 startet ein externer Scheduler (https://cron-job.org/) die GitHub Action über die API
  (11:30 als Reserve, 18:30 für die Abrechnung). Informationsstand ist 11:00; das Signal läuft
  erst danach, damit alles, was bis 11:00 veröffentlicht war, auch im Datensatz ist
  (Änderung 6). Die Action erzeugt die Positionen für D+1 und
  committet sie nach `signals/`. Push-Zeitpunkt und Lauf-Protokoll belegen, dass das Signal vor
  Gate Closure existierte. GitHubs eigener Cron ist nur Fallback: Er startet geplante Läufe
  nach bestem Bemühen und hat vom 9. bis 11.10.2026 im Fenster keinen einzigen gestartet.
- **Gleiches Verfahren wie im Backtest:** gleiches Monatsmodell, gleiche Schwellenregel, gleicher
  Verfügbarkeitsfilter, gleicher Data Guard; ein Test prüft die Gleichheit. Seit Dezember 2026
  ist das Monatsmodell auch live ein einziges, abgelegtes Objekt (Änderung 5); davor wurde es
  für jedes Signal neu gefittet. Ein Signal, das
  erst nach 11:50 fertig ist, wird markiert und nicht gezählt.
- **Abrechnung:** nach Veröffentlichung des ID-AEP mit derselben PnL-Funktion
  (`live/ledger.csv`). Das ist der einzige Test auf Daten, die beim Festlegen des Modells
  niemand kannte.
- **Lücken:** Ein Liefertag ohne Signal wird unten aufgeführt und fehlt nicht stillschweigend.
  Für den 11. und 12.10.2026 gibt es keins, weil der Workflow damals noch allein am GitHub-Cron
  hing (was zu Fehlern geführt hat).
- **Regelstand:** Das erste Signal (Liefertag 10.10.2026) entstand noch mit Schwelle 0 und
  handelt alle 96 Viertelstunden; es zählt nach der Regel, die bei seiner Erzeugung galt. Ab
  dem nächsten Signal gilt die Kostenuntergrenze.

<!-- LIVE:START -->
59 Tage abgerechnet (2026-10-10 bis 2026-12-09): netto +207 332 € auf 6 360 MWh (+32,60 €/MWh). Tage im Plus: 20 von 59. t (HAC): 1,07. Max. Drawdown: -15 778 €.

| Liefertag | Signal fertig (UTC) | Viertelstunden | MWh | Netto € | kumuliert € |
|---|---|---:|---:|---:|---:|
| 2026-11-26 | 2026-11-25 09:50 | 0 | 0,0 | +0 | +2 519 |
| 2026-11-27 | 2026-11-26 09:49 | 0 | 0,0 | +0 | +2 519 |
| 2026-11-28 | 2026-11-27 09:49 | 7 | 17,5 | -1 004 | +1 515 |
| 2026-11-29 | 2026-11-28 09:49 | 0 | 0,0 | +0 | +1 515 |
| 2026-11-30 | 2026-11-29 09:49 | 0 | 0,0 | +0 | +1 515 |
| 2026-12-01 | 2026-11-30 09:50 | 57 | 142,5 | -4 804 | -3 289 |
| 2026-12-02 | 2026-12-01 09:49 | 52 | 130,0 | -249 | -3 539 |
| 2026-12-03 | 2026-12-02 09:49 | 64 | 160,0 | +17 095 | +13 557 |
| 2026-12-04 | 2026-12-03 09:49 | 70 | 175,0 | +14 036 | +27 592 |
| 2026-12-05 | 2026-12-04 09:49 | 76 | 190,0 | -11 859 | +15 733 |
| 2026-12-06 | 2026-12-05 09:49 | 55 | 137,5 | +225 | +15 958 |
| 2026-12-07 | 2026-12-06 09:49 | 95 | 237,5 | +207 152 | +223 109 |
| 2026-12-08 | 2026-12-07 09:49 | 86 | 215,0 | -7 517 | +215 592 |
| 2026-12-09 | 2026-12-08 10:17 | 46 | 115,0 | -8 261 | +207 332 |

Kein Signal (kein Lauf rechtzeitig gestartet oder Data Guard, Grund im Actions-Log): 2026-10-11, 2026-10-12

Warten auf ID-AEP: 2026-12-10, 2026-12-11

<!-- LIVE:END -->

## Reproduktion

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python -m pytest                  # Tests inkl. Lookahead-Test
python -m dps demo                # komplette Pipeline auf synthetischen Daten

python -m dps fetch --full        # Daten seit 2025-10-01 (ohne API-Keys über freie Quellen)
python -m dps run                 # Ex-post-Regression, Backtest, Report, README
python -m dps run --robustness    # zusätzlich alle Varianten und die Datenprüfung (ca. 1 h)
```

- **Paketversionen:** In `requirements.txt` ist jedes Paket auf eine Version festgelegt. Das
  Ergebnis hängt daran: Mit pandas 3.0.2 statt 3.1.2 liegt derselbe Backtest auf denselben
  Daten bei +208k statt +159k, weil Rundungsunterschiede in der fünften Nachkommastelle 9 % der
  Viertelstunden auf die andere Seite bringen. Bis Dezember 2026 war nur scikit-learn
  festgelegt; GitHub hat seit Oktober pandas 3.1.0, 3.1.1 und 3.1.2 installiert. Ein Update ist
  eine eigene Änderung mit neuem Backtest daneben.
- **Betrieb:** Workflows in `.github/workflows`, von außen per `workflow_dispatch`-API
  gestartet: `Live` (Signal 11:15, Reserve 11:30, Abrechnung 18:30; Live-Block im README
  täglich neu), `Backtest` (sonntags 07:00 alles neu, Ergebnisblock im README); dazu `CI`. Optionale Secrets `ENTSOE_API_KEY`, `NTP_CLIENT_ID` und
  `NTP_CLIENT_SECRET` für die offiziellen APIs.
- **Code:** alle Annahmen in `dps/config.py`; die Monatsmodelle des Live-Betriebs in `live/models/`; Features streng nach Verfügbarkeit in
  `features.py`; PnL-Funktion für Backtest und Live in `trading.py`; dazu `model.py`,
  `backtest.py`, `robustness.py`, `checks.py`, `live.py` und `report.py`.

Code: MIT. Daten: ENTSO-E Transparency Platform, netztransparenz.de, Open-Meteo/DWD/ECMWF,
Energy-Charts; es gelten deren Nutzungsbedingungen. Keine Anlageberatung.
