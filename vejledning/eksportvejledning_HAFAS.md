# Eksportvejledning: data fra HAFAS til analyse_v2.3.py

Denne vejledning siger, hvilke to tabeller der skal eksporteres fra HAFAS, hvilke kolonner værktøjet kræver, og hvad værktøjet siger, hvis noget mangler. Resten af værktøjet er beskrevet i [README.md](../program/README.md).

**Mærkning.** Det der står uden mærke, er målt: i værktøjets kode (kolonnenavne), i rigtige eksportfiler (bybus 3A i Esbjerg 2025, og fem eksporter fra HAFAS.fleet 2026-11-27 for 3A og rute 111), ved at køre værktøjet, eller trin for trin i HAFAS (2026-11-27, med skærmbilleder). Det der er **IKKE AFPRØVET** er markeret med det ord, og samlet i afsnit 7.

## 1. De to filer

Pr. periode skal der bruges to CSV-filer. HAFAS laver dem i én eksport (en zip-fil med begge):

| Fil | Indhold | Størrelse (målt) |
|---|---|---|
| `List.csv` | Turlisten: én række pr. tur. Giver retning (`Retningsflag`) og køredag pr. tur. | 3A, 2 dage: 96 ture, 60 KB. Rute 111, et år: 7.588 ture, 4 MB |
| `Details.csv` | Detaljer pr. tur: én række pr. GPS-ping og én række pr. stop. GPS-pings hedder `Pegeredskab 1`, `Pegeredskab 2` ... i kolonnen `Stop-navn`. | 3A, 2 dage: 0,1 mio. rækker, 15 MB. 3A, ca. 3 måneder: ca. 9 mio. rækker, 1,3-1,5 GB. Rute 111, et år: 5,6 mio. rækker, 0,9 GB |

Filerne skal dække de samme ture: værktøjet kobler dem på `List.csv`-kolonnen `Turnummer` = `Details.csv`-kolonnen `Turreference`.

Navnene `List.csv` og `Details.csv` er dem, HAFAS giver filerne i zip-filen. Værktøjet bruger de stier, der står i config-filen, så filerne må gerne hedde noget andet.

## 2. Sådan eksporterer du fra HAFAS, trin for trin

Afprøvet i webudgaven HAFAS.fleet 2026-11-27. Skærmbillederne ligger i [billeder\\](billeder/).

