# Backtest-Report

Alle Zahlen im Detail. Die Kurzfassung steht im [README](../README.md).

Testzeitraum 2026-01-01 bis 2026-11-29 (333 Tage, walk-forward, jeder Monat out-of-sample). Position 10 MW je gehandelter Viertelstunde, Einstieg zum Day-Ahead-Preis, Ausstieg bewertet zum ID-AEP (Benchmark, kein handelbarer Preis). Kosten: 0,25 €/MWh je Seite, 1,0 €/MWh Slippage beim Ausstieg, 10 €/MWh Strafe, wenn der ID-AEP fehlt.

**Urteil nach dem vorab festgelegten Kriterium** (das Modell zählt nur, wenn es jede Baseline im Tages-PnL mit t > 2 schlägt): **nicht erfüllt**. Geschlagen: Immer short (t 3,35). Nicht geschlagen: Immer long (t -0,49), Vorzeichen je Viertelstunde (28 T) (t 0,66), Letztes bekanntes Vorzeichen (t 0,72).

- **Gewinnschwelle der Ausführung:** Das Modell verdient +3,63 €/MWh netto bei 1,0 €/MWh Slippage. Kostet der Ausstieg mehr als 4,6 €/MWh gegenüber dem ID-AEP, ist der Gewinn weg. Ob echte Ausführung das schafft, kann dieser Backtest nicht zeigen: Der ID-AEP ist ein Index, kein Preis, zu dem man handeln kann.
- **Long gegen Short:** long +168 189 € auf 26 128 MWh, short -23 542 € auf 13 685 MWh.
- **Spitzen:** ohne die 10 besten Tage bleiben -11 000 € von +144 647 €.

![PnL](pnl.png)

| Strategie | Netto € | €/MWh | MWh | Treffer | Sharpe (ann.) | t (HAC) | Max. Drawdown € | Schlechtester Tag € | ID-AEP fehlte |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Modell** | +144 647 | +3,63 | 39 812 | 50 % | 1,88 | 1,79 | -70 120 | -31 002 | 0 |
| Immer long | +219 843 | +2,75 | 79 920 | 45 % | 1,88 | 1,50 | -129 624 | -48 138 | 0 |
| Immer short | -459 603 | -5,75 | 79 920 | 50 % | -3,94 | -3,14 | -490 198 | -30 949 | 0 |
| Vorzeichen je Viertelstunde (28 T) | +88 522 | +1,11 | 79 920 | 48 % | 1,12 | 1,00 | -57 401 | -44 370 | 0 |
| Letztes bekanntes Vorzeichen | +64 751 | +0,81 | 79 902 | 49 % | 0,75 | 0,73 | -66 427 | -27 745 | 0 |

**Modell minus Baseline**, Tages-PnL (t > 2: Vorsprung jenseits von Rauschen):

| gegen | Ø €/Tag | t (HAC) | Ø €/Tag, Spread gekappt ±200 | t |
|---|---:|---:|---:|---:|
| Immer long | -225,8 | -0,49 | +330,8 | 0,98 |
| Immer short | +1 814,6 | 3,35 | +1 203,8 | 3,64 |
| Vorzeichen je Viertelstunde (28 T) | +168,5 | 0,66 | +310,8 | 1,65 |
| Letztes bekanntes Vorzeichen | +239,9 | 0,72 | +443,9 | 2,34 |

**Spike-Abhängigkeit**: Netto-PnL in €, wenn der Spread auf ±X €/MWh begrenzt wäre (t in Klammern). Was unter der Kappung verschwindet, kam aus wenigen Preisspitzen.

| Strategie | ungekappt | davon 10 größte Viertelstunden | ohne die 10 besten Tage | ±500 | ±200 | ±100 |
|---|---:|---:|---:|---:|---:|---:|
| Modell | +144 647 | -8 519 | -11 000 | +150 791 (2,8) | +135 618 (2,9) | +102 468 (2,6) |
| Immer long | +219 843 | +33 512 | -3 229 | +117 673 (1,0) | +25 476 (0,2) | -73 228 (-0,8) |
| Immer short | -459 603 | -33 587 | -595 028 | -357 433 (-3,1) | -265 236 (-2,6) | -166 532 (-1,9) |
| Vorzeichen je Viertelstunde (28 T) | +88 522 | +33 512 | -59 297 | +42 832 (0,7) | +32 121 (0,6) | +6 933 (0,1) |
| Letztes bekanntes Vorzeichen | +64 751 | +44 228 | -122 074 | +10 042 (0,2) | -12 191 (-0,3) | -25 180 (-0,7) |

