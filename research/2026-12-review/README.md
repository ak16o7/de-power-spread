# Year-End Review 2026

Zum Jahresende wird das Modell gegen seine eigenen Schwachstellen getestet. Ausgangspunkt sind
Auffälligkeiten aus Backtest und Live-Betrieb und die Punkte, die im README unter „Grenzen“
stehen. Aus jedem Punkt folgt eine Vermutung und daraus ein konkreter Test. Jeder Test wurde
einmal gerechnet, alle Ergebnisse stehen hier, auch die schlechten. Am Modell ändert sich dadurch
nichts.

## Ausgangspunkte

1. **Die Shorts verlieren.** Im Backtest bis 29.11. verdient die Long-Seite rund +170k, die
   Short-Seite verliert rund 20k. Live lagen die Shorts an den ersten beiden Dezembertagen im
   Minus. Die Schwelle wird für beide Seiten gemeinsam auf dem Gesamtergebnis gewählt, ein
   schwacher Short-Teil kann sich also hinter guten Longs verstecken.
   Tests: nur Long, Shorts weglassen, getrennte Schwellen, Short nur dann, wenn auch eine
   Quantilprognose (80 %) unter 0 liegt.
2. **Die Prognose ist nicht kalibriert.** Im Mittel kommt nur etwa ein Viertel der
   prognostizierten Abweichung an. Gehandelt wird trotzdem auf der rohen Prognose, immer mit
   10 MW.
   Tests: Kalibrierung je Richtung (Achsenabschnitt und Steigung, nur auf Prognosen und
   Ergebnissen, die beim monatlichen Fit bekannt sind), Größe nach Signalstärke.
3. **Alle Trainingstage zählen gleich.** Das Training reicht bis Oktober 2025 zurück, ein Tag
   aus dem letzten Winter wiegt so viel wie einer von letzter Woche. Verschiebt sich der Markt,
   lernt das Modell das nur langsam.
   Tests: neue Tage stärker gewichten (Halbwertszeit 30, 60, 90, 180 Tage), nur die letzten 60,
   90 oder 180 Tage trainieren, tägliche Korrektur um den mittleren Fehler der letzten 7 bzw. 14
   bekannten Tage.
4. **Das Trainingsziel ist beschnitten.** Der Spread wird beim Training auf das 1. und 99.
   Perzentil begrenzt. Genau in diesen Rändern liegt aber ein großer Teil des PnL.
   Test: Ziel ohne Winsorizing.
5. **Wenig Fundamentaldaten.** Außer Wetter, Preisen und Kalender kennt das Modell nichts über
   die Knappheit im System: keine Last, keine Ausfälle, keine Importkapazität. Der naheliegende
   Kandidat ist die Last.
   Test: mit DA-Lastprognose, mit dem bekannten Vorbehalt beim Zeitstempel. Ausfälle und
   Grenzkapazitäten siehe „Nicht gerechnet“.

## Vorgehen

Gleicher Walk-forward, gleiche Features, Kosten und Schwellenregel wie im Backtest. Testzeitraum
01.01.–29.11.2026 (333 Tage), Wetterdaten auf der Revision des veröffentlichten Backtests
(`f0120d10`), Preise und ID-AEP am 06.12.2026 neu geladen. Damit kommt das Hauptmodell auf
+149 279 € statt +144 647 € im Backtest vom 01.12. Der Unterschied liegt nicht am Datenstand,
sondern an der pandas-Version: Gerechnet wurde hier mit pandas 3.0.2, der Backtest auf GitHub
lief mit 3.1. Mit denselben Paketversionen wie dort ergibt dieselbe Rechnung +144 470 €; die
Features unterscheiden sich zwischen den Versionen nur in der fünften Nachkommastelle. Alle
Varianten laufen in derselben Umgebung auf denselben Daten und werden Tag für Tag gegen das
Hauptmodell verglichen, t nach Newey-West wie im Report. Die Vergleiche gelten deshalb, das
absolute Niveau weicht vom veröffentlichten Backtest ab.

Zum Einordnen: Dasselbe Hauptmodell mit anderen Startwerten landet 14k bzw. 23k niedriger.
Bis 04.12. verlängert, verschiebt allein der Wechsel von pandas 3.1.2 auf 3.0.2 das Ergebnis
von +158,8k auf +207,9k; 9 % der Viertelstunden landen dabei auf der anderen Seite.
Unterschiede in dieser Größe sind Schätzrauschen. Außerdem sind es 17 Varianten auf demselben
Zeitraum. Dass die beste davon zufällig ein t um 1,3 gegen das Hauptmodell erreicht, ist zu
erwarten.

