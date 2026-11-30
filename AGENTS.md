# AGENTS.md: instruktion til en kodeagent

Denne mappe er et Python-værktøj, der måler bussers køretid, fart og kørselskomfort på en eller flere strækninger ud fra realtids-GPS (HAFAS-eksport), før og efter en vejændring (bump, indsnævring m.m.) eller for én periode alene, og laver en selvstændig HTML-rapport (en præsentationsrapport med få fund og lidt interaktion). Andre anvendelser (én periode, køretid gennem et kryds, analyse af bestemte ture via output pr. tur): README, "Anvendelser". Læs [README.md](program/README.md) for brugen, [metode_og_rapportering.md](vejledning/metode_og_rapportering.md) for, hvad der rapporteres, hvordan og hvorfor, og [formidling_og_grafik.md](vejledning/formidling_og_grafik.md), før du laver eller ændrer en rapport. Dansk i tekst og rapport, engelsk i kode.

## Mappestruktur

Roden er holdt til det, brugeren selv rører. Alt andet ligger i to mapper:

| Sted | Indhold | Hvem |
|---|---|---|
| `ny_analyse.bat` | Opretter en analysemappe (den nemme vej) | brugeren |
| `README.md` | Kort vejledning til brugeren (forsiden på GitHub) | brugeren |
| `analyser\` | Én YAML-fil pr. afsluttet analyse i hele landet (regel 6, `analyser\README.md`); `analyser\kort\` har vejkortet pr. analyse (OpenStreetMap-data, ODbL) | brugeren og dig |
| `nationale_analysekonklusioner.md`, `.html` | Oversigt over `analyser\` (tabel; HTML med graf, filtre, tegning af fartdæmperen og kort pr. analyse); laves af `program\lav_konklusioner_html.py`, rettes aldrig i hånden | brugeren |
| `AGENTS.md`, `CLAUDE.md` | Denne fil (`CLAUDE.md` peger hertil) | dig |
| `LICENSE`, `THIRD_PARTY_NOTICES.md`, `CONTRIBUTING.md`, `.gitignore`, `.gitattributes` | Licens (MIT), tredjepartslicenser, sådan bidrager man, git-opsætning (`.bat` med CRLF, analysedata holdes ude) | dig |
| `vejledning\` | `eksportvejledning_HAFAS.md`, `metode_og_rapportering.md`, `formidling_og_grafik.md`, `kilder\` (vejregler, bumptegninger) | brugeren og dig |
| `program\` | Alle scripts, `rapport\`, `skabeloner\`, `tests\`, `eksempler\`, `config_eksempel.yaml`, `requirements.txt`, teknisk `README.md`, `CHANGELOG.md`, `VERSION` | dig |

Brugerens analyser ligger uden for værktøjsmappen, i `trackpoint_analyser\<navn>\` ved siden af den.

## Regler for dig

1. **Ret ikke beregningen.** `analyse_v2.3.py` (og den forrige `analyse_v2.2.py`), `komfort_v1.1.py` (og den forrige `komfort_v1.0.py`), `zonetid.py`, `turtabel_v1.2.py` (og den forrige `turtabel.py`), `standsning_v1.0.py` og `rapport\lav_rapportdata_v1.3.py` (og den forrige v1.2) er verificerede. Behov for en ændring: lav en ny fil med nyt versionsnummer (`analyse_v2.4.py`), behold den forrige, kør afstemningen nedenfor, og fjern så den version, der nu er to versioner gammel (`git rm`). Repoet har kun den nuværende og den forrige version af hver programfil; ældre versioner hentes fra en release-zip eller et tag `v*` på GitHub. Bruger en fil kode fra den version, der fjernes, så flyt koden uændret over i den (det er ikke en ny version, så længe beregningen er den samme).
2. **Spørg brugeren**, før du vælger perioder, strækningernes ender, elementernes koordinater, udvalget (hverdage/helligdage) **og rapporttype og budskab** ([formidling_og_grafik.md](vejledning/formidling_og_grafik.md), afsnit 1). Det er brugerens beslutninger. Hvordan koden køres, afgør du selv.
2b. **Data forsvinder.** HAFAS gemmer kun ca. 3 måneder tilbage. Er der en ændring på vej, så sig til brugeren, at før-perioden skal eksporteres nu; den kan ikke genskabes bagefter. Mangler der en før-periode, kan du stadig køre kæden med kun periode A (niveauer, ingen sammenligning).
3. **Rådata, tur-id'er og ping-udtræk hører ikke hjemme i rapporten eller i filer, der deles.** `rapportdata.json`, `overblik.md`/`.csv` og HTML-rapporten indeholder kun aggregerede tal. `turtabel.csv` har tur-id og er til brugerens egen udforskning.
4. **Skriv output med æøå til fil**, og læs filen. Sæt `PYTHONUTF8=1`, brug UTF-8 på al fil-I/O. Brug ikke æøå i identifiers i egen kode.
5. **Store filer:** `analyse_v2.3.py` (som v2.2) læser `Details.csv` i to gennemløb i bidder og holder kun rækkerne mellem de to stop i hukommelsen. Målt: 1,3-1,5 GB (ca. 9 mio. rækker) brugte højst 1,2-1,7 GB RAM og ca. 4-8 min pr. periode; 3,4 GB (24 mio. rækker) højst 2,2 GB RAM og ca. 9 min. Kør periode for periode, og kør de lange trin i baggrunden.
6. **Tilføj analysen til de nationale analysekonklusioner, når rapporten er færdig.** Én YAML-fil pr. analyse i `analyser\` (felterne: `analyser\README.md`). (a) `python program\lav_konklusion.py --rapportdata <resultat\rapportdata.json> --out <resultat\konklusion.yaml>` (bat valg 6; kryds: `--overblik <overblik.csv> --config <config.yaml>`; flere strækninger: `--straekning <id>`) skriver tallene, præcis rapportens nøgletal. (b) Udfyld felterne med `UDFYLD` sammen med brugeren, og tjek dem med "tjek" (se nedenfor, hvad du skal spørge om). (c) `python program\lav_konklusioner_html.py --tilfoej <konklusion.yaml>` (bat valg 5) tjekker filen, kopierer den til `analyser\<vej>_<by>_<år>.yaml`, henter vejkortet til `analyser\kort\` (én Overpass-forespørgsel; fejler den, laves oversigten uden kort, og `python program\lav_vejkort.py <fil>` henter det senere) og laver `.md` og `.html` igen; en fejl nævner fil og felt. (d) Del via repoet: forbered en pull request med filen, kortfilen og de to oversigtsfiler (eller, hvis brugeren ikke bruger git, en issue-tekst med filens indhold). Send ikke selv; brugeren godkender. Ret ikke andres filer i `analyser\`. Det, du spørger brugeren om: vej, by, linjer, vejtype, område, buslommer, parkering på vejen, bustype, ændring, fartdæmpernes type (bumptypens navn fra vejreglerne; `antaget: true`, hvis typen ikke er opmålt) og antal, hastighedsgrænse før og efter, ved kryds hvor hvert punkt ligger, forbehold, sammenligning med vejregler og kontaktperson. Bustype: tæl "Busnummer" i `List.csv` pr. periode (hvilke numre, og om det er de samme før og efter), og bed brugeren om drivmiddel og længde for numrene; HAFAS-eksporten har dem ikke. Ret ikke tallene, scriptet har skrevet. Kom flere ændringer på samme tid (fx bump og ny hastighedsgrænse), så skriv i `forbehold`, at tallene ikke kan skille dem ad. Kontaktperson = GitHub-brugernavn; navn og organisation er valgfrie; ingen mail eller telefon (filen er offentlig). Regel 3 gælder: kun aggregerede fund.
7. **Ændrer du noget i pakken** (tekst, tegning, ny fil, ny beregningsfil), så skriv en linje øverst under `## [Ikke udgivet]` i `program\CHANGELOG.md` (dato, hvem: organisation, evt. navn eller GitHub-brugernavn, hvad, filer). Skal ændringen deles: følg README afsnit 11 (pull request mod repoet på GitHub). Pusher du selv til `main` (efter brugerens ok), så udgiv i samme omgang: nyt versionsafsnit og `program\VERSION` efter MAJOR/MINOR/PATCH; workflowen `.github\workflows\udgiv.yml` laver tag `vX.Y.Z` og GitHub Release (afsnittet "Vedligeholdelse af repoet"). `[Ikke udgivet]` må ikke ligge på `main`, for så er zip-filen under Releases ikke den nyeste. Får brugeren en ny udgave: hent den med git (eller som zip fra GitHub), og flet efter afsnit 11; kør testene bagefter. Læg ikke nye filer i roden (roden har kun `README.md`, `ny_analyse.bat`, `analyser\`, `nationale_analysekonklusioner.md` og `.html`, `AGENTS.md`, `CLAUDE.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `CONTRIBUTING.md`, `.gitignore` og `.gitattributes`).