**Kostenempfindlichkeit**: Netto-PnL in € bei Slippage (€/MWh gegenüber dem ID-AEP) von

| Strategie | 0,0 | 1,0 | 2,0 | 5,0 | Gewinnschwelle €/MWh |
|---|---:|---:|---:|---:|---:|
| Modell | +184 459 | +144 647 | +104 834 | -14 603 | 4,6 |
| Immer long | +299 763 | +219 843 | +139 923 | -99 837 | 3,8 |
| Immer short | -379 683 | -459 603 | -539 523 | -779 283 | – (verliert schon ohne Slippage) |
| Vorzeichen je Viertelstunde (28 T) | +168 442 | +88 522 | +8 602 | -231 158 | 2,1 |
| Letztes bekanntes Vorzeichen | +144 653 | +64 751 | -15 152 | -254 859 | 1,8 |

**Long- und Short-Seite** (netto €, in Klammern MWh)

| Strategie | long | short |
|---|---:|---:|
| Modell | +168 189 (26 128) | -23 542 (13 685) |
| Immer long | +219 843 (79 920) | +0 (0) |
| Immer short | +0 (0) | -459 603 (79 920) |
| Vorzeichen je Viertelstunde (28 T) | +199 719 (49 562) | -111 197 (30 358) |
| Letztes bekanntes Vorzeichen | +205 953 (37 592) | -141 203 (42 310) |

**Modell je Monat**

| Monat | Netto € | MWh | Schwelle €/MWh | Trainingstage |
|---|---:|---:|---:|---:|
| 2026-01 | -4 475 | 132 | 30 | 90 |
| 2026-02 | -994 | 98 | 30 | 121 |
| 2026-03 | +8 403 | 1 068 | 20 | 149 |
| 2026-04 | -9 769 | 2 905 | 10 | 180 |
| 2026-05 | +18 387 | 3 900 | 10 | 210 |
| 2026-06 | +35 530 | 5 288 | 5 | 241 |
| 2026-07 | +32 871 | 6 620 | 2 | 271 |
| 2026-08 | +11 654 | 6 480 | 2 | 302 |
| 2026-09 | +68 200 | 6 230 | 2 | 333 |
| 2026-10 | -12 685 | 6 758 | 2 | 363 |
| 2026-11 | -2 476 | 335 | 30 | 394 |

### Robustheit: alle getesteten Varianten

Gleicher Walk-forward, gleiche Kosten. Vor dem ersten Backtest auf echten Daten stand nur die erste Version fest (erste Zeile). Danach wurde das Hauptmodell dreimal geändert: Lastprognose entfernt (Zeitstempel nicht belegbar), Mittel aus fünf Startwerten (ein Einzel-Fit hing stark am Startwert), Handelsschwelle nie unter den Round-trip-Kosten. Keine der Änderungen hat den PnL im Test gesenkt. Alle anderen Varianten kamen danach, und alle stehen hier, auch die schlechten. Die beste Zeile zur Strategie zu erklären wäre Anpassung an den Testzeitraum: Die Tabelle zeigt, wie unsicher die Hauptzahl ist.