## Ergebnis

| Variante | Netto € | €/MWh | t | Max. DD € | Spread ±200 gekappt: Netto € | Short € | gegen Hauptmodell € (t) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Hauptmodell (Startwerte 0–4)** | +149 279 | 3,88 | 1,93 | −66 416 | +140 719 | −20 342 | |
| Hauptmodell, Startwerte 5–9 | +135 268 | 3,16 | 1,68 | −57 679 | +148 271 | −21 398 | −14 011 (−0,57) |
| Hauptmodell, Startwerte 10–14 | +126 226 | 3,37 | 1,65 | −65 495 | +140 062 | −24 570 | −23 053 (−0,86) |
| _Entscheidungsregel_ | | | | | | | |
| nur Long, Schwelle auf dem Long-Ergebnis gewählt | +132 964 | 4,54 | 2,15 | −40 478 | +71 971 | 0 | −16 315 (−0,30) |
| Shorts weggelassen, Schwellen unverändert | +169 620 | 6,72 | 2,60 | −23 798 | +92 323 | 0 | +20 342 (0,39) |
| getrennte Schwellen für Long und Short (stand schon im Report) | +107 396 | 2,89 | 1,64 | −32 501 | +98 587 | −26 328 | −41 883 (−1,09) |
| Kalibrierung je Richtung (Achsenabschnitt und Steigung) | +75 192 | 1,60 | 0,79 | −98 146 | +37 688 | −25 259 | −74 087 (−1,06) |
| Short nur, wenn auch das 80-%-Quantil unter 0 liegt | +134 432 | 4,32 | 2,33 | −31 331 | +83 805 | −17 083 | −14 847 (−0,31) |
| Größe nach Signalstärke, 10–20 MW (stand schon im Report) | +264 590 | 3,38 | 1,65 | −132 749 | +265 097 | −35 440 | +115 311 (1,34), doppeltes Volumen |
| _Anpassung an neue Marktphasen_ | | | | | | | |
| neue Tage stärker gewichtet, Halbwertszeit 30 Tage | +50 982 | 1,25 | 0,62 | −79 820 | +64 053 | −73 398 | −98 297 (−2,06) |
| Halbwertszeit 60 Tage | +115 258 | 2,60 | 1,36 | −74 949 | +123 075 | −37 244 | −34 021 (−0,91) |
| Halbwertszeit 90 Tage | +161 669 | 3,67 | 2,06 | −70 246 | +159 942 | −8 369 | +12 390 (0,38) |
| Halbwertszeit 180 Tage | +188 188 | 4,66 | 2,57 | −51 698 | +146 488 | −16 753 | +38 909 (1,25) |
| nur die letzten 60 Tage | +23 932 | 0,58 | 0,41 | −60 344 | +54 978 | −32 058 | −125 347 (−1,69) |
| nur die letzten 90 Tage | +82 511 | 3,10 | 1,43 | −49 917 | +79 705 | −10 846 | −66 768 (−1,24) |
| nur die letzten 180 Tage | +113 035 | 2,75 | 1,56 | −61 360 | +144 420 | −54 682 | −36 244 (−0,91) |
| tägliche Bias-Korrektur über die letzten 7 bekannten Tage | +26 080 | 0,63 | 0,33 | −96 226 | +59 486 | −102 640 | −123 199 (−3,04) |
| tägliche Bias-Korrektur über die letzten 14 bekannten Tage | +67 676 | 1,70 | 0,83 | −67 080 | +87 410 | −68 296 | −81 603 (−2,11) |
| _Modell und Daten_ | | | | | | | |
| Trainingsziel nicht winsorisiert | +96 472 | 2,06 | 1,13 | −65 217 | +84 819 | −58 408 | −52 806 (−1,08) |
| mit DA-Lastprognose (stand schon im Report) | +120 055 | 2,97 | 1,55 | −56 820 | +134 446 | −17 713 | −29 224 (−0,78) |

Keine Variante ist so viel besser als das Hauptmodell, dass Zufall als Erklärung ausscheidet.
Klar schlechter sind die tägliche Bias-Korrektur (t −3,04 und −2,11) und die starke Gewichtung
neuer Tage mit 30 Tagen Halbwertszeit (t −2,06). Kürzere Trainingsfenster, die Kalibrierung je
Richtung und ein Ziel ohne Winsorizing kosten zwischen 36k und 125k. Getrennte Schwellen und die
Lastprognose standen schon im Report und schneiden wieder schlechter ab. Die Größe nach
Signalstärke verdient mehr, weil sie doppelt so viel Volumen handelt; je MWh ist sie schlechter
und der Drawdown doppelt so hoch. Mit gekappten Spreads liegt sie deutlich vor dem Hauptmodell
(t 2,81), aber eben mit doppeltem Risiko. Das ist eine Frage der Positionsgröße, kein besseres
Signal.

