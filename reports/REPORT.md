# Backtest-Report

Alle Zahlen im Detail. Die Kurzfassung steht im [README](../README.md).

Testzeitraum 2026-01-01 bis 2026-12-04 (338 Tage, walk-forward, jeder Monat out-of-sample). Position 10 MW je gehandelter Viertelstunde, Einstieg zum Day-Ahead-Preis, Ausstieg bewertet zum ID-AEP (Benchmark, kein handelbarer Preis). Kosten: 0,25 €/MWh je Seite, 1,0 €/MWh Slippage beim Ausstieg, 10 €/MWh Strafe, wenn der ID-AEP fehlt.

**Urteil nach dem vorab festgelegten Kriterium** (das Modell zählt nur, wenn es jede Baseline im Tages-PnL mit t > 2 schlägt): **nicht erfüllt**. Geschlagen: Immer short (t 3,33). Nicht geschlagen: Immer long (t -0,25), Vorzeichen je Viertelstunde (28 T) (t 0,64), Letztes bekanntes Vorzeichen (t 0,99).

- **Gewinnschwelle der Ausführung:** Das Modell verdient +4,04 €/MWh netto bei 1,0 €/MWh Slippage. Kostet der Ausstieg mehr als 5,0 €/MWh gegenüber dem ID-AEP, ist der Gewinn weg. Ob echte Ausführung das schafft, kann dieser Backtest nicht zeigen: Der ID-AEP ist ein Index, kein Preis, zu dem man handeln kann.
- **Long gegen Short:** long +152 066 € auf 25 560 MWh, short +3 950 € auf 13 095 MWh.
- **Spitzen:** ohne die 10 besten Tage bleiben +5 512 € von +156 016 €.

![PnL](pnl.png)

| Strategie | Netto € | €/MWh | MWh | Treffer | Sharpe (ann.) | t (HAC) | Max. Drawdown € | Schlechtester Tag € | ID-AEP fehlte |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Modell** | +156 016 | +4,04 | 38 655 | 51 % | 2,05 | 1,99 | -69 591 | -30 488 | 0 |
| Immer long | +196 159 | +2,42 | 81 120 | 45 % | 1,61 | 1,30 | -129 624 | -48 138 | 0 |
| Immer short | -439 519 | -5,42 | 81 120 | 50 % | -3,60 | -2,92 | -490 198 | -30 949 | 0 |
| Vorzeichen je Viertelstunde (28 T) | +101 044 | +1,25 | 81 120 | 48 % | 1,26 | 1,12 | -57 401 | -44 370 | 0 |
| Letztes bekanntes Vorzeichen | +39 512 | +0,49 | 81 102 | 49 % | 0,44 | 0,43 | -66 427 | -27 745 | 0 |

**Modell minus Baseline**, Tages-PnL (t > 2: Vorsprung jenseits von Rauschen):

| gegen | Ø €/Tag | t (HAC) | Ø €/Tag, Spread gekappt ±200 | t |
|---|---:|---:|---:|---:|
| Immer long | -118,8 | -0,25 | +427,4 | 1,23 |
| Immer short | +1 761,9 | 3,33 | +1 208,5 | 3,65 |
| Vorzeichen je Viertelstunde (28 T) | +162,6 | 0,64 | +343,9 | 1,88 |
| Letztes bekanntes Vorzeichen | +344,7 | 0,99 | +551,6 | 2,68 |

**Spike-Abhängigkeit**: Netto-PnL in €, wenn der Spread auf ±X €/MWh begrenzt wäre (t in Klammern). Was unter der Kappung verschwindet, kam aus wenigen Preisspitzen.

| Strategie | ungekappt | davon 10 größte Viertelstunden | ohne die 10 besten Tage | ±500 | ±200 | ±100 |
|---|---:|---:|---:|---:|---:|---:|
| Modell | +156 016 | -10 282 | +5 512 | +172 732 (3,2) | +154 778 (3,3) | +116 902 (3,0) |
| Immer long | +196 159 | +33 512 | -26 913 | +93 989 (0,8) | +10 323 (0,1) | -76 180 (-0,8) |
| Immer short | -439 519 | -33 587 | -600 146 | -337 349 (-2,8) | -253 683 (-2,4) | -167 180 (-1,9) |
| Vorzeichen je Viertelstunde (28 T) | +101 044 | +33 512 | -48 809 | +55 354 (0,9) | +38 529 (0,8) | +9 653 (0,2) |
| Letztes bekanntes Vorzeichen | +39 512 | +44 228 | -147 313 | -15 197 (-0,3) | -31 676 (-0,7) | -35 796 (-0,9) |