## Rækkefølge af kommandoer

**Brugeren kan ikke Python:** brug den nemme vej (README, "Den nemme vej"). `ny_analyse.bat --navn "<navn>"` opretter analysemappen (`trackpoint_analyser\<navn>\` ved siden af værktøjet) med `config.yaml` (den fulde config med guide: `[UDFYLD]`, `[KAN SLETTES]`, `[RØR IKKE]`; `analysetype: straekning` eller `kryds`; strækninger under `straekninger:`) og `koer_analyse.bat`. `koer_analyse.bat <0-7>` kører et trin uden menu (0 installér og test, 1 stoppesteder pr. retning med forslag til start/slut ud fra retningens yderste punkter, OBS hvis en retning er byttet om, fundne stoppesteder og `kontrolkort.html`, 2 prøve, 3 fuld kæde (kryds: analyse, turtabel og kryds-rapport), 4 rapport igen, 5 tilføj `resultat\konklusion*.yaml` til de nationale analysekonklusioner, 6 lav konklusionsfilen (flere strækninger: én pr. strækning), 7 tjek config og tegn kontrolkortet igen; regel 6). Før valg 1-4 kører `program\skabeloner\tjek_config.py` (exit 1 ved fejl); det tjekker også første række i datafilerne: mangler en kolonne, siger det hvilken i hvilken fil, viser filens kolonner og foreslår det nærmeste navn. Hedder kolonnerne noget andet end i HAFAS (anden eksport eller HAFAS-version), skrives de under `kolonner:` i config (nøgle = HAFAS-navnet, værdi = navnet i filen; se `program\config_eksempel.yaml`); analysen, turtabellen og `forbered.py` læser så de navne, og output har de sædvanlige kolonnenavne. Valg 2-4 kører på `resultat\config_beregnet.yaml` (`program\skabeloner\forbered.py config`: absolutte datastier, `bump_vinduer` pr. strækning = bumpets position ± `radius_m`, standard 30 m, og `rapport.stoppesteder` fra `resultat\stoppesteder_hafas.yaml`, når feltet er tomt). Programversionerne står i én blok øverst i `koer_analyse.bat`. Hjælp brugeren med at udfylde config'en, og kør `tjek_config.py`, før du kører kæden; kæden er den samme som nedenfor.

```powershell
python "$V\skabeloner\tjek_config.py" --config "$P\config.yaml"                                 # tjek (exit 1 ved fejl); --trin stopnavne er mildere
python "$V\skabeloner\forbered.py" stopnavne --config "$P\config.yaml" --out "$P\stopnavne.txt"  # stop pr. retning, forslag, stoppesteder (ca. 1 min pr. GB)
python "$V\skabeloner\forbered.py" kort --config "$P\config.yaml" --out "$P\kontrolkort.html"   # alle punkter på et kort (--uden-net: hent ikke vejkortet)
python "$V\skabeloner\forbered.py" config --config "$P\config.yaml" --out "$P\resultat\config_beregnet.yaml"
```

`$V` = `program\` i denne mappe (der, hvor `analyse_v2.3.py` ligger), `$P` = projektmappen med config og data. PowerShell 7.

```powershell
$env:PYTHONUTF8 = "1"
python -m pip install -r "$V\requirements.txt"

# 0. Test at værktøjet virker (ingen data nødvendig, ca. 1 min)
python -m pip install pytest                           # valgfri; uden pytest: kør filerne enkeltvis (README afsnit 9)
python -m pytest "$V\tests" -q                         # eller: python "$V\tests\test_v2.py" osv.

# 1. Opsætning (README, trin 1-5): config fra config_eksempel.yaml, stopnavne, punkter, prøvekørsel
python "$V\analyse_v2.3.py" --config "$P\min_config.yaml" --list-stops
python "$V\analyse_v2.3.py" --config "$P\min_config.yaml" --max-trips 300 --debug --output-dir "$P\prove"

# 2. Fuld kørsel pr. periode, med segmenter til komfort og zonetid
python "$V\analyse_v2.3.py" --config "$P\min_config.yaml" --period A --output-dir "$P\ud_A" --export-segments
python "$V\analyse_v2.3.py" --config "$P\min_config.yaml" --period B --output-dir "$P\ud_B" --export-segments

# 2b. Turtabel (én række pr. tur: køretid pr. stykke, tid pr. punkt, time, rute) + overblik pr. time og periode
python "$V\turtabel_v1.2.py" --config "$P\min_config.yaml" --a "$P\ud_A" --b "$P\ud_B" --out "$P\ud"
# Kryds (i stedet for trin 3-5): rapport over køretid pr. stykke, rute og planlagt tur (README, "Kryds")
python "$V\rapport\lav_kryds_rapport.py" --config "$P\min_config.yaml" --turtabel "$P\ud\turtabel.csv" --out "$P\ud\kryds_rapport.html"

# 3. Komfort pr. tur
python "$V\komfort_v1.1.py" --segments "$P\ud_A\segmenter.csv" --config "$P\min_config.yaml" --out "$P\ud_A\komfort.csv"
python "$V\komfort_v1.1.py" --segments "$P\ud_B\segmenter.csv" --config "$P\min_config.yaml" --out "$P\ud_B\komfort.csv"
# flere strækninger: komfort_<id>.csv skrives ved siden af --out (komfort_v1.1.py; v1.0 kan kun én strækning)

# 4. Zonetid: ekstra køretid pr. element (kræver elementer, udvalg og zonetid i config). Uden --b: tid pr. zone for én periode
python "$V\zonetid.py" --config "$P\min_config.yaml" --a "$P\ud_A" --b "$P\ud_B" --out "$P\ud"

# 5. Rapport: rapportdata.json, derefter én HTML-fil
python "$V\rapport\lav_rapportdata_v1.3.py" --config "$P\min_config.yaml" --a "$P\ud_A" --b "$P\ud_B" --turtabel "$P\ud\turtabel.csv" --zonetid "$P\ud\zonetid.json" --out "$P\ud\rapportdata.json"
python "$V\rapport\byg_rapport.py" --data "$P\ud\rapportdata.json" --out "$P\ud\rapport.html"
```

`analyse_v2.3.py` skriver en harmløs advarsel "ukendte nøgler i config ignoreres" om `analysetype`, `elementer`, `straekninger`, `udvalg`, `zonetid` og `rapport`; de læses af trin 3-5 og den nemme vej. `kolonner:` læses af `analyse_v2.3.py`, `turtabel_v1.2.py`, `forbered.py` og `tjek_config.py` (v2.2 og `turtabel.py` kender den ikke); nøglelisten står i `KOLONNER` i `tjek_config.py`, `COLUMNS` i `analyse_v2.3.py` og `LISTE_NOEGLER` i `turtabel_v1.2.py`, og `test_kolonnemapping.py` tjekker, at de er ens. Hele nøglesættet står i `program\skabeloner\tjek_config.py`; får et program en ny config-nøgle, så tilføj den dér (testen `test_tjek_config.py` sammenligner med programmernes `DEFAULTS`).

**Genskab eksemplet:** kopiér `program\eksempler\config_kvaglundvej.yaml` og ret kun de fire datastier; resten kan stå.

**Kun én periode** (ingen før-måling): udelad B overalt (`--period A`, ingen `--b`, ingen B-blok i `periods:`/`data:`). Hele kæden virker, og rapporten viser niveauer og skjuler sammenligningerne. Bygger du på en før/efter-config, så skriv `rapport.titel`, `undertitel`, `straekning_tekst` og `forbehold` om (de taler om en ændring), sæt `rapport.periode_navn`, og navngiv elementerne, så de passer til perioden (rapporten skriver "ved bumpene" ud fra `type: bump`). Se README, "Én periode". **Flere strækninger:** definér dem under `straekninger:` i config (id, navn, fra, til, elementer); komfort og zonetid regnes pr. strækning, og rapporten får en strækningsvælger. En config med `komfort: fra/til` er én strækning (bagudkompatibelt).

## Sådan verificerer du

1. **Tests** (trin 0): 139 tests, ingen data nødvendig (bl.a. `test_v2` mod `analyse_v2.3.py` (sæt `ANALYSE_FILE=analyse_v2.2.py` for den forrige), `test_kolonnemapping` 14 (kolonner: i analyse_v2.3, turtabel_v1.2, forbered og tjek_config), `test_komfort`, `test_zonetid`, `test_turtabel`, `test_rapport_v12`, `test_rapport_v13` 9, `test_konklusioner_html` 7, `test_lav_konklusion` 4, `test_vejkort` 4 (uden net), `test_tjek_config` 21 og `test_python310` 2 (al Python i pakken skal kunne køre på Python 3.10); `test_konklusioner_html` tjekker også, at alle filer i `analyser\` er gyldige, og at `nationale_analysekonklusioner.md`/`.html` er lavet igen; browsertestene springes over uden playwright).
2. **`kvalitet.md` i hver output-mappe** efter trin 2: antal beholdte og kasserede ture pr. årsag. Næsten alle `stop_ikke_fundet` = forkerte stopnavne eller omvendt retning. Alle `ingen_retningsflag` = `Turnummer` matcher ikke `Turreference`, eller `Retningsflag` mangler.
3. **`kvalitet_pr_dag.csv`**: dage med høj kasseret-andel i træk = omkørsel eller ændret stopnavn. Beslut sammen med brugeren, om dagene skal stå som forbehold i rapporten.
3b. **Turtabel** (trin 2b): konsollen skal skrive "køretid = tid ved til-punkt minus tid ved fra-punkt i N af N tilfælde" og "0 uden tidspunkt". Ellers er `result.csv` og `segmenter.csv` ikke fra samme kørsel.
4. **Gennemsnitlig nærmeste afstand** nederst i `analyse_log.txt`: få meter pr. punkt. Hundreder af meter = punkt eller `point_order` er forkert (opdages ikke automatisk).
5. **Afstemning af kæden** (gør det, før du melder færdig):
   - Antal ture i `zonetid.md` (n) og i rapportens omfangslinje er de samme som antal gyldige hverdagsture i `result.csv` + `komfort.csv` (tom `Log`, ingen `stoprække_` i `Flag`, `status = ok`).
   - `zonetid.md`: "ekstra i alt" er forskellen på gennemsnitlig køretid efter og før i zonerne (ikke medianen i rapportens nøgletal; de to ligger tæt, men ikke ens).
   - Elementernes positioner i `zonetid.md` ligger, hvor du forventer langs strækningen (meter fra startpunktet).
   - Åbn `rapport.html` i en browser: ingen fejl i konsollen, alle grafer har data, ingen vandret scroll på 375 px bredde, tallene i nøgletal og tabel er de samme som i `rapportdata.json`. Ved flere strækninger: skift strækning og tjek, at alt skifter; ved én periode: ingen før/efter-tekst.
   - **Kontrastkontrol:** rapporten beregner selv WCAG-kontrast for farverne i `:root` ved indlæsning og skriver advarsler i konsollen (`window.RAPPORT_KONTRAST` er tom, når alt består: tekst mindst 4,5:1, datamærker mindst 3:1). Ret farverne, hvis der er advarsler.
   - **Formidlings-review inden deling:** giv en ekstra agent **kun teksten og screenshots** (ikke kode, ikke `rapportdata.json`), og bed om højst 12 fund efter [formidling_og_grafik.md](vejledning/formidling_og_grafik.md), afsnit 10. Reglen om rådata i regel 3 gælder også her.
   - Har du et facit (tidligere kørsel), så sammenlign celle for celle og accepter ikke "tæt på".
6. **Ny strækning, første gang:** kør trin 1-3 for kun én periode og se på `result.csv`, `komfort.csv` og `kvalitet.md`, før du bruger tid på de lange kørsler.

## Faldgruber (målt)

- **HAFAS gemmer kun ca. 3 måneder tilbage.** Før-perioden skal eksporteres, før ændringen sker; ellers er den væk.
- **Stoppesteder har én position pr. side af vejen** (pr. kørselsretning). Angiv dem med `retning` under `rapport.stoppesteder`; fartprofil og kort viser dem pr. retning, og rapporten bruger dem til standsning ved stop.

- **Stoprækkers tidsstempel ligger efter passagen:** median ca. 8-9 s og 75-85 m efter bussens nærmeste passage. Stop-rækker bruges derfor ikke til fart/komfort/zoner; ture med et målepunkt matchet på en stoprække flagges (`stoprække_<punkt>`) og udelades fra udvalget.
- **Omkørselsdage:** dage, hvor bussen ikke kører strækningen, kasseres som `stop_ikke_fundet`. Tjek `kvalitet_pr_dag.csv`, og skriv dagene i `rapport.forbehold`.
- **Ping-rate:** 1 s mod 2 s mellem pings kan ændre sig mellem perioder og påvirker nøjagtigheden af punktmålinger (tilfældig fejl op til ca. ±0,5-1 s pr. tur). Sammenlign gennemsnitligt ping-interval for A og B; brug medianer og antal ture, ikke enkelte ture.
- **`Retningsflag` mangler i HAFAS' standardopsætning** af turlisten. Sæt flueben i "Alle kolonner" i eksportdialogen (eller slå kolonnen til), og "Tur-detaljer" + "med trackpoints" for at få `Details.csv` ([eksportvejledning_HAFAS.md](vejledning/eksportvejledning_HAFAS.md), afsnit 2).
- **"Kun med optimerede trackpoints" må ikke bruges:** 92 % færre pings, og køretiden flyttede sig i 80 af 93 ture (målt). **Fluebenet "Vinkestrækninger" kan være fra:** det giver kun stop-rækker "Start/Slut vinkestrækning" på nabostoppenes position (ingen ekstra pings), som står som stoppesteder i `stopnavne.txt`; vælg dem aldrig som start, slut eller stoppested. På ruter med vinkestrækninger tæller af- og påstigning mellem faste stop som anden standsning (rute 111: højst 20,6 % af standsningerne).
- **Dublet-`Turnummer`** i turlisten: den første kolonne bruges; tjek at en værdi findes som `Turreference` i Details. Den anden (det planlagte turnummer) bruges af turtabellen; har den et andet navn, så skriv det under `kolonner: list: "Turnummer (planlagt)"`.
- **Andre kolonnenavne end HAFAS':** uden `kolonner:` stopper analysen med "PÅKRÆVEDE kolonner mangler". Valg 7 (`tjek_config.py`) viser filens kolonner og nærmeste navn; skriv dem under `kolonner:`. Dato og tid står ikke under `kolonner:`, men i `date_columns`/`time_columns` (prioriteret liste).
- **Retning 1/2** bestemmes af HAFAS, ikke af dig. `point_order` for retning 2 er normalt retning 1 bagfra. Rapporten finder selv ud af, hvilken retning der kører mod strækningens slutpunkt.
- **Komfort kræver en ret strækning** (projektion på linjen fra `fra` til `til`) og fuld passage uden huller over 10 s. Buede strækninger egner sig ikke.
- **1 s-gitteret udelader det sidste ping i korridoren** (`np.arange` med epoke-sekunder, `1e-9` forsvinder i float-præcision) i `komfort_v1.0.py` og `zonetid.py`. Det påvirker højst de yderste 1-2 s uden for strækningen og er ikke rettet, så tallene er sammenlignelige. Konstruerede testture skal derfor fortsætte ca. 15 m forbi enden (se `tests/syntetisk.py`).
- **Elementer skal ligge på linjen** (højst `komfort.korridor_sideafstand_m` fra den) og inden for strækningen; ellers stopper `zonetid.py` eller advarer.
- **æøå/UTF-8:** konsol-output med æøå kan crashe på Windows (cp1252). Skriv til fil. Kolonnenavne i `result.csv` indeholder æøå (`Køredag`, `køretid`); brug string-adgang.
- **Gamle analysemapper:** alle udgivne `koer_analyse.bat` (1.6.0-1.13.0) kalder kun programmer, der stadig er i værktøjet (målt i 1.14.0: en bat fra 1.9-tiden kørte valg 4 uden fejl). Skal en gammel analyse bruge de nyeste versioner, så kør `ny_analyse.bat` igen, eller kopiér `program\skabeloner\koer_analyse.bat` ind og ret `VAERKTOEJ` øverst. En rapportdata.json version 1.1 (fra `lav_rapportdata.py`) kan ikke bygges igen: `byg_rapport.py` siger det på dansk; lav rapportdata igen (valg 4).
- **Hukommelse:** `analyse_v2.1.py` (fjernet i 1.14.0; findes i ældre releases) holdt hele `Details.csv` i hukommelsen (ca. 20 GB RAM til en fil på 3,4 GB). Brug `analyse_v2.3.py` (eller v2.2), som kun holder rækkerne mellem de to stop (målt højst 2,2 GB RAM på samme fil, samme resultat). Stopnavnene i config afgør, hvor meget der holdes: stop langt fra strækningen = flere rækker.

## Rapporten: tilpasning

- **Standsning (v1.3):** to definitioner. *Ved stop*: bussen kommer under 3,6 km/t højst 40 m fra et stoppested i `rapport.stoppesteder` (på sin side af vejen). *Nogen standsning*: under 3,6 km/t et sted på strækningen, også i kø og ved kryds. Standard er ture uden standsning ved stop; mangler stoppesteder, findes kun 'nogen standsning'. Hvert afsnit skriver, hvilken definition det bruger. Ekstra køretid pr. element (zonetid) er altid ture uden nogen standsning.
- **Valg og datagrundlag (v1.2 og v1.3):** rapporten har synlige valg for dage, rute og time (standard: `udvalg.dagtype`, alle ruter, alle timer; titlen gælder standardvalget, og linjen under den siger det). Zonetid følger ikke valgene. Fravalgte ture står med antal og andel; få ture vises og markeres OBS. "Om strækningen" læser `rapport.vej` (vejtype, hastighed, bumptype, andre_foranstaltninger): spørg brugeren om dem (regel 2), `byg_rapport.py` advarer, hvis de mangler.
- **Farver og skrift:** CSS-variablerne øverst i `program\rapport\skabelon_v1.3.html` (`:root`; `skabelon_v1.2.html` til rapportdata v1.2). Kør `byg_rapport.py` igen. Graferne læser de samme variabler.
- **Tekster:** sektionen `rapport:` i config (titel, undertitel, retningsnavne, stoppesteder, forbehold, kilde, målenoter). Mangler en tekst, bruges en neutral standardtekst.
- **Kort:** `rapport.kort: true` giver et vejkort (SVG, `program\vejkort.js`, samme som i `nationale_analysekonklusioner.html`) med zoom og træk. `byg_rapport.py` henter én gang OpenStreetMap-data (Overpass) til `vejkort.json` ved siden af `rapportdata.json`; rapporten virker derefter uden internet, og der hentes ingen kortfliser. `--uden-kort` springer hentningen over (så vises kun punkterne). Slået fra som standard.
- **Læs [formidling_og_grafik.md](vejledning/formidling_og_grafik.md), før du ændrer titler, tekst, farver eller grafer i skabelonen;** guiden er eksempler, ikke love. Titlen siger, hvad og hvor der er målt; et fund står først i titlen, når det er verificeret (Anthon 2026-11-19). Pladsholdere i titlen giver en advarsel fra `byg_rapport.py`.
- **Egen skabelon:** kopiér `skabelon_v1.3.html`, behold de fem mærker (`{{TITEL}}`, `__RAPPORTDATA__`, `/*__ECHARTS__*/`, `/*__VEJKORT_JS__*/`, `/*__VEJKORT_CSS__*/`), og kald `byg_rapport.py --skabelon <fil>`.
- Datafelterne i `rapportdata.json` er beskrevet øverst i `rapport\lav_rapportdata_v1.3.py` (v1.2: `rapport\lav_rapportdata_v1.2.py`).

## Regler for rapporttekst

Reglerne står i [metode_og_rapportering.md](vejledning/metode_og_rapportering.md), afsnit 5, og [formidling_og_grafik.md](vejledning/formidling_og_grafik.md), afsnit 2-4. Det, der er specifikt for pakken:

- **Komfort = passagerkomfort i kørslen på hele strækningen** (opbremsning og acceleration langs vejen), ikke stødet over selve bumpet; det kan GPS hvert sekund ikke måle. Skriv aldrig, at et bump "er hårdt".
- **Intervaller kan ikke lægges sammen**; skriv det ved tabellen.
- Rapporten er en præsentationsrapport med få fund og lidt interaktion (få valgknapper, ingen tabeller med rådata).

## Filer

| Fil | Hvad |
|---|---|
| `program\analyse_v2.3.py` | Hovedværktøj: HAFAS-eksport + config -> `result.csv`, kvalitet, `segmenter.csv`. Læser store filer i bidder. Læser andre kolonnenavne via `kolonner:` i config. |
| `program\analyse_v2.2.py` | Forrige version (samme resultater uden `kolonner:`). Bliver i pakken, til der kommer en ny version (regel 1). |
| `program\komfort_v1.1.py`, `program\komfort_v1.0.py` | Komfort pr. tur og strækning ud fra `segmenter.csv`. v1.1 er en tynd indpakning (flere strækninger) om v1.0, der holder den verificerede beregning; begge skal være der (regel 1). |
| `program\turtabel_v1.2.py` | `turtabel.csv` (én række pr. tur til Excel/Power BI) og `overblik.md`/`.csv` (køretid pr. stykke pr. time og periode). Samler kun; ingen ny beregning. Læser rute og planlagt turnummer via `kolonner:`. Forrige version: `turtabel.py` (v1.1, samme output uden `kolonner:`). |
| `program\rapport\lav_kryds_rapport.py`, `kryds_skabelon.html` | Kryds-rapport (én HTML-fil) ud fra `turtabel.csv`: køretid pr. stykke over døgnet, pr. rute og planlagt tur. Kun HAFAS-data som kilde. |
| `program\zonetid.py` | Ekstra køretid pr. element (zoner, interval). |
| `program\rapport\lav_rapportdata_v1.3.py`, `byg_rapport.py`, `skabelon_v1.3.html`, `vendor\` | Strækningsrapport med valg for dage, rute og time og to definitioner af standsning (kræver `turtabel.csv` og `segmenter.csv`). |
| `program\standsning_v1.0.py` | Standsning ved stop og i alt pr. tur (bruges af rapportdata v1.3; kan køres alene til kontrol). |
| `program\rapport\lav_rapportdata_v1.2.py`, `skabelon_v1.2.html` | Forrige version (v1.2) af rapportens beregning og skabelon; rettes ikke (regel 1). v1.3 henter sine hjælpefunktioner herfra. |
| `program\config_eksempel.yaml`, `program\eksempler\config_kvaglundvej.yaml` | Kommenteret fuld config og et udfyldt eksempel. |
| `ny_analyse.bat`, `program\skabeloner\` | Den nemme vej: opretter en analysemappe med den fulde `config.yaml` med guide (en eller flere strækninger, eller kryds) og `koer_analyse.bat` (menu eller argument 0-7); `tjek_config.py` tjekker config'en før kørsel; `forbered.py` laver stopforslag, fundne stoppesteder, kontrolkort, bump-vinduer og config-info til bat'en. |
| `vejledning\formidling_og_grafik.md` | Guide til rapporttype, budskab, titler, tekst, grafer, farver og tjek før deling. |
| `analyser\`, `program\lav_konklusion.py`, `program\lav_konklusioner_html.py`, `program\lav_vejkort.py` | Én fil pr. afsluttet analyse i hele landet; konklusionsfilen laves ud fra `rapportdata.json` (eller kryds-`overblik.csv`), vejkortet hentes én gang fra OpenStreetMap (Overpass) til `analyser\kort\`, og oversigten `nationale_analysekonklusioner.md`/`.html` laves ud fra alle filerne (regel 6). |
| `vejledning\kilder\README.md`, `vejledning\kilder\bumptyper\` | Vejregler og ældre rapporter om bump og busser (status, version, indholdsfortegnelse, bilag, sidst tjekket) og tegninger af bumptyper. Brug den, når en analyse skal sammenholdes med regler, eller en sag skal underbygges. Tjek status på vejregler.dk igen, før en kilde citeres, og ret "Sidst tjekket". |
| `program\tests\` | Syntetiske tests. |
| `.github\` | Skabeloner til issues og pull requests, og workflows: tests ved hver push og pull request (`tests.yml`) og udgivelse, når `program\VERSION` ændres (`udgiv.yml`). |

## Vedligeholdelse af repoet

Gælder kun, når du arbejder for den, der vedligeholder repoet på GitHub (ikke for en bruger, der laver en analyse).

1. **Push og offentlige handlinger kun efter ejerens ok** i den aktuelle opgave: push, release, kommentarer på issues og pull requests, ændrede indstillinger. Repoet er offentligt, og historikken kan ikke trækkes tilbage.
2. **Commit med repoets egen identitet** (`git config user.name` og `user.email` i repoet, GitHubs noreply-adresse). Ingen personnavne, mailadresser eller interne stier i filer eller commits; hvem = organisationen i CHANGELOG.
3. **Gennemgå en pull request** i denne rækkefølge: (a) ingen rådata, tur-id'er, ping-udtræk, mail eller telefon; (b) beregningsfiler er ikke rettet (en ny beregning er en ny fil); (c) CHANGELOG-linje under `[Ikke udgivet]`; (d) testene er grønne i GitHub Actions. Skriv et udkast til svaret, og lad ejeren poste det.
4. **Udgiv ved hver push til `main`** (regel 7): flyt linjerne fra `[Ikke udgivet]` til `## [X.Y.Z] - ÅÅÅÅ-MM-DD - organisation`, ret `program\VERSION` efter MAJOR/MINOR/PATCH, kør testene, commit og push. Workflowen `udgiv.yml` laver så tag `vX.Y.Z` og en GitHub Release med versionens CHANGELOG-linjer. Tjek bagefter, at releasen er "Latest", og at dens zip har den nye `VERSION`. Den forrige release slettes ikke; dens tag bliver.
5. **Issues:** svar på dansk, kort og med fakta. En ny analysekonklusion fra et issue lægges som fil i `analyser\` med `lav_konklusioner_html.py --tilfoej` (henter også vejkortet) og en pull request (regel 6), med kontaktperson som GitHub-brugernavn.