1. **Åbn arkivet.** I menuen øverst (fanerne Livemap, Statistik, Aktuelle korrespondancer) vælger du **Arkiv**: turlisten for afsluttede ture, med adressen `.../stats/archive/journeys/archiveJourneyList.xhtml`. Statistik > Ture viser de aktuelle ture og er ikke den, der skal bruges.
2. **Filtrér.** Øverst står FILTRE ([hafas_arkiv_filtre.png](billeder/hafas_arkiv_filtre.png)). Udfyld **Køredag** fra og til (periodens første og sidste dag) og **Rute** (fx `*3a`; `*` står for vilkårlig tekst), og tryk **Brug filter**. Filtret gælder både turlisten og tur-detaljerne.
3. **Kolonner (valgfrit).** Højreklik på et kolonnenavn i tabellen, og vælg **Kolonner...** ([hafas_hoejreklik_menu.png](billeder/hafas_hoejreklik_menu.png)). Dialogen "Konfiguration tabel-kolonner" har "Ikke synlige kolonner" og "Synlige kolonner" ([hafas_kolonner_standard.png](billeder/hafas_kolonner_standard.png), [hafas_kolonner_ikke_synlige.png](billeder/hafas_kolonner_ikke_synlige.png)). Med anbefalingen i trin 4 ("Alle kolonner") behøver du ikke flytte noget; se afsnit 4.1 om alternativerne.
4. **Eksportér.** Til højre over tabellen står en rullemenu (vælg **CSV-eksport**) og knappen **Eksport**. Den åbner dialogen "Eksport" ([hafas_eksportdialog.png](billeder/hafas_eksportdialog.png)). Sæt:

   | Felt | Sæt | Hvorfor (målt) |
   |---|---|---|
   | Data: Filtreret | (fast) | Kun turene fra filtret. |
   | Data: **Alle kolonner** | til | `List.csv` får alle 69 kolonner, også `Retningsflag` og `Rute nr.`, uanset hvilke der er synlige. |
   | Data: I viste rækkefølge | valgfrit | Værktøjet finder kolonnerne på navnet, så rækkefølgen er ligegyldig. |
   | Supplerende data: **Tur-detaljer** | til | Giver `Details.csv` (52 faste kolonner med alt, værktøjet bruger). Uden den er der ingen GPS-pings. |
   | **med trackpoints** | til | GPS-pingene. |
   | **kun med optimerede trackpoints** | **fra** | Med den er 92 % af pingene væk (median 9 s mellem pings i stedet for 1 s), og køretiden flyttede sig i 80 af 93 ture (median 4 s, højst 100 s). |
   | Vinkestrækninger | fra | Giver kun ekstra stop-rækker "Start vinkestrækning"/"Slut vinkestrækning" (se nedenfor). |
   | Output: Med overskrifter | til | Første række skal være kolonnenavne. |
   | Output: Zip eksport-fil | valgfrit | Med tur-detaljer zippes filen under alle omstændigheder. |
   | Filtype | **CSV** | Excel er ikke afprøvet. |

   Dialogen har ingen valg for skilletegn eller tegnsæt; resultatet er altid som i afsnit 3.

   **Vinkestrækninger: fluebenet kan være fra.** Med fluebenet fik en eksport af rute 111 (7.588 ture) 165.276 ekstra rækker i `Details.csv` med navnene "Start vinkestrækning" og "Slut vinkestrækning" (ca. 7 % større fil). Pings og de faste stop-rækker var identiske med og uden fluebenet. Rækkerne viser ikke, hvor bussen holdt: de ligger præcis (0,0 m) på det forrige eller næste faste stop, tiderne er kopier af nabostoppenes, og der er ingen dvæletid. De markerer kun, at strækningen mellem to faste stop er en vinkestrækning (på rute 111 gjaldt det 48 af ca. 100 stop-par). Med rækkerne står "Start/Slut vinkestrækning" desuden som stoppesteder i stopforslaget (valg 1 i `koer_analyse.bat`); vælg aldrig de linjer som start, slut eller stoppested. **Begrænsning:** på ruter med vinkestrækninger regner værktøjet en standsning mellem to faste stop som anden standsning (fx kø), også når det er af- og påstigning. På rute 111 var det højst 20,6 % af standsningerne, median 28 s pr. tur (0,8 % af køretiden).
5. **Bekræftelse.** Efter OK står der med grønt "Eksport er bestilt og er færdig om lidt." ([hafas_eksport_bestilt.png](billeder/hafas_eksport_bestilt.png)). Mangler der noget, står fejlen med rødt.
6. **Vent og hent.** Linket **Eksport-oversigt** (også øverst på siden) viser eksporterne med status "I gang" og "Fuldført", tidspunkter og filstørrelse. En stor eksport kan tage en time eller to. Når den er fuldført, tryk **Download**.
7. **Pak ud.** Zip-filen har `List.csv` og `Details.csv`. Læg dem i `data\A` (før) eller `data\B` (efter) i analysemappen.

**Gem opsætningen (valgfrit).** Under eksportknappen er **Administrer profiler** ([hafas_profiler.png](billeder/hafas_profiler.png)): Gem gemmer den aktuelle visning som en profil, og Indlæs henter den igen næste gang. Det er ikke nødvendigt. **IKKE AFPRØVET:** præcis hvad en profil husker (filtre, kolonner eller begge).

**Forsinkelsesstatistik** (et andet valg i rullemenuen) kan ikke bruges: den er en sammentælling af forsinkelse pr. stop og planlagt afgang, uden tur-nøgle og GPS-positioner, og i tegnsættet Windows-1252.

## 3. Format

- CSV, semikolon (`;`) som skilletegn, UTF-8. Værktøjet læser med `sep=';'` og `encoding='utf-8'`. Alle arkiv-eksporter vi har set (2025 og fire fra 2026-11-27), er UTF-8 med BOM og CRLF-linjeskift; det virker. HAFAS' eksportdialog har ingen valg for skilletegn eller tegnsæt.
- Første række er kolonnenavne. HAFAS sætter et tabulatortegn foran kolonnenavne og værdier, fx `"	Turreference"`. Værktøjet fjerner dem ved indlæsning.
- Koordinater med decimalkomma (`8,440226`) er i orden; værktøjet laver dem om til punktum.
- Datoer som `ÅÅÅÅ-MM-DD` (`2025-08-04`), tider som `TT:MM:SS` (`15:27:25`). `TT` og `TT:MM` accepteres også og fyldes op til `TT:MM:SS`; i eksporterne fra 2026 stod 2-10 % af `Ankomst-tid (REALTID)` som `TT:MM`. Formatet er fast i koden. **IKKE AFPRØVET:** andre formater (fx `04-08-2025`).
- Åbn og gem ikke filerne i Excel; Excel kan ændre tegnsæt og skilletegn. Brug Notesblok, hvis du vil se dem.
- Ekstra kolonner er harmløse: værktøjet læser kun de kolonner, der er nævnt nedenfor.