**Kostenempfindlichkeit**: Netto-PnL in € bei Slippage (€/MWh gegenüber dem ID-AEP) von

| Strategie | 0,0 | 1,0 | 2,0 | 5,0 | Gewinnschwelle €/MWh |
|---|---:|---:|---:|---:|---:|
| Modell | +194 670 | +156 016 | +117 361 | +1 395 | 5,0 |
| Immer long | +277 279 | +196 159 | +115 039 | -128 321 | 3,4 |
| Immer short | -358 399 | -439 519 | -520 639 | -763 999 | – (verliert schon ohne Slippage) |
| Vorzeichen je Viertelstunde (28 T) | +182 164 | +101 044 | +19 924 | -223 436 | 2,2 |
| Letztes bekanntes Vorzeichen | +120 615 | +39 512 | -41 590 | -284 898 | 1,5 |

**Long- und Short-Seite** (netto €, in Klammern MWh)

| Strategie | long | short |
|---|---:|---:|
| Modell | +152 066 (25 560) | +3 950 (13 095) |
| Immer long | +196 159 (81 120) | +0 (0) |
| Immer short | +0 (0) | -439 519 (81 120) |
| Vorzeichen je Viertelstunde (28 T) | +195 157 (50 082) | -94 114 (31 038) |
| Letztes bekanntes Vorzeichen | +182 051 (38 420) | -142 539 (42 682) |

**Modell je Monat**

| Monat | Netto € | MWh | Schwelle €/MWh | Trainingstage |
|---|---:|---:|---:|---:|
| 2026-01 | -4 475 | 132 | 30 | 90 |
| 2026-02 | -991 | 95 | 30 | 121 |
| 2026-03 | +10 196 | 1 082 | 20 | 149 |
| 2026-04 | -8 548 | 2 938 | 10 | 180 |
| 2026-05 | +15 240 | 3 980 | 10 | 210 |
| 2026-06 | +35 817 | 5 252 | 5 | 241 |
| 2026-07 | +30 832 | 6 665 | 2 | 271 |
| 2026-08 | +7 707 | 5 152 | 5 | 302 |
| 2026-09 | +66 965 | 6 202 | 2 | 333 |
| 2026-10 | -12 607 | 6 730 | 2 | 363 |
| 2026-11 | -2 108 | 350 | 30 | 394 |
| 2026-12 | +17 987 | 75 | 20 | 424 |

### Robustheit: alle getesteten Varianten

Gleicher Walk-forward, gleiche Kosten. Vor dem ersten Backtest auf echten Daten stand nur die erste Version fest (erste Zeile). Danach wurde das Hauptmodell dreimal geändert: Lastprognose entfernt (Zeitstempel nicht belegbar), Mittel aus fünf Startwerten (ein Einzel-Fit hing stark am Startwert), Handelsschwelle nie unter den Round-trip-Kosten. Keine der Änderungen hat den PnL im Test gesenkt. Alle anderen Varianten kamen danach, und alle stehen hier, auch die schlechten. Die beste Zeile zur Strategie zu erklären wäre Anpassung an den Testzeitraum: Die Tabelle zeigt, wie unsicher die Hauptzahl ist.

