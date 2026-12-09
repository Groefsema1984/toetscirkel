# ToetsCirkel

Toetsconstructie, Toetsevaluatie en Oefentool samengevoegd tot één lerend systeem:
construeren → evalueren → op maat oefenen → bijsturen.

Het plan staat in het document *ToetsCirkel: architectuur- en migratieplan*. Deze repository volgt de fases uit dat plan.

## Starten

Dubbelklik `scripts/Start ToetsCirkel.command`, of sleep `scripts/ToetsCirkel.app` naar je Dock en klik daarop.
Het icoon opent de pagina als ToetsCirkel al draait, en start het anders eerst in Terminal. De browser opent op http://127.0.0.1:5050 met één menu:

| Adres | Onderdeel |
|---|---|
| `/` | startpagina |
| `/construeren/` | Toetsconstructie |
| `/evalueren/` | Toetsevaluatie |
| `/oefenen/` | Oefentool |

De losse startbestanden van de drie apps werken nog, maar zijn niet meer nodig.

### Onzichtbaar starten

Voer één keer `scripts/autostart.sh` uit. Daarna start ToetsCirkel bij het inloggen op de achtergrond, zonder Terminal-venster of browser.
Klik op het ToetsCirkel-icoon (in ~/Applications; sleep het gerust naar het Dock) om de app te openen. De eerste keer vraagt macOS of ToetsCirkel bij Documenten mag: kies "Sta toe". Het script bouwt daarvoor een echte Mac-app; een los script krijgt die vraag niet.
Stoppen, bijvoorbeeld na een update: dubbelklik `scripts/Stop ToetsCirkel.command`.

Staat er "Claude Code: niet ingelogd" terwijl je wel bent ingelogd? Een onzichtbaar gestarte ToetsCirkel kan de gewone Claude-inlog (in de sleutelhanger) vaak niet lezen. Dubbelklik dan één keer `scripts/Claude koppelen.command`: dat maakt met `claude setup-token` een abonnementssleutel die een jaar geldig is en bewaart hem in ~/Library/Application Support/ToetsCirkel/claude-token (alleen voor jou leesbaar).
 Het logboek staat in ~/Library/Logs/ToetsCirkel/server.log.

## Stand: fase 5 (hertoets)

- De oefentoetsen die de Oefentool per groep maakt (code `OEF3A`, `OEF3B` …) worden net zo herkend als gebouwde toetsen:
  aan de code in de bestandsnaam of op de scan, of aan een scanvoorblad (`/voorblad` toont ze ook).
- Zijn alle oefentoetsen van een oefenplan gescand en definitief, dan gaan de P- en Rit-waarden terug naar de itembank en
  maakt de Oefentool vanzelf de volgende ronde: alleen voor wie nog leerdoelen open heeft, alleen op die leerdoelen
  (`Scanwacht.hertoetsen`, één Claude-vraag). Op de startpagina staat dan "Wacht op jou: hertoets ronde 2". Beheerst
  iedereen alles, dan staat in het logboek "leerloop rond". Mist er een groep, dan kun je de ronde zelf starten in
  Oefenen › Leerloop.

## Fase 4 (gericht oefenen)

- Is een automatisch gestarte toets definitief, dan maakt de Oefentool vanzelf één oefenplan: per groep leerlingen met
  dezelfde zwakke leerdoelen (`Scanwacht.oefenplannen`). Dat is één Claude-vraag (telt mee in het budget).
- De startpagina zegt "Wacht op jou: oefenplan klaar". Jij bekijkt het plan en klikt op Genereer; pas dan maakt de
  Oefentool opgaven, uitwerkingen, oefenpagina's en per groep een oefentoets (dat kost meer Claude, dus jij beslist).

## Zuinig met het abonnement en automatisch starten

- `cirkel/kern/budget.py`: Claude-werk dat niet dringend is (leerdoelcodes koppelen) draait alleen 's nachts (1 tot 6 uur)
  en hooguit 15 vragen per dag en 60 per week. Een scan herkennen telt mee maar wordt niet tegengehouden; het nakijken
  zelf start alleen als jij een scan neerzet. Aanpassen in `ToetsCirkel_data/instellingen.json`
  (`claude_per_dag`, `claude_per_week`, `nacht_van`, `nacht_tot`). De startpagina toont het gebruik.
