# Backtest-Report

Alle Zahlen im Detail. Die Kurzfassung steht im [README](../README.md).

Testzeitraum 2026-01-01 bis 2026-11-27 (331 Tage, walk-forward, jeder Monat out-of-sample). Position 10 MW je gehandelter Viertelstunde, Einstieg zum Day-Ahead-Preis, Ausstieg bewertet zum ID-AEP (Benchmark, kein handelbarer Preis). Kosten: 0,25 €/MWh je Seite, 1,0 €/MWh Slippage beim Ausstieg, 10 €/MWh Strafe, wenn der ID-AEP fehlt.

**Urteil nach dem vorab festgelegten Kriterium** (das Modell zählt nur, wenn es jede Baseline im Tages-PnL mit t > 2 schlägt): **nicht erfüllt**. Geschlagen: Immer short (t 3,35). Nicht geschlagen: Immer long (t -0,37), Vorzeichen je Viertelstunde (28 T) (t 0,72), Letztes bekanntes Vorzeichen (t 0,80).

- **Gewinnschwelle der Ausführung:** Das Modell verdient +3,88 €/MWh netto bei 1,0 €/MWh Slippage. Kostet der Ausstieg mehr als 4,9 €/MWh gegenüber dem ID-AEP, ist der Gewinn weg. Ob echte Ausführung das schafft, kann dieser Backtest nicht zeigen: Der ID-AEP ist ein Index, kein Preis, zu dem man handeln kann.
- **Long gegen Short:** long +175 531 € auf 25 658 MWh, short -22 718 € auf 13 678 MWh.
- **Spitzen:** ohne die 10 besten Tage bleiben -2 430 € von +152 813 €.

![PnL](pnl.png)

| Strategie | Netto € | €/MWh | MWh | Treffer | Sharpe (ann.) | t (HAC) | Max. Drawdown € | Schlechtester Tag € | ID-AEP fehlte |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Modell** | +152 813 | +3,88 | 39 335 | 50 % | 1,99 | 1,91 | -64 250 | -30 705 | 0 |
| Immer long | +209 615 | +2,64 | 79 440 | 44 % | 1,80 | 1,43 | -129 624 | -48 138 | 0 |
| Immer short | -447 935 | -5,64 | 79 440 | 50 % | -3,85 | -3,06 | -490 198 | -30 949 | 0 |
| Vorzeichen je Viertelstunde (28 T) | +91 167 | +1,15 | 79 440 | 48 % | 1,16 | 1,03 | -57 401 | -44 370 | 0 |
| Letztes bekanntes Vorzeichen | +64 203 | +0,81 | 79 422 | 49 % | 0,75 | 0,72 | -66 427 | -27 745 | 0 |

**Modell minus Baseline**, Tages-PnL (t > 2: Vorsprung jenseits von Rauschen):

| gegen | Ø €/Tag | t (HAC) | Ø €/Tag, Spread gekappt ±200 | t |
|---|---:|---:|---:|---:|
| Immer long | -171,6 | -0,37 | +414,2 | 1,22 |
| Immer short | +1 815,0 | 3,35 | +1 226,4 | 3,68 |
| Vorzeichen je Viertelstunde (28 T) | +186,2 | 0,72 | +355,3 | 1,88 |
| Letztes bekanntes Vorzeichen | +267,7 | 0,80 | +498,8 | 2,60 |

**Spike-Abhängigkeit**: Netto-PnL in €, wenn der Spread auf ±X €/MWh begrenzt wäre (t in Klammern). Was unter der Kappung verschwindet, kam aus wenigen Preisspitzen.

| Strategie | ungekappt | davon 10 größte Viertelstunden | ohne die 10 besten Tage | ±500 | ±200 | ±100 |
|---|---:|---:|---:|---:|---:|---:|
| Modell | +152 813 | -8 519 | -2 430 | +163 048 (3,0) | +152 364 (3,3) | +118 995 (3,0) |
| Immer long | +209 615 | +33 512 | -13 456 | +107 446 (0,9) | +15 249 (0,1) | -82 341 (-0,9) |
| Immer short | -447 935 | -33 587 | -583 360 | -345 766 (-3,0) | -253 569 (-2,5) | -155 979 (-1,8) |
| Vorzeichen je Viertelstunde (28 T) | +91 167 | +33 512 | -56 652 | +45 477 (0,8) | +34 766 (0,7) | +9 997 (0,2) |
| Letztes bekanntes Vorzeichen | +64 203 | +44 228 | -122 623 | +9 493 (0,2) | -12 739 (-0,3) | -25 710 (-0,7) |