| Variante | Netto € | €/MWh | t | Spread gekappt ±200: Netto € (t) | t gegen Vorzeichen je Viertelstunde | Long € | Short € |
|---|---:|---:|---:|---:|---:|---:|---:|
| _Hauptmodell_ | | | | | | | |
| **erste Version, vor dem ersten Backtest festgelegt (mit Lastprognose, ein einzelnes Modell, Startwert 0, Schwelle 0 erlaubt)** | +193 196 | +6,02 | 2,62 | +166 998 (3,4) | 0,96 | +170 311 | +22 885 |
| **Hauptmodell: ohne Lastprognose, Mittel aus fünf Startwerten, Schwelle mindestens 2 €/MWh** | +156 016 | +4,04 | 1,99 | +154 778 (3,3) | 0,64 | +152 066 | +3 950 |
| _Datenstand_ | | | | | | | |
| mit Lastprognose | +170 670 | +4,42 | 2,22 | +175 100 (3,9) | 0,83 | +138 365 | +32 305 |
| Wetter nur so frisch wie im Archiv (vollständige Läufe auf dessen Vorlaufzeiten 24–29 h und 48–53 h zurückgeschnitten) | +135 880 | +2,90 | 1,73 | +118 983 (2,4) | 0,37 | +167 166 | -31 286 |
| ohne MW-Features (keine installierte Leistung) | +209 419 | +5,23 | 2,62 | +148 893 (3,0) | 1,37 | +179 017 | +30 402 |
| _Entscheidungsregel_ | | | | | | | |
| Schwelle 0 erlaubt (Regel bis 9. Oktober 2026) | +154 633 | +3,93 | 1,96 | +153 512 (3,3) | 0,62 | +153 084 | +1 549 |
| feste Schwelle 2 €/MWh, nichts gewählt | +34 947 | +0,49 | 0,28 | +86 881 (1,1) | -0,54 | +142 359 | -107 412 |
| Schwelle auf 56 statt 28 Tagen gewählt | +85 496 | +1,98 | 0,92 | +109 369 (2,0) | -0,16 | +121 943 | -36 447 |
| Schwelle auf allen bisherigen Out-of-sample-Tagen gewählt | +103 606 | +8,05 | 1,68 | +79 797 (2,4) | 0,03 | +83 872 | +19 734 |
| getrennte Schwellen für long und short, „nie“ erlaubt | +147 501 | +3,67 | 1,69 | +118 115 (2,5) | 0,62 | +142 449 | +5 052 |
| Größe nach Signalstärke (10–20 MW) | +273 336 | +3,61 | 1,65 | +292 615 (3,3) | 1,23 | +265 324 | +8 013 |
| _Modell_ | | | | | | | |
| Median- statt Quadratverlust | +28 269 | +0,66 | 0,40 | +112 610 (2,2) | -0,64 | +91 362 | -63 093 |
| stärker reguliert (150 Bäume, ≥ 500 Viertelstunden je Blatt) | +148 662 | +4,00 | 2,04 | +150 523 (3,3) | 0,50 | +182 390 | -33 728 |
| Trainingsziel hart auf ±100 €/MWh gekappt | +112 640 | +2,59 | 1,28 | +141 932 (2,9) | 0,13 | +116 530 | -3 890 |
| Mittel aus 5 Modellen auf Tages-Bootstraps | +96 842 | +2,26 | 1,08 | +121 135 (2,6) | -0,05 | +134 306 | -37 464 |
| zweistufig: ÜNB-Prognosefehler vorhersagen, dann in € umrechnen | +28 924 | +1,36 | 0,40 | +32 795 (0,7) | -0,89 | +43 402 | -14 478 |
| _Feature-Gruppe weggelassen_ | | | | | | | |
| ohne Wetter | -45 139 | -1,94 | -0,70 | +40 076 (1,3) | -1,53 | -14 045 | -31 094 |
| ohne Spread-Historie | +152 747 | +3,38 | 1,81 | +144 085 (3,0) | 0,60 | +182 344 | -29 598 |
| ohne Day-Ahead-Preise des Vortags | +117 432 | +2,62 | 1,56 | +86 561 (1,9) | 0,20 | +160 222 | -42 790 |
| _Startmonat_ | | | | | | | |
| Test ab Dezember 2025 (59 statt 60 Trainingstage verlangt) (2025-12-01 bis 2026-12-04) | +134 315 | +3,17 | 1,67 | +137 336 (2,8) | 0,63 | +143 232 | -8 917 |
| _Zufallsstartwert_ | | | | | | | |
| ein einzelnes Modell statt des Mittels, Startwert 0 | +138 051 | +3,52 | 1,62 | +130 700 (2,7) | 0,40 | +164 303 | -26 252 |
| ein einzelnes Modell statt des Mittels, Startwert 1 | +95 537 | +2,36 | 1,14 | +119 996 (2,5) | -0,06 | +118 391 | -22 854 |
| ein einzelnes Modell statt des Mittels, Startwert 2 | +145 396 | +3,24 | 1,90 | +135 307 (2,9) | 0,52 | +167 592 | -22 196 |
| ein einzelnes Modell statt des Mittels, Startwert 3 | +137 918 | +3,53 | 1,78 | +146 475 (3,0) | 0,40 | +128 513 | +9 404 |
| ein einzelnes Modell statt des Mittels, Startwert 4 | +35 233 | +0,99 | 0,45 | +114 362 (2,8) | -0,68 | +69 000 | -33 767 |
| Mittel über die Startwerte 5–9 | +152 649 | +3,39 | 1,70 | +163 909 (3,3) | 0,60 | +141 087 | +11 562 |
| Mittel über die Startwerte 10–14 | +158 041 | +3,64 | 1,74 | +147 184 (3,2) | 0,69 | +164 582 | -6 541 |