- Automatisch starten: Systeeminstellingen › Algemeen › Inlogonderdelen › + › `scripts/Start ToetsCirkel.command`.
  (Een LaunchAgent werkt niet: macOS laat achtergrondprocessen niet in Documenten lezen.)

## Stand: fase 3 (automatisch vanaf een scan)

- ToetsCirkel bewaakt de OneDrive-map **ToetsCirkel Scans** (`cirkel/scanwacht.py`, herkennen in `cirkel/kern/scans.py`).
  Een scan die een minuut niet verandert, wordt herkend aan:
  0. het **scanvoorblad** (`/voorblad`, per klas en versie printen, bovenop de stapel): de regel
     `TC-VOORBLAD: project / versie / klas / datum` is zeker. Het voorblad wordt niet nagekeken en bevat geen leerlinggegevens;
  1. een map met zelf een correctievoorschrift erin (de mapnaam is de toetsnaam, zoals vroeger);
  2. het AT-nummer, de klas en de versie in de bestandsnaam of de tekstlaag, bijv. `AT5.21 5H versie A.pdf`;
  3. anders leest Claude de eerste pagina's (AT-nummer, versie, leerlingnummers; geen namen). De klas volgt uit de
     klassenlijsten, de toets uit de gebouwde toetsen van Construeren en de afnamedatum.
- Herkend: de analyse van Evalueren start met het correctievoorschrift van de gebouwde toets; de scan gaat naar
  `Verwerkt/`. Bestaat de analyse al (tweede klas, vergeten blad), dan worden de pagina's bijgescand.
  Niet zeker: de scan gaat naar `Twijfel/` met een `.txt` met de reden. Er wordt nooit geraden.
- Staat er na het nakijken niets open (wiens werk, verschil docent en AI, onleesbaar), dan wordt de toets vanzelf
  definitief gemaakt. Anders staat op de startpagina "Wacht op jou" met een link naar Valideren; na je laatste besluit
  gaat de keten vanzelf verder. Handmatig uploaden blijft werken (en publiceert niet vanzelf).
- Toetsen met versie A en B: scan de versies apart, met de versie in de bestandsnaam. Ze krijgen elk een eigen
  analyse (`_vA`, `_vB` in de toetsnaam).
- Logboek: `/scans`. Uitzetten: `TOETSCIRKEL_GEEN_SCANS=1`; andere map: `TOETSCIRKEL_SCANS`.

## Fase 2b (leerdoelcodes bij constructie)

- In het matrijsscherm van Construeren staat een kolom **Code** met de vaste leerdoelcodes uit het register
  (havo en vwo delen één register, mavo heeft een eigen). Claude vult die codes zelf in als er een precies past
  (`bouw/leerdoelen.py`); verzinnen mag niet.
- De codes komen in het correctievoorschrift (regel `LEERDOELCODES:` onder de toetsmatrijs). De Toetsevaluatie
  las die regel al voor oefentoetsen; nu werkt het ook voor gebouwde toetsen. Codes die niet in het register staan,
  worden genegeerd; die vragen koppelt de evaluatie zoals vroeger.
- De vragenbank bewaart de code per vraag, dus de itembank kent hem ook vóór de afname.
- **Bestaande matrijzen** krijgen bij het starten hun codes aangevuld (`cirkel/kern/codes.py`): eerst uit het
  nakijken (alleen koppelingen die 'bevestigd' of 'auto' zijn), daarna legt Claude (abonnement) de rest naast het
  register. Alleen zekerheid 'hoog' wordt ingevuld; de twijfelgevallen staan op `/codes`. Een bestaande code blijft
  staan, elke wijziging krijgt een kopie in `versies/` met `_toetscirkel_` in de naam. Uitzetten:
  `TOETSCIRKEL_GEEN_CLAUDE=1`.

## Fase 2a (één database, één itembank)