## 4. Kolonner

### 4.1 List (turlisten)

| Kolonne | Status | Bruges til |
|---|---|---|
| `Turnummer` | **Påkrævet** | Nøgle til `Details`-kolonnen `Turreference`. |
| `Retningsflag` | **Påkrævet** | Retning 1 eller 2. Afgør hvilken `point_order` og hvilke `stops` der gælder for turen. |
| `Køredag` | Valgfri, anbefalet | Periodefilter på turlisten og datoerne i kvalitetsoversigten. Uden kolonnen: `Køredag` er tom i `result.csv`, og `kvalitet_pr_dag.csv` er tom. |
| `Turnummer` (den anden, se nedenfor) | Valgfri, anbefalet | Planlagt turnummer i turtabellen og rapporternes valg af planlagt tur. Uden den er kolonnen tom. Under `kolonner:` (afsnit 6) hedder den `Turnummer (planlagt)`. |
| `Rute nr.` (ellers `Rute`) | Valgfri, anbefalet | Rute i turtabellen og rapporternes rutevalg. I eksporten for 3A er `Rute nr.` "3A" og `Rute` "Bybus 3A"; `Rute nr.` bruges, hvis den findes. Uden begge er ruten tom. |

**Standardopsætningen i HAFAS mangler `Retningsflag`.** Standardopsætningen for turlisten har disse synlige kolonner (målt i HAFAS 2026-11-27): Køredag, Rute, Turnummer, Første stop (PLANLAGT), Afgang (første stop) (PLANLAGT), Afgang (første stop) - Forsinkelse, Sidste stop (PLANLAGT), Ankomst (sidste stop) (PLANLAGT), Ankomst (sidste stop) - Forsinkelse.

**Sådan får du de rigtige kolonner med.** Fire veje er vurderet:

| Vej | Klik | Målt | Ulempe |
|---|---|---|---|
| **"Alle kolonner" i eksportdialogen (anbefalet)** | 1 flueben | `List.csv` fik alle 69 kolonner, også `Retningsflag`, `Rute nr.` og den lange tur-nøgle; værktøjet virkede uden ændringer. `List.csv` blev 4,1 MB mod 0,8 MB (rute 111, et år); hele eksporten var 893 MB, så det er 0,4 % mere. Værktøjet læser kun sine egne kolonner, så tiden ændres ikke målbart. | Kolonnerne om bus, enhed og telefon kommer med (se nedenfor). |
| Start fra standardvisningen, og gør `Retningsflag` og `Rute nr.` synlige | 2 kolonner flyttes | Standardvisningen har allerede `Køredag`, `Rute` og `Turnummer`. | **IKKE AFPRØVET:** at en eksport uden "Alle kolonner" også får den lange tur-nøgle med (i den afprøvede eksport satte HAFAS den forrest af sig selv). |
| Start fra "alle fravalgt", og vælg kun værktøjets kolonner | 4-5 kolonner flyttes | | Flest klik, og visningen mister de kolonner, man ellers bruger. Samme IKKE AFPRØVET som ovenfor. |
| En liste i den rækkefølge, kolonnerne står i HAFAS | | Rækkefølgen i "Ikke synlige kolonner" er fast (bl.a. Distance, Busnummer, Realtids-data findes, Hit, Retningsflag ...). | Hjælper kun til at finde kolonnerne; selve valget er det samme som de to veje ovenfor. |

Anbefalingen er "Alle kolonner", fordi det er ét flueben, det er afprøvet hele vejen gennem værktøjet, og det afhænger ikke af, hvilke kolonner den enkelte har synlige. Vil du ikke have telefonnumre i filen, så brug standardvisningen med `Retningsflag` og `Rute nr.`, og tjek filen med valg 7 i `koer_analyse.bat`.

Hvad retning 1 og 2 betyder, afgøres af HAFAS. Se efter i `List.csv`: kolonnerne `Første stop (PLANLAGT)` og `Sidste stop (PLANLAGT)` viser, hvor turene med `Retningsflag` 1 og 2 starter og slutter. I eksporten for 3A starter retning 1 ved "Gjesing Nord, Thulevej (Esbjerg)" og retning 2 ved "Esbjerg Busterminal".