Spanne über die Varianten (ohne weggelassene Feature-Gruppen und ohne die größere Position): +28 269 bis +209 419 €.
Ein einzelnes Modell landet je nach Zufallsstartwert bei +35 233 bis +145 396 € (t 0,45 bis 1,90). So groß ist das Schätzrauschen, bevor irgendeine Designentscheidung ins Spiel kommt; deshalb mittelt das Hauptmodell fünf Startwerte.
Mittel über fünf Startwerte: 0–4 (Hauptmodell): +156 016 € (t 1,99), 5–9: +152 649 € (t 1,70), 10–14: +158 041 € (t 1,74).

### Was ein Prognosefehler kostet (ex post)

| Fehler (Ist − ÜNB-DA), je GW | €/MWh Spread | t | gekappt ±200 | t | 00-06 | 06-10 | 10-16 | 16-20 | 20-24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Konstante | +4,67 | 3,3 | +2,55 | 2,9 | +4,72 | +4,97 | +8,32 | +1,21 | +10,01 |
| Solar | -8,44 | -6,7 | -8,19 | -14,1 | – | -11,72 | -8,15 | -7,53 | – |
| Wind an Land | -4,22 | -2,1 | -5,21 | -6,6 | -6,07 | -6,96 | +3,40 | -7,39 | -11,07 |
| Wind auf See | -6,99 | -3,1 | -6,00 | -5,6 | -9,43 | -9,53 | -4,29 | -10,17 | -9,04 |
| Last | +0,85 | 1,5 | +0,24 | 0,8 | -0,40 | -0,69 | +1,43 | +2,60 | -0,42 |

n = 41 380 Viertelstunden, R² = 0,03, gekappt 0,12. t mit Newey-West-Standardfehlern (Lags: ein Tag). „Gekappt“: Spread auf ±200 €/MWh begrenzt, damit wenige Preisspitzen die Schätzung nicht dominieren. Spalten rechts: getrennte Regressionen je Tageszeit (ungekappt); „–“: Fehler schwankt dort zu wenig (Standardabweichung unter 250 MW) für eine sinnvolle Steigung.

### Stimmen die Zeitstempel der Wetterdaten?

Der Lookahead-Test prüft, dass der Code jedes `available_at` respektiert. Ob die Stempel selbst stimmen, lässt sich prüfen, wo das Dataset beide Arten von Prognosen hat: Archivwerte („Tag 1“ = mindestens 24 h alt, „Tag 2“ = 48 h) und vollständige Läufe (nachgeladen oder live mitgeschnitten).

| Wettermodell | Gültigkeitszeiten | Archivwert | Werte geprüft | genau einem Lauf zuzuordnen | Vorlauf dieses Laufs (min / Median / max) | frischer als behauptet |
|---|---|---|---:|---:|---:|---:|
| icon_eu | 2026-04-05 bis 2026-11-30 | Tag 1 (behauptet ≥ 24 h) | 92 160 | 79 453 | 24 / 27 / 33 h | 0 |
| icon_eu | 2026-04-05 bis 2026-11-30 | Tag 2 (behauptet ≥ 48 h) | 92 160 | 66 716 | 45 / 50 / 53 h | 145 |
| ecmwf_ifs | 2025-10-01 bis 2026-11-30 | Tag 1 (behauptet ≥ 24 h) | 163 584 | 131 474 | 18 / 27 / 71 h | 6 |
| ecmwf_ifs | 2025-10-01 bis 2026-11-30 | Tag 2 (behauptet ≥ 48 h) | 163 584 | 128 005 | 29 / 51 / 71 h | 7 |

Ein Archivwert gilt als zugeordnet, wenn er in allen Variablen, die beide Datenarten haben, exakt einem einzigen vollständigen Lauf gleicht. „Frischer als behauptet“ zählt Werte aus einem Lauf mit kürzerem Vorlauf als angegeben. Verglichen wird fast nur mit nachgeladenen Läufen, denn das Archiv endet, kurz nachdem der Live-Mitschnitt beginnt. Die live mitgeschnittenen Läufe liefern dafür die gemessene Veröffentlichungszeit.
Gemessen: icon_eu 2,8 bis 5,8 h nach Laufstart (522 Läufe; das Archiv setzt 4,5 h an); ecmwf_ifs 6,0 bis 8,2 h nach Laufstart (270 Läufe; das Archiv setzt 8,5 h an).


<sub>Gerechnet am 2026-12-06 06:06 UTC, Code ae8da75, Wetterdaten akderekaan/de-power-forecast-data @ fde96e730ee0.</sub>