- **Eén database.** Bij de eerste start zet ToetsCirkel de tabellen van de Oefentool over naar de centrale database
  (`~/Documents/Toetsevaluatie/toetsevaluatie.db`, naam en plek ongewijzigd). Eerst komt er een back-up, daarna wordt
  per tabel gecontroleerd of alle rijen zijn overgekomen. Het oude bestand blijft bewaard als `oefentool.voor_fase2.db`.
  Gaat er iets mis, dan blijft alles zoals het was en meldt de startpagina dat.
- **Eén itembank** (`/itembank`): alle vragen uit de vragenbank van Toetsconstructie, de toetsmatrijzen van afgenomen
  toetsen (met de echte p-waarde) en de oefenopgaven. Een gebouwde toets wordt gekoppeld aan zijn evaluatie
  (via de itemanalyse, of anders via AT-nummer, vak, niveau en soort), zodat een gebouwde vraag de leerdoelcode en
  p-waarde van na de afname krijgt.
- Code: `cirkel/kern/database.py` en `cirkel/kern/itembank.py`. In de apps is alleen `Oefentool/oefentool/instellingen.py`
  aangepast (welke database).
- De back-up neemt van de kennisbank alleen json, txt en md mee; de examen-pdf's kostten per back-up zo'n 60 MB.
- Zolang ToetsCirkel draait, maakt het zelf elke week een back-up in `ToetsCirkel_data/backups` (de nieuwste 30 blijven staan). Uitzetten: `TOETSCIRKEL_GEEN_BACKUP=1`.

## Fase 1 (één app)

`cirkel/` laadt de drie bestaande apps in één programma en zet ze elk onder hun eigen adres. De code van de apps is
niet gewijzigd: `cirkel/koppeling.py` houdt hun vaste adressen (zoals `/api/status`) binnen de juiste app en zet de
menubalk bovenaan. Lukt het laden van één app niet, dan starten de andere gewoon en toont de startpagina de fout.

## Fase 0 (veilig fundament)

De drie apps staan ongewijzigd in `apps/`. Ze draaien nog zoals altijd vanuit `~/Documents/<app>`; deze repository is
vanaf nu de plek waar de code wordt bijgehouden.

```
cirkel/
  server.py           start de drie apps samen op poort 5050
  koppeling.py        adressen binnen elke app houden, menubalk
  portaal.py          startpagina, itembank-pagina en doorverwijzen
  kern/               gedeelde database en itembank
apps/
  Toetsconstructie/   lokale Flask-app (poort 5057), Claude Code via abonnement, Word-bouwmotor, kennisbank
  Toetsevaluatie/     lokale Flask-app (poort 5055), scans nakijken, analyse, leerprofielen
  Oefentool/          lokale Flask-app (poort 5056), oefenmateriaal, itembank, leerloop
scripts/
  Start ToetsCirkel.command  ToetsCirkel starten (dubbelklik)
  Backup.command      back-up van databases en kennisbank (dubbelklik)
  Installeer.command  code uit deze repository in de apps zetten, gegevens blijven staan (dubbelklik)
  Gouden toets.command  gouden toets vastleggen of controleren (dubbelklik)
tests/
  gouden_toets.py     momentopname van een afgeronde toets maken en vergelijken
  test_fase0.py       tests met verzonnen gegevens
  test_fase1.py       de drie apps samen op één adres
  test_fase2.py       één database, itembank, gouden toets blijft gelijk
  test_fase2b.py      leerdoelcode van register via matrijs en correctievoorschrift naar de evaluatie
  test_codes.py       codes aanvullen in bestaande matrijzen (nakijken en Claude, nep-Claude)
  test_scans.py       scan herkennen, analyse starten, Twijfel/, automatisch definitief
docs/
  AFSPRAKEN.md        wat wel/niet in Git, privacy, toetscode, werkwijze
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Belangrijk

Er staan geen leerlinggegevens in deze repository en dat blijft zo. Zie `docs/AFSPRAKEN.md`.

## Rechten

© 2026 Sander Groefsema. Alle rechten voorbehouden. Zie [LICENSE](LICENSE).
Onderaan elke pagina van de app staat dezelfde regel.