| Variante | Netto € | €/MWh | t | Spread gekappt ±200: Netto € (t) | t gegen Vorzeichen je Viertelstunde | Long € | Short € |
|---|---:|---:|---:|---:|---:|---:|---:|
| _Hauptmodell_ | | | | | | | |
| **erste Version, vor dem ersten Backtest festgelegt (mit Lastprognose, ein einzelnes Modell, Startwert 0, Schwelle 0 erlaubt)** | +57 425 | +1,35 | 0,75 | +110 022 (2,5) | -0,32 | +86 860 | -29 434 |
| **Hauptmodell: ohne Lastprognose, Mittel aus fünf Startwerten, Schwelle mindestens 2 €/MWh** | +144 647 | +3,63 | 1,79 | +135 618 (2,9) | 0,66 | +168 189 | -23 542 |
| _Datenstand_ | | | | | | | |
| mit Lastprognose | +132 639 | +3,20 | 1,60 | +155 865 (3,3) | 0,47 | +147 391 | -14 752 |
| Wetter nur so frisch wie im Archiv (vollständige Läufe auf dessen Vorlaufzeiten 24–29 h und 48–53 h zurückgeschnitten) | +94 807 | +2,18 | 1,44 | +112 922 (2,8) | 0,07 | +136 397 | -41 589 |
| ohne MW-Features (keine installierte Leistung) | +183 012 | +4,66 | 2,42 | +130 714 (2,9) | 1,22 | +178 682 | +4 329 |
| _Entscheidungsregel_ | | | | | | | |
| Schwelle 0 erlaubt (Regel bis 9. Oktober 2026) | +139 113 | +3,33 | 1,76 | +129 904 (2,8) | 0,60 | +176 612 | -37 499 |
| feste Schwelle 2 €/MWh, nichts gewählt | +480 | +0,01 | 0,00 | +61 469 (0,8) | -0,72 | +135 781 | -135 301 |
| Schwelle auf 56 statt 28 Tagen gewählt | +66 785 | +1,55 | 0,72 | +97 876 (1,8) | -0,22 | +117 585 | -50 800 |
| Schwelle auf allen bisherigen Out-of-sample-Tagen gewählt | +77 296 | +4,85 | 1,33 | +69 144 (2,2) | -0,12 | +93 566 | -16 270 |
| getrennte Schwellen für long und short, „nie“ erlaubt | +118 865 | +3,00 | 1,45 | +102 095 (2,3) | 0,41 | +142 640 | -23 775 |
| Größe nach Signalstärke (10–20 MW) | +242 688 | +3,09 | 1,44 | +248 711 (2,8) | 1,08 | +292 495 | -49 807 |
| _Modell_ | | | | | | | |
| Median- statt Quadratverlust | -30 239 | -0,76 | -0,50 | +60 477 (1,4) | -1,04 | +65 529 | -95 768 |
| stärker reguliert (150 Bäume, ≥ 500 Viertelstunden je Blatt) | +139 230 | +3,19 | 2,09 | +152 457 (3,7) | 0,55 | +184 532 | -45 302 |
| Trainingsziel hart auf ±100 €/MWh gekappt | +124 067 | +3,53 | 1,79 | +131 699 (3,2) | 0,39 | +142 403 | -18 336 |
| Mittel aus 5 Modellen auf Tages-Bootstraps | +100 475 | +2,82 | 1,15 | +125 092 (3,0) | 0,15 | +137 253 | -36 777 |
| zweistufig: ÜNB-Prognosefehler vorhersagen, dann in € umrechnen | +37 865 | +1,76 | 0,52 | +41 192 (0,9) | -0,62 | +51 268 | -13 403 |
| _Feature-Gruppe weggelassen_ | | | | | | | |
| ohne Wetter | -65 617 | -2,92 | -1,09 | +27 941 (1,0) | -1,62 | -10 006 | -55 612 |
| ohne Spread-Historie | +168 315 | +3,88 | 2,12 | +149 525 (3,3) | 0,98 | +178 879 | -10 564 |
| ohne Day-Ahead-Preise des Vortags | +121 418 | +3,11 | 1,66 | +87 846 (2,0) | 0,44 | +153 123 | -31 704 |
| _Startmonat_ | | | | | | | |
| Test ab Dezember 2025 (59 statt 60 Trainingstage verlangt) (2025-12-01 bis 2026-11-29) | +122 946 | +2,82 | 1,49 | +118 176 (2,4) | 0,64 | +159 355 | -36 409 |
| _Zufallsstartwert_ | | | | | | | |
| ein einzelnes Modell statt des Mittels, Startwert 0 | +140 360 | +4,05 | 1,92 | +100 914 (2,6) | 0,56 | +181 395 | -41 035 |
| ein einzelnes Modell statt des Mittels, Startwert 1 | +108 127 | +2,57 | 1,30 | +127 993 (3,0) | 0,23 | +130 089 | -21 962 |
| ein einzelnes Modell statt des Mittels, Startwert 2 | +129 869 | +2,75 | 1,66 | +134 603 (2,9) | 0,49 | +153 709 | -23 840 |
| ein einzelnes Modell statt des Mittels, Startwert 3 | +114 836 | +2,66 | 1,55 | +123 391 (2,7) | 0,29 | +160 619 | -45 783 |
| ein einzelnes Modell statt des Mittels, Startwert 4 | +55 116 | +1,50 | 0,68 | +107 086 (2,6) | -0,37 | +115 630 | -60 514 |
| Mittel über die Startwerte 5–9 | +125 586 | +2,75 | 1,44 | +145 089 (3,2) | 0,44 | +146 619 | -21 033 |
| Mittel über die Startwerte 10–14 | +154 759 | +3,75 | 1,75 | +158 417 (3,4) | 0,80 | +153 567 | +1 192 |