**Kostenempfindlichkeit**: Netto-PnL in € bei Slippage (€/MWh gegenüber dem ID-AEP) von

| Strategie | 0,0 | 1,0 | 2,0 | 5,0 | Gewinnschwelle €/MWh |
|---|---:|---:|---:|---:|---:|
| Modell | +192 148 | +152 813 | +113 478 | -4 527 | 4,9 |
| Immer long | +289 055 | +209 615 | +130 175 | -108 145 | 3,6 |
| Immer short | -368 495 | -447 935 | -527 375 | -765 695 | – (verliert schon ohne Slippage) |
| Vorzeichen je Viertelstunde (28 T) | +170 607 | +91 167 | +11 727 | -226 593 | 2,1 |
| Letztes bekanntes Vorzeichen | +143 625 | +64 203 | -15 220 | -253 487 | 1,8 |

**Long- und Short-Seite** (netto €, in Klammern MWh)

| Strategie | long | short |
|---|---:|---:|
| Modell | +175 531 (25 658) | -22 718 (13 678) |
| Immer long | +209 615 (79 440) | +0 (0) |
| Immer short | +0 (0) | -447 935 (79 440) |
| Vorzeichen je Viertelstunde (28 T) | +195 492 (49 372) | -104 326 (30 068) |
| Letztes bekanntes Vorzeichen | +200 112 (37 415) | -135 909 (42 008) |

**Modell je Monat**

| Monat | Netto € | MWh | Schwelle €/MWh | Trainingstage |
|---|---:|---:|---:|---:|
| 2026-01 | -4 475 | 132 | 30 | 90 |
| 2026-02 | -1 134 | 100 | 30 | 121 |
| 2026-03 | +15 898 | 1 958 | 15 | 149 |
| 2026-04 | -9 435 | 2 905 | 10 | 180 |
| 2026-05 | +15 966 | 3 882 | 10 | 210 |
| 2026-06 | +28 459 | 5 188 | 5 | 241 |
| 2026-07 | +33 828 | 5 405 | 5 | 271 |
| 2026-08 | +10 725 | 6 455 | 2 | 302 |
| 2026-09 | +69 169 | 6 232 | 2 | 333 |
| 2026-10 | -5 182 | 6 738 | 2 | 363 |
| 2026-11 | -1 007 | 340 | 30 | 394 |

### Robustheit: alle getesteten Varianten

Gleicher Walk-forward, gleiche Kosten. Vor dem ersten Backtest auf echten Daten stand nur die erste Version fest (erste Zeile). Danach wurde das Hauptmodell dreimal geändert: Lastprognose entfernt (Zeitstempel nicht belegbar), Mittel aus fünf Startwerten (ein Einzel-Fit hing stark am Startwert), Handelsschwelle nie unter den Round-trip-Kosten. Keine der Änderungen hat den PnL im Test gesenkt. Alle anderen Varianten kamen danach, und alle stehen hier, auch die schlechten. Die beste Zeile zur Strategie zu erklären wäre Anpassung an den Testzeitraum: Die Tabelle zeigt, wie unsicher die Hauptzahl ist.