**To kolonner hedder `Turnummer`.** I alle eksporter vi har set, findes `Turnummer` to gange: først en lang 10-cifret værdi, som HAFAS sætter forrest af sig selv, senere det planlagte turnummer på 3-5 cifre (det, der står som `Turnummer` i HAFAS' kolonnevalg). Den første er nøglen: målt fandtes alle `Turreference` i Details i den første (96 af 96 og 7.588 af 7.588) og ingen i den anden. Værktøjet bruger den første.

**Kolonner om bus, enhed og chauffør.** Med "Alle kolonner" kommer bl.a. `Telefonnummer` (udfyldt for ca. 99 % af turene), `Enhed (IMEI-nr.)`, `Busnummer`, `Nummerplade`, `Chauffør-ID` og `Vagt-nummer` med i `List.csv` (de tre sidste var tomme i de afprøvede eksporter). Værktøjet læser dem ikke, og ingen outputfil indeholder dem. Rådata deles aldrig, så de bliver i din analysemappe.

### 4.2 Details (turdetaljer)

**Påkrævede** (værktøjet stopper før indlæsning, hvis en mangler):

| Kolonne | Bruges til |
|---|---|
| `Turreference` | Tur-nøgle (matcher `List`-kolonnen `Turnummer`). |
| `Stop-navn` | Skelner GPS-pings (`Pegeredskab N`) fra stop; grovfilter mellem start- og slut-stop. |
| `Stop-nummer` | Udfyldt = stop-række (planlagt position), tom = GPS-ping. |
| `Breddegrad (PLANLAGT)` | Position. For GPS-pings er det den målte position, for stop-rækker stoppets planlagte position. |
| `Længdegrad (PLANLAGT)` | Som ovenfor. |

Hertil kommer **mindst én dato-kolonne og mindst én tids-kolonne** fra listerne nedenfor. Pr. række bruges den første udfyldte i rækkefølgen. Hvilke kolonner der bruges, kan ændres i config (`date_columns`, `time_columns`).

| Dato-kolonner (prioritet) | Tids-kolonner (prioritet) |
|---|---|
| 1. `Ankomst-dato (REALTID)` | 1. `Tid (REALTID) (+sekunder)` |
| 2. `Afgangs-dato (REALTID)` | 2. `Ankomst-tid (REALTID)` |
| 3. `Ankomst-dato (PLANLAGT)` | 3. `Afgangs-tid (REALTID) (+sekunder)` |
| | 4. `Tid (PLANLAGT)` |

**Anbefalet: slå alle syv til.** I den rigtige eksportfil er GPS-pings (af de kolonner værktøjet bruger) kun udfyldt i `Ankomst-dato (REALTID)` og `Ankomst-tid (REALTID)`. Stop-rækker har `Tid (REALTID) (+sekunder)` og afgangs-kolonner; det første stop på en tur havde ingen ankomst. Med færre kolonner kan nogle rækker få intet tidsstempel (rækken er så ubrugelig til tidsmåling).

**Valgfri:**

| Kolonne | Uden den |
|---|---|
| `Projektion` | Advarsel; flaget `projektion_<punkt>` udelades. Værdien `X` betyder estimeret (ikke målt) position. |

Kolonnen `Nr.` er ikke nødvendig. Alle andre kolonner i Details læses ikke.

Details har et fast sæt på 52 kolonner (alle de ovenstående og bl.a. `Nr.`, forsinkelses-, belægnings- og km/h-kolonner); de vælges ikke i en kolonnedialog, men kommer med fluebenet "Tur-detaljer" i eksportdialogen (afsnit 2). Alle fire arkiv-eksporter fra 2026 havde de samme 52 kolonner i samme rækkefølge.

**Mindste kolonnesæt** (målt på en eksport af 3A, 96 ture): med kun de fem påkrævede og `Ankomst-dato (REALTID)` + `Ankomst-tid (REALTID)` i Details og `Turnummer` + `Retningsflag` i List virker værktøjet, men giver ikke helt de samme tal: 92 i stedet for 93 ture, tom `Køredag`, og fart ved punkt afveg i 3 ture. Køretiden var ens i alle 92 fælles ture. Brug derfor de anbefalede kolonner.

## 5. Perioder og store filer

Lav én eksport pr. periode, og læg filerne i `data\A` og `data\B` (eller ret stierne i config). Vælg køredage i HAFAS, så de dækker perioden. Værktøjet filtrerer selv på periodens start og slut fra config, så en eksport, der er lidt bredere, er i orden. Dækker én eksport begge perioder, så lad begge pege på den.

Store filer kan eksporteres som de er: `analyse_v2.3.py` (som v2.2) læser `Details.csv` i bidder og holder kun rækkerne mellem de to stop i hukommelsen (målt: højst 2,2 GB RAM på en fil på 3,4 GB med 24 mio. rækker, ca. 9 min).

## 6. Hvad værktøjet siger, hvis noget mangler

Kolonnerne tjekkes to steder, og begge læser kun filens første række:

- **Tjekket af config.yaml** (`program\skabeloner\tjek_config.py`; kører før valg 1-4 i `koer_analyse.bat` og er valg 7). Det siger, hvilke kolonner der mangler i hvilken fil, viser alle filens kolonner og foreslår det nærmeste navn blandt de kolonner, værktøjet ikke allerede bruger.
- **Analysen** (`analyse_v2.3.py`) tjekker igen, før den tunge indlæsning starter, og samler alle problemer i én besked. Kørslen stopper med exit-kode 1.

**Hedder kolonnerne noget andet** i dine filer (anden HAFAS-version, engelsk brugerflade, en anden eksport), så skriv navnene under `kolonner:` i `config.yaml`: nøglen er værktøjets navn fra afsnit 4, værdien navnet i din fil. Skriv kun dem, der hedder noget andet. Analysen, turtabellen og stoppestederne (valg 1) læser så dine navne, og resultatfilerne har de sædvanlige navne. Dato og tid står ikke under `kolonner:`, men i `date_columns` og `time_columns` (afsnit 4.2). Se `program\config_eksempel.yaml` og [README](../program/README.md), afsnit 5c.

```yaml
kolonner:
  details:
    Turreference: "TripRef"
    Breddegrad (PLANLAGT): "Latitude"
  list:
    Turnummer: "TripRef"
    Retningsflag: "Direction"
```

Målt: en kopi af en rigtig eksport (bybus 3A, 600.000 rækker i `Details.csv`) med alle værktøjets kolonner omdøbt til engelske navne og de syv dato- og tidskolonner omdøbt i `date_columns`/`time_columns` gav med `kolonner:` de samme filer byte for byte som originalen (`result.csv`, `segmenter.csv`, kvalitetsfilerne, turtabellen og stoppestederne). Uden `kolonner:` stoppede tjekket og analysen med de manglende navne. Mappingen gælder kun navnene: værdierne skal have samme format som i HAFAS (afsnit 3).

Eksempel, målt med tjekket: `Details.csv` uden `Breddegrad (PLANLAGT)` og uden datokolonner, og en `List.csv` uden `Retningsflag`:

```
FEJL      [data > Periode_A > details_csv] Details.csv mangler 2 kolonner, som værktøjet skal bruge: "Breddegrad (PLANLAGT)", dato-kolonne.
          Gør: "Breddegrad (PLANLAGT)" findes ikke. Hedder den noget andet i din fil, så skriv under kolonner: > details:  Breddegrad (PLANLAGT): "<navnet i filen>"
          Mindst én dato-kolonne skal findes: "Ankomst-dato (REALTID)" eller "Afgangs-dato (REALTID)" eller "Ankomst-dato (PLANLAGT)" (ret date_columns/time_columns i config, hvis den hedder noget andet).
          Filen har kolonnerne: Turreference, Nr., Stop-nummer, Stop-navn, Længdegrad (PLANLAGT), Ankomst-tid (REALTID), Tid (REALTID) (+sekunder), Projektion.
FEJL      [data > Periode_A > list_csv] List.csv mangler 1 kolonne, som værktøjet skal bruge: "Retningsflag".
          Gør: "Retningsflag" findes ikke. Hedder den noget andet i din fil, så skriv under kolonner: > list:  Retningsflag: "<navnet i filen>"
          Filen har kolonnerne: Turnummer, Køredag, Turnummer.
```

Samme filer, målt med analysen:

```
  ADVARSEL (periode A): Details: valgfri kolonne mangler: Projektion (projektions-flag udelades)
  ADVARSEL (periode A): Details: kolonne fra prioritetskæden findes ikke og springes over: Ankomst-dato (REALTID)
  ADVARSEL (periode A): Details: kolonne fra prioritetskæden findes ikke og springes over: Afgangs-dato (REALTID)
  ADVARSEL (periode A): Details: kolonne fra prioritetskæden findes ikke og springes over: Ankomst-dato (PLANLAGT)
  ADVARSEL (periode A): List: valgfri kolonne mangler: Køredag (Køredag udelades)
FEJL: Kolonne-/filtjek fejlede - ret input eller config og kør igen:
  - Periode A: Details (Details.csv): PÅKRÆVEDE kolonner mangler: Breddegrad (PLANLAGT)
  - Periode A: Details (Details.csv): ingen af datokolonnerne findes (mindst én påkrævet): Ankomst-dato (REALTID), Afgangs-dato (REALTID), Ankomst-dato (PLANLAGT)
  - Periode A: List (List.csv): PÅKRÆVEDE kolonner mangler: Retningsflag
```

(Af pladshensyn er advarslerne om tids-kolonnerne udeladt her; de kommer på samme form.) Linjerne under `FEJL` er dem, der skal rettes. `ADVARSEL` er ikke fatale.

Andre fejl, målt:

| Problem i filen | Hvad værktøjet siger |
|---|---|
| Komma i stedet for semikolon | Alle påkrævede kolonner meldes manglende (hele headeren læses som én kolonne): `PÅKRÆVEDE kolonner mangler: Turreference, Stop-navn, Stop-nummer, Breddegrad (PLANLAGT), Længdegrad (PLANLAGT)` og tilsvarende for `List`. |
| Windows-1252 i stedet for UTF-8 | `FEJL: Kan ikke læse headeren i <sti>\Details.csv: 'utf-8' codec can't decode byte 0xe6 in position 2: invalid continuation byte` |
| Filen findes ikke (kørsel) | `Periode A: filen findes ikke: <sti>` under kolonnetjekket. |
| Filen findes ikke (`--list-stops`) | Kun en advarsel `Fil ikke fundet: <sti>`, derefter `0 unikke stop-navne` og exit-kode 0. Tjek stien, hvis listen er tom. |
| `Turnummer` i List svarer ikke til `Turreference` i Details | Kolonnetjekket består, men alle ture kasseres med årsag `ingen_retningsflag` ("ingen_retningsflag: N" i loggen). Hvis ingen tur matcher, stopper kørslen derefter med en Python-fejl (`ValueError: cannot concatenate unaligned mixed dimensional NDFrame objects` i `_day_table`): det er en fejl i v2.1, ikke i dine data. Årsagen står i linjen lige over fejlen. `kasserede_ture.csv` og `kvalitet.csv` er skrevet. |

## 7. Hvad er afprøvet, og hvad er IKKE afprøvet

**Afprøvet i HAFAS.fleet 2026-11-27** (trin for trin med skærmbilleder, fem eksporter af 3A og rute 111, alle kørt gennem værktøjet): menuvejen, filtre, kolonnevalget for turlisten, eksportdialogen og eksport-oversigten (afsnit 2); at Details kommer med fluebenet "Tur-detaljer" med 52 faste kolonner og ikke har sin egen kolonnedialog (afsnit 4.2); formatet (afsnit 3); at den første `Turnummer` er nøglen (afsnit 4.1); det mindste kolonnesæt på en rigtig eksport (afsnit 4.2); "optimerede trackpoints" og vinkestrækninger, afprøvet på rute 111 (afsnit 2).

**IKKE afprøvet:**

1. **En eksport uden "Alle kolonner"**: om den lange tur-nøgle så stadig kommer med forrest i `List.csv` (afsnit 4.1).
2. **Filtype Excel** i eksportdialogen, og hvad en gemt profil husker (afsnit 2).
3. **Andre datoformater og andre HAFAS-versioner.** Andre kolonnenavne kan læses med `kolonner:` i config (afsnit 6); det er afprøvet på en kopi af en rigtig eksport med omdøbte kolonner, men ikke på en eksport fra en anden HAFAS-version eller med engelsk brugerflade. HAFAS' versionsnummer står ikke i eksportfilerne.
4. **Windows PowerShell 5.1.** Kommandoerne i README er kørt i PowerShell 7. I Windows PowerShell 5.1 er et udvalg kørt (2026-11-27, stier med æ, ø og å): `tjek_config.py`, `analyse_v2.3.py --max-trips`, `turtabel_v1.2.py` og `pytest` på én testfil; alle virkede. Resten af README's kommandoer er ikke kørt i 5.1.