Spanne über die Varianten (ohne weggelassene Feature-Gruppen und ohne die größere Position): -30 239 bis +183 012 €.
Ein einzelnes Modell landet je nach Zufallsstartwert bei +55 116 bis +140 360 € (t 0,68 bis 1,92). So groß ist das Schätzrauschen, bevor irgendeine Designentscheidung ins Spiel kommt; deshalb mittelt das Hauptmodell fünf Startwerte.
Mittel über fünf Startwerte: 0–4 (Hauptmodell): +144 647 € (t 1,79), 5–9: +125 586 € (t 1,44), 10–14: +154 759 € (t 1,75).

### Was ein Prognosefehler kostet (ex post)

| Fehler (Ist − ÜNB-DA), je GW | €/MWh Spread | t | gekappt ±200 | t | 00-06 | 06-10 | 10-16 | 16-20 | 20-24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Konstante | +4,96 | 3,5 | +2,70 | 3,2 | +4,79 | +5,15 | +8,44 | +2,49 | +10,13 |
| Solar | -8,50 | -6,8 | -8,24 | -14,2 | – | -11,82 | -8,21 | -7,71 | – |
| Wind an Land | -4,27 | -2,1 | -5,24 | -6,7 | -6,09 | -6,99 | +3,41 | -7,71 | -11,09 |
| Wind auf See | -7,01 | -3,1 | -5,89 | -5,3 | -9,47 | -9,25 | -4,17 | -10,70 | -9,14 |
| Last | +0,84 | 1,5 | +0,18 | 0,7 | -0,33 | -0,73 | +1,41 | +2,63 | -0,41 |

n = 40 898 Viertelstunden, R² = 0,03, gekappt 0,13. t mit Newey-West-Standardfehlern (Lags: ein Tag). „Gekappt“: Spread auf ±200 €/MWh begrenzt, damit wenige Preisspitzen die Schätzung nicht dominieren. Spalten rechts: getrennte Regressionen je Tageszeit (ungekappt); „–“: Fehler schwankt dort zu wenig (Standardabweichung unter 250 MW) für eine sinnvolle Steigung.

### Stimmen die Zeitstempel der Wetterdaten?

Der Lookahead-Test prüft, dass der Code jedes `available_at` respektiert. Ob die Stempel selbst stimmen, lässt sich prüfen, wo das Dataset beide Arten von Prognosen hat: Archivwerte („Tag 1“ = mindestens 24 h alt, „Tag 2“ = 48 h) und vollständige Läufe (nachgeladen oder live mitgeschnitten).

| Wettermodell | Gültigkeitszeiten | Archivwert | Werte geprüft | genau einem Lauf zuzuordnen | Vorlauf dieses Laufs (min / Median / max) | frischer als behauptet |
|---|---|---|---:|---:|---:|---:|
| icon_eu | 2026-04-05 bis 2026-10-31 | Tag 1 (behauptet ≥ 24 h) | 80 640 | 79 272 | 24 / 27 / 33 h | 0 |
| icon_eu | 2026-04-05 bis 2026-10-31 | Tag 2 (behauptet ≥ 48 h) | 80 640 | 66 706 | 45 / 50 / 53 h | 140 |
| ecmwf_ifs | 2025-10-01 bis 2026-10-31 | Tag 1 (behauptet ≥ 24 h) | 152 064 | 120 739 | 18 / 27 / 71 h | 6 |
| ecmwf_ifs | 2025-10-01 bis 2026-10-31 | Tag 2 (behauptet ≥ 48 h) | 152 064 | 117 259 | 29 / 51 / 71 h | 7 |

Ein Archivwert gilt als zugeordnet, wenn er in allen Variablen, die beide Datenarten haben, exakt einem einzigen vollständigen Lauf gleicht. „Frischer als behauptet“ zählt Werte aus einem Lauf mit kürzerem Vorlauf als angegeben. Verglichen wird fast nur mit nachgeladenen Läufen, denn das Archiv endet, kurz nachdem der Live-Mitschnitt beginnt. Die live mitgeschnittenen Läufe liefern dafür die gemessene Veröffentlichungszeit.
Gemessen: icon_eu 2,9 bis 4,3 h nach Laufstart (492 Läufe; das Archiv setzt 4,5 h an); ecmwf_ifs 6,0 bis 8,2 h nach Laufstart (250 Läufe; das Archiv setzt 8,5 h an).


<sub>Gerechnet am 2026-12-01 06:05 UTC, Code b29d8b0, Wetterdaten akderekaan/de-power-forecast-data @ f0120d104201.</sub>