| Variante | Netto € | €/MWh | t | Spread gekappt ±200: Netto € (t) | t gegen Vorzeichen je Viertelstunde | Long € | Short € |
|---|---:|---:|---:|---:|---:|---:|---:|
| _Hauptmodell_ | | | | | | | |
| **erste Version, vor dem ersten Backtest festgelegt (mit Lastprognose, ein einzelnes Modell, Startwert 0, Schwelle 0 erlaubt)** | +100 865 | +2,44 | 1,21 | +137 390 (3,0) | 0,10 | +120 097 | -19 232 |
| **Hauptmodell: ohne Lastprognose, Mittel aus fünf Startwerten, Schwelle mindestens 2 €/MWh** | +152 813 | +3,88 | 1,91 | +152 364 (3,3) | 0,72 | +175 531 | -22 718 |
| _Datenstand_ | | | | | | | |
| mit Lastprognose | +131 417 | +3,33 | 1,56 | +164 575 (3,6) | 0,43 | +133 848 | -2 432 |
| Wetter nur so frisch wie im Archiv (vollständige Läufe auf dessen Vorlaufzeiten 24–29 h und 48–53 h zurückgeschnitten) | +95 344 | +2,18 | 1,46 | +112 131 (2,7) | 0,04 | +137 671 | -42 327 |
| ohne MW-Features (keine installierte Leistung) | +183 115 | +4,67 | 2,42 | +130 818 (2,9) | 1,18 | +178 682 | +4 433 |
| _Entscheidungsregel_ | | | | | | | |
| Schwelle 0 erlaubt (Regel bis 9. Oktober 2026) | +152 813 | +3,88 | 1,91 | +152 364 (3,3) | 0,72 | +175 531 | -22 718 |
| feste Schwelle 2 €/MWh, nichts gewählt | +22 949 | +0,33 | 0,19 | +85 114 (1,1) | -0,55 | +144 235 | -121 286 |
| Schwelle auf 56 statt 28 Tagen gewählt | +86 424 | +2,03 | 0,94 | +114 695 (2,1) | -0,05 | +118 991 | -32 567 |
| Schwelle auf allen bisherigen Out-of-sample-Tagen gewählt | +101 179 | +6,46 | 1,78 | +88 301 (3,0) | 0,11 | +102 762 | -1 583 |
| getrennte Schwellen für long und short, „nie“ erlaubt | +99 481 | +2,45 | 1,21 | +94 245 (2,1) | 0,11 | +145 263 | -45 781 |
| Größe nach Signalstärke (10–20 MW) | +264 489 | +3,33 | 1,58 | +278 447 (3,1) | 1,22 | +303 072 | -38 583 |
| _Modell_ | | | | | | | |
| Median- statt Quadratverlust | -24 578 | -0,59 | -0,41 | +68 364 (1,6) | -1,02 | +69 721 | -94 299 |
| stärker reguliert (150 Bäume, ≥ 500 Viertelstunden je Blatt) | +139 520 | +3,13 | 2,09 | +152 687 (3,7) | 0,52 | +185 382 | -45 862 |
| Trainingsziel hart auf ±100 €/MWh gekappt | +139 770 | +3,92 | 1,92 | +127 707 (3,1) | 0,54 | +161 146 | -21 376 |
| Mittel aus 5 Modellen auf Tages-Bootstraps | +99 018 | +2,95 | 1,15 | +131 794 (3,2) | 0,09 | +122 383 | -23 365 |
| zweistufig: ÜNB-Prognosefehler vorhersagen, dann in € umrechnen | +45 123 | +2,14 | 0,62 | +48 227 (1,1) | -0,57 | +51 463 | -6 340 |
| _Feature-Gruppe weggelassen_ | | | | | | | |
| ohne Wetter | -65 617 | -2,92 | -1,09 | +27 941 (1,0) | -1,65 | -10 006 | -55 612 |
| ohne Spread-Historie | +164 076 | +3,80 | 2,03 | +144 383 (3,2) | 0,87 | +183 091 | -19 015 |
| ohne Day-Ahead-Preise des Vortags | +155 024 | +3,95 | 2,12 | +95 207 (2,2) | 0,73 | +184 652 | -29 629 |
| _Startmonat_ | | | | | | | |
| Test ab Dezember 2025 (59 statt 60 Trainingstage verlangt) (2025-12-01 bis 2026-11-27) | +131 113 | +3,04 | 1,60 | +134 922 (2,8) | 0,71 | +166 698 | -35 585 |
| _Zufallsstartwert_ | | | | | | | |
| ein einzelnes Modell statt des Mittels, Startwert 0 | +149 964 | +4,31 | 2,15 | +105 802 (2,8) | 0,66 | +180 672 | -30 707 |
| ein einzelnes Modell statt des Mittels, Startwert 1 | +114 353 | +2,71 | 1,35 | +136 858 (3,1) | 0,27 | +133 684 | -19 331 |
| ein einzelnes Modell statt des Mittels, Startwert 2 | +101 586 | +2,18 | 1,27 | +121 691 (2,6) | 0,11 | +153 046 | -51 460 |
| ein einzelnes Modell statt des Mittels, Startwert 3 | +121 616 | +2,83 | 1,68 | +128 734 (2,9) | 0,35 | +161 827 | -40 211 |
| ein einzelnes Modell statt des Mittels, Startwert 4 | +99 957 | +2,91 | 1,27 | +133 671 (3,3) | 0,10 | +125 057 | -25 100 |
| Mittel über die Startwerte 5–9 | +129 044 | +3,11 | 1,47 | +141 254 (3,1) | 0,45 | +144 841 | -15 797 |
| Mittel über die Startwerte 10–14 | +147 858 | +3,43 | 1,68 | +150 943 (3,4) | 0,68 | +155 687 | -7 828 |

