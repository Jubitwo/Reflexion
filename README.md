# Reflexion des Lichts

Interaktive Unterrichtsseite zur Reflexion des Lichts für Physik Klasse 7 – passend zum Arbeitsblatt „Reflexion des Lichts“.

**Einordnung:** Unterrichtsmaterialien → Physik → Optik → Reflexion.

## Öffnen

**[Lernseite online öffnen](https://jubitwo.github.io/Reflexion/)**

| Datei | Zweck |
|---|---|
| [index.html](./index.html) | Interaktive Lernstrecke in neun Schritten |
| [material/Arbeitsblatt_Reflexion_des_Lichts_Kl7.pdf](./material/Arbeitsblatt_Reflexion_des_Lichts_Kl7.pdf) | Arbeitsblatt (4 Seiten), auch auf der Seite zum Herunterladen |
| [material/Loesungen_Reflexion_des_Lichts_Kl7.pdf](./material/Loesungen_Reflexion_des_Lichts_Kl7.pdf) | Lösungen für die Lehrkraft (Link nur im Lehrkraftbereich) |

## Zwei Rollen

- **Lehrkraft:** Präsentationsmodus (Taste **P**) mit größerer Schrift, Impulsfragen in jedem Schritt und Schrittwechsel per ← →. Der aufklappbare Lehrkraftbereich enthält Ablauf, Zuordnung zum Arbeitsblatt, Sicherheitshinweise und die Lösungen.
- **Schülerinnen und Schüler:** dieselben Schritte selbstständig am Tablet, Laptop oder Handy, parallel zum Arbeitsblatt, mit direkter Rückmeldung.

## Lernstrecke (folgt dem Arbeitsblatt)

1. **Um die Ecke** (AB 1): Verkehrsspiegel an einer Ausfahrt drehen, bis der Fahrer das Auto hinter der Hausecke sieht; Vermutung.
2. **Begriffe** (AB 2, Aufgabe 1): Skizze farbig nachfahren, Begriffskarten, Skizze beschriften.
3. **Versuch** (AB 3–4): virtuelle optische Scheibe, Messreihe 20°–75°, Auswertung → Reflexionsgesetz, Lichtweg umkehren.
4. **Glatt oder rau** (AB 5, Aufgabe 2): Rauheits-Regler mit Loten, Sortierspiel.
5. **Spiegelbild** (AB 6, Aufgabe 3): Gegenstand und Auge verschieben, Schirm hinter den Spiegel stellen, Aussagen prüfen.
6. **Zeichnen** (AB 7, Aufgabe 5): Konstruktion in fünf Schritten, typische Fehler, fünf Einstellaufgaben.
7. **Übungen** (AB 8, Aufgaben 4–9): nach ● Basis, ●● Mittel, ●●● Experte filterbar, mit Hilfen.
8. **Laser-Rätsel**: 31 Level in fünf Stufen – 🟢 Leicht (ab dem Periskop aus Aufgabe 9), 🟡 Mittel, 🟠 Schwer, 🔥 Extra schwer, 🏆 Meister (größeres Feld, zwei Strahlteiler, vier Ziele, mindestens 8 Klicks). Bausteine: feste Spiegel 🔒, Sperrzonen 👁 (Laser nie ins Auge), mehrere Ziele, Strahlteiler ½. Sterne für wenige Klicks, Tipp-Funktion. **🎲 Zufallslevel:** In jeder Stufe baut die Seite auf Knopfdruck ein neues Level und prüft es mit demselben Löser wie das Python-Skript – unbegrenzter Nachschub für schnelle Gruppen (ohne Sterne-Wertung).
9. **Abschluss**: Lückentext, Quiz, Selbstcheck mit Wiederholungs-Tipps, Merkblatt drucken.

Direkte Einstiege über `#schritt1` bis `#schritt9`.

## Lokal starten

Repository herunterladen und [index.html](./index.html) im Browser öffnen. Kein Build, kein Server. Schriftarten kommen von Google Fonts; ohne Internet werden Ersatzschriften genutzt. Der Fortschritt wird nur lokal im Browser gespeichert.

## Verwandte Unterrichtsmaterialien

- **[Lichtlabor Sehen](https://jubitwo.github.io/Lichtlabor-Sehen/):** Lichtquellen, Sehvorgang, Lichtstrahlmodell.
- **[Schattenlabor](https://jubitwo.github.io/Schattenlabor/):** Schatten, Kern- und Halbschatten.

## Laser-Level

Die Level werden mit [tools/gen_levels.py](./tools/gen_levels.py) erzeugt. Das Skript prüft jedes Level mit einem Löser: Es ist lösbar, die Startstellung ist nicht schon die Lösung, und die kleinste Zahl nötiger Klicks wird als Bestwert gespeichert.

```sh
python3 tools/gen_levels.py            # alle Stufen → levels.json
python3 tools/gen_levels.py meister    # nur eine Stufe → Ausgabe auf der Konsole
```

Die Zufallslevel im Browser nutzen dieselben Einstellungen (`GEN_CFG` in `index.html`) und denselben Löser in JavaScript.