Die Halbwertszeit von 180 Tagen sieht mit +39k am besten aus. Der Vorsprung kommt aber fast nur
von zwei Tagen: 06.04. mit +19,7k und 09.10. mit +15,6k. Ohne die fünf besten Tage liegt die
Variante 8k hinter dem Hauptmodell. Mit den Startwerten 5–9 liegt sie 3,6k darunter (t −0,20),
mit 10–14 liegt sie 22k darüber (t 0,80). Ein stabiler Effekt ist das nicht.

## Wo die Shorts Geld verlieren

Punkt 1 geht davon aus, dass die Short-Seite strukturell schwach ist. Zerlegt man das
Hauptmodell nach der Größe des Spreads, sieht es anders aus:

| Seite | Netto € | Trefferquote | Spread bis ±200 €/MWh | Spread über ±200 €/MWh |
|---|---:|---:|---:|---:|
| Long | +169 620 | 49,7 % | +40 247 € (9 986 Viertelstunden) | +129 374 € (113 Viertelstunden) |
| Short | −20 342 | 59,5 % | +68 809 € (5 176 Viertelstunden) | −89 150 € (110 Viertelstunden) |

Im normalen Markt liegen die Shorts öfter richtig und verdienen mehr als die Longs. Sie verlieren
an rund 1 % der Viertelstunden, an Preisspitzen im Intraday. Die Long-Seite verdient umgekehrt
drei Viertel ihres Ergebnisses an 113 Viertelstunden. Die Richtung treffen die Shorts also
ordentlich. Was sie kostet, sind die Preisspitzen.

Deshalb ist auch „Shorts weglassen“ keine Lösung, obwohl es mit +20k und dem kleineren Drawdown
gut aussieht. Mit auf ±200 €/MWh gekappten Spreads fällt das Ergebnis von 140 719 € auf 92 323 €.
Ohne Shorts hängt der Gewinn noch stärker an wenigen Spitzen.

Wie dünn das negative Short-Ergebnis ist, zeigt auch der automatisch fortgeschriebene Backtest:
Mit fünf Liefertagen mehr (bis 04.12., Stand 06.12.) liegt die Short-Seite bei +3 950 €.

Live im Dezember, bis zur Abrechnung aus den Signaldateien nachgerechnet, mit denselben Kosten:
Die Shorts liegen vom 01. bis 05.12. bei +14 508 €, die Longs bei −290 €. Nach −4 923 € und
−2 481 € an den ersten beiden Tagen kamen +16 406 € und +18 216 €, am 05.12. dann −12 710 €. Zwei
Verlusttage am Monatsanfang sagen über die Short-Seite wenig.

## Nicht gerechnet

Kraftwerksausfälle, Grenzkapazitäten und eine eigene, zeitgestempelte Lastprognose. Für die
Vergangenheit lässt sich nicht belegen, was davon um 11:00 am Vortag bekannt war. Ein Test damit
hätte dasselbe Problem wie die Lastprognose, die deshalb aus dem Modell genommen wurde.
Quantilprognosen stecken nur als Filter für Shorts drin, nicht als vollständiges Sizing.

## Folgerung

Das Hauptmodell bleibt unverändert, der Live-Track-Record entscheidet weiter. Wenn eine Änderung
verfolgt wird, dann eine Regel gegen das Spitzenrisiko der Shorts. Die müsste vorher festgelegt
werden und als Schattenmodell auf Live-Daten mitlaufen, statt auf diesem Testzeitraum ausgesucht
zu werden.

## Reproduktion

Die Zahlen oben entstanden mit pandas 3.0.2 und bevor ab 30.09.2026 nur noch mitgeschnittene
Wetterläufe zählten (README, Änderung 7). Mit dem heutigen Code und den festgelegten Versionen
aus `requirements.txt` liegt das Niveau anders; die Vergleiche wurden nicht neu gerechnet.

```bash
pip install -r requirements.txt
export DPS_HF_REVISION=f0120d104201867db5183023dea73470348f32c8
python -m dps fetch --full
PYTHONPATH=. python research/2026-12-review/variants.py              # alle Varianten, etwa 75 Minuten
PYTHONPATH=. python research/2026-12-review/scorecard.py             # Tabellen und summary.json
```

`summary.json` enthält alle Zahlen dieser Seite. Die Ergebnisse je Viertelstunde landen in
`out/` und sind nicht eingecheckt.