Spanne über die Varianten (ohne weggelassene Feature-Gruppen und ohne die größere Position): -24 578 bis +183 115 €.
Ein einzelnes Modell landet je nach Zufallsstartwert bei +99 957 bis +149 964 € (t 1,27 bis 2,15). So groß ist das Schätzrauschen, bevor irgendeine Designentscheidung ins Spiel kommt; deshalb mittelt das Hauptmodell fünf Startwerte.
Mittel über fünf Startwerte: 0–4 (Hauptmodell): +152 813 € (t 1,91), 5–9: +129 044 € (t 1,47), 10–14: +147 858 € (t 1,68).

### Was ein Prognosefehler kostet (ex post)

| Fehler (Ist − ÜNB-DA), je GW | €/MWh Spread | t | gekappt ±200 | t | 00-06 | 06-10 | 10-16 | 16-20 | 20-24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Konstante | +4,92 | 3,5 | +2,62 | 3,1 | +4,77 | +5,11 | +8,38 | +2,39 | +10,13 |
| Solar | -8,49 | -6,8 | -8,23 | -14,2 | – | -11,82 | -8,20 | -7,72 | – |
| Wind an Land | -4,27 | -2,1 | -5,24 | -6,6 | -6,08 | -7,01 | +3,42 | -7,71 | -11,12 |
| Wind auf See | -7,02 | -3,1 | -5,89 | -5,3 | -9,45 | -9,27 | -4,18 | -10,77 | -9,12 |
| Last | +0,83 | 1,4 | +0,16 | 0,6 | -0,35 | -0,74 | +1,42 | +2,58 | -0,43 |

n = 40 708 Viertelstunden, R² = 0,03, gekappt 0,13. t mit Newey-West-Standardfehlern (Lags: ein Tag). „Gekappt“: Spread auf ±200 €/MWh begrenzt, damit wenige Preisspitzen die Schätzung nicht dominieren. Spalten rechts: getrennte Regressionen je Tageszeit (ungekappt); „–“: Fehler schwankt dort zu wenig (Standardabweichung unter 250 MW) für eine sinnvolle Steigung.

### Stimmen die Zeitstempel der Wetterdaten?

Der Lookahead-Test prüft, dass der Code jedes `available_at` respektiert. Ob die Stempel selbst stimmen, lässt sich prüfen, wo das Dataset beide Arten von Prognosen hat: Archivwerte („Tag 1“ = mindestens 24 h alt, „Tag 2“ = 48 h) und vollständige Läufe (nachgeladen oder live mitgeschnitten).

| Wettermodell | Gültigkeitszeiten | Archivwert | Werte geprüft | genau einem Lauf zuzuordnen | Vorlauf dieses Laufs (min / Median / max) | frischer als behauptet |
|---|---|---|---:|---:|---:|---:|
| icon_eu | 2026-04-05 bis 2026-10-31 | Tag 1 (behauptet ≥ 24 h) | 80 640 | 79 272 | 24 / 27 / 33 h | 0 |
| icon_eu | 2026-04-05 bis 2026-10-31 | Tag 2 (behauptet ≥ 48 h) | 80 640 | 66 706 | 45 / 50 / 53 h | 140 |
| ecmwf_ifs | 2025-10-01 bis 2026-10-31 | Tag 1 (behauptet ≥ 24 h) | 152 064 | 120 739 | 18 / 27 / 71 h | 6 |
| ecmwf_ifs | 2025-10-01 bis 2026-10-31 | Tag 2 (behauptet ≥ 48 h) | 152 064 | 117 259 | 29 / 51 / 71 h | 7 |

Ein Archivwert gilt als zugeordnet, wenn er in allen Variablen, die beide Datenarten haben, exakt einem einzigen vollständigen Lauf gleicht. „Frischer als behauptet“ zählt Werte aus einem Lauf mit kürzerem Vorlauf als angegeben. Verglichen wird fast nur mit nachgeladenen Läufen, denn das Archiv endet, kurz nachdem der Live-Mitschnitt beginnt. Die live mitgeschnittenen Läufe liefern dafür die gemessene Veröffentlichungszeit.
Gemessen: icon_eu 2,9 bis 4,3 h nach Laufstart (480 Läufe; das Archiv setzt 4,5 h an); ecmwf_ifs 6,0 bis 8,2 h nach Laufstart (242 Läufe; das Archiv setzt 8,5 h an).


<sub>Gerechnet am 2026-11-29 06:06 UTC, Code f29cb89, Wetterdaten akderekaan/de-power-forecast-data @ 1bedbcdd1f53.</sub>
