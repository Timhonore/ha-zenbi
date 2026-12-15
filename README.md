# Zenbi til Home Assistant

<img src="custom_components/zenbi/brand/icon.png" alt="Zenbi" width="96">

[![Seneste stabile version](https://img.shields.io/github/v/release/Timhonore/ha-zenbi)](https://github.com/Timhonore/ha-zenbi/releases/latest)
[![Validate](https://github.com/Timhonore/ha-zenbi/actions/workflows/validate.yml/badge.svg)](https://github.com/Timhonore/ha-zenbi/actions/workflows/validate.yml)

Uofficiel integration til [Zenbi](https://app.zenbi.dk/home), installeret gennem HACS som et custom repository. Hent familiens skoledata, vis dem på dashboardet, og brug kalendere og huskelister til påmindelser.

Denne vejledning beskriver **seneste stabile version, [v1.3.1](https://github.com/Timhonore/ha-zenbi/releases/tag/v1.3.1)**. Integration og kort bruger versionsnummeret `1.3.1`. Se [udgivelserne](https://github.com/Timhonore/ha-zenbi/releases) for ændringshistorik.

## Indhold

- [Funktioner](#funktioner)
- [Installation](#installation)
- [Opdatering](#opdatering)
- [Entiteter og data](#entiteter-og-data)
- [Zenbi Card](#zenbi-card)
- [Påmindelser og blueprints](#påmindelser-og-blueprints)
- [Indstillinger og login](#indstillinger-og-login)
- [Fejlfinding](#fejlfinding)
- [Begrænsninger og privatliv](#begrænsninger-og-privatliv)
- [Udvikling og test](#udvikling-og-test)

## Funktioner

| Område | Funktioner i v1.3.1 |
| --- | --- |
| Lektier | Samlet og pr. barn, antal kommende lektier og tekst i sensorattributter |
| Opgaver | Samlet og pr. barn; vises sammen med lektier i kortet |
| Kalendere | Kontoens kalender, kalender pr. barn og lektiefrister pr. barn |
| Skoleskema | Separat fane med tidspunkter og aktiviteter, hentet fra kalenderen under Zenbis ugeplan |
| Støtte i skemaet | Et støttepunkt med præcis samme start/sluttid for samme barn samles med faget, fx **Naturfag m. Støtte** |
| Ugeplaner | Visning pr. barn eller alle børn, ugenumre, forrige/næste uge og **Denne uge** |
| Beskeder | Hentede beskeder og særskilt ulæsttal; fælles for kontoen |
| Opslag | Aktive opslag fra Zenbis forside med titel og tekst; fælles for kontoen |
| Børneprofiler | Navn, klasse og Zenbi-profilbillede, når oplysningerne er tilgængelige |
| Dashboardkort | Visuel editor, valg af emner, standardbarn, flere konti, profilbilleder og mobilvisning med vandrette faner |
| Fagpåmindelser | Flere børn og telefoner; valgfrit både dagen før og samme morgen; fag og huskebesked kan ændres |
| Huskeliste fra ugeplanen | **Husk i morgen** pr. barn og påmindelse om daterede medbring-beskeder, fx biblioteksbog eller turtaske |
| TTS | Valgfri annoncering på flere kompatible højttalere; børnenes beskeder samles pr. højttaler |
| Forbindelse | Automatisk sessionsfornyelse, genlogin i HA ved behov og status for hver datakilde |

## Installation

### Krav

- Home Assistant **2025.6.0 eller nyere**.
- En Zenbi-konto med adgang til de ønskede børn og skoledata.
- HACS, hvis du vil installere og opdatere gennem HACS.
- Home Assistant Companion App på modtagernes telefoner, hvis du vil bruge telefonnotifikationer.
- En opsat TTS-tjeneste og højttalere med annonceunderstøttelse, hvis du vil bruge oplæsning.

### Gennem HACS

1. Åbn **HACS → ⋮ → Custom repositories / Brugerdefinerede repositories**.
2. Tilføj `https://github.com/Timhonore/ha-zenbi`, og vælg **Integration**.
3. Find **Zenbi**, download den seneste stabile version, og genstart Home Assistant.
4. Åbn **Indstillinger → Enheder og tjenester → Tilføj integration → Zenbi**.
5. Log ind med din Zenbi-mail og adgangskode. Vælg skole, hvis kontoen har flere.
6. Vælg de børn, der skal oprettes entiteter for.

Integrationens sensorer, kalendere og opdateringsknap oprettes automatisk. Dashboardkortets resource og eventuelle påmindelser opsættes separat nedenfor.

### Manuel installation

Download kildearkivet fra [seneste stabile udgivelse](https://github.com/Timhonore/ha-zenbi/releases/latest). Kopiér `custom_components/zenbi` til `/config/custom_components/zenbi`, genstart HA, og tilføj integrationen som beskrevet ovenfor.

## Opdatering

| Del | Sådan opdateres den |
| --- | --- |
| Integration | Installer opdateringen i HACS, og genstart Home Assistant |
| Zenbi Card | Følger med integrationen; genindlæs dashboardsiden efter genstart |
| Blueprints | Genimporter de blueprints, du bruger, og genindlæs automationerne |

Kortets resource bliver ved med at være **`/zenbi-card/zenbi-card.js`**. Tilføj den kun én gang; du skal ikke ændre URL eller tilføje et versionsnummer ved opdateringer.

**HACS opdaterer ikke allerede importerede blueprints.** Ved genimport genbruges automationernes eksisterende valg af børn, telefoner, tider, TTS-tjeneste og højttalere.

Nye stabile udgivelser publiceres som GitHub-releases, som HACS kan opdage ved sine automatiske kontroller. Hvis du vil kontrollere med det samme, brug **Opdater oplysninger** på Zenbi i HACS. En GitHub-release betyder ikke, at alle HA-installationer får besked øjeblikkeligt.

## Entiteter og data

### Fælles for kontoen

| Type | Navn | Indhold |
| --- | --- | --- |
| Sensor | Alle lektier | Antal daterede lektier fra i dag og frem, med tekst i `items` |
| Sensor | Alle opgaver | Antal daterede opgaver fra i dag og frem, med tekst i `items` |
| Sensor | Beskeder | Antal hentede beskedrækker, med tekst i `items` |
| Sensor | Ulæste beskeder | Antal ulæste element-id'er fra Zenbi |
| Sensor | Opslag | Antal hentede aktive opslag, med tekst i `items` |
| Sensor | Datastatus | `ok` eller `delvis`, samt status for de enkelte datakilder |
| Kalender | Kalender | Kontoens kalenderaftaler |
| Knap | Opdater | Henter en ny opdatering fra Zenbi |

### For hvert valgt barn

Navnene nedenfor får barnets navn foran sig.

| Type | Navn | Indhold |
| --- | --- | --- |
| Sensor | Lektier | Barnets daterede lektier fra i dag og frem |
| Sensor | Opgaver | Barnets daterede opgaver fra i dag og frem |
| Sensor | Ugeplaner | Tilgængelige ugeplaner i den hentede periode |
| Sensor | Husk i morgen | Antal fundne pakkebeskeder til næste dag, med dato og tekst |
| Kalender | Kalender | Barnets skoleskema og øvrige kalenderaktiviteter |
| Kalender | Lektiefrister | Lektier som heldagsaftaler og opgaver ved deres frist |

**Skoleskemaet har ikke en separat sensor.** Til automationer som en idrætsreminder bruges barnets **Kalender**. Kortets **Skoleskema** viser data fra samme relationskalender. Sammenlægning af støttepunkter sker kun i kortet; kalenderens originale aftaler bevares.

HA tildeler selv entity-id'er. Find dine faktiske id'er under Zenbi-integrationens entiteter eller i **Udviklerværktøjer → Tilstande**.

### Sensorattributter

| Attribut | Betydning |
| --- | --- |
| `senest_opdateret` | Tidspunktet for den seneste datahentning |
| `barn_id`, `barn_navn`, `klasse` | Barnets metadata på barnets sensorer |
| `entity_picture` | Zenbi-profilbillede, hvis tilgængeligt |
| `items` | Liste over hentede elementer med tekst og relevante datoer |
| `datakilde` | Sensorens datakilde, fx `homework`, `weekly_plans` eller `weekly_reminders` |
| `vist_antal`, `afkortet` | Hvor mange elementer der vises, og om listen er afkortet |
| `dato`, `kilde` | På **Husk i morgen**: næste dags dato og kilden `ugeplan` |
| `datakilder`, `uden_barnetilknytning` | På **Datastatus**: kildestatus og antal elementer uden sikker barnetilknytning |
| `periode_fra`, `periode_til` | På **Datastatus**: den hentede periode |

Tekstlister i sensorattributter begrænses til **50 elementer** med højst **4.000 tegn pr. element**. Sensorens tilstand kan derfor være højere end `vist_antal`. **Husk i morgen** udledes af hele ugeplanens kildetekst før denne tekstafkortning.

Almindelige kalendere kan hente andre datoperioder via HA's kalender-API. **Lektiefrister** er begrænset til integrationens hentede periode.

## Zenbi Card

Kortet følger med integrationen og kræver ingen ekstra kortpakker.

### Tilføj kortet

1. Aktivér **Avanceret tilstand** på din HA-profil, hvis Ressourcer ikke vises.
2. Åbn **Indstillinger → Dashboards → ⋮ → Ressourcer**.
3. Tilføj `/zenbi-card/zenbi-card.js` som **JavaScript Module**.
4. Genindlæs dashboardet, og tilføj **Zenbi · Skoleoverblik**.

Kortet finder automatisk børn og entiteter fra HA's entitetsregister. Har du flere Zenbi-konti, vælg den ønskede konto i korteditoren.

```yaml
type: custom:zenbi-card
title: Familiens skoleoverblik
max_items: 5
topics:
  - homework
  - calendar
  - timetable
  - messages
  - weekly_plans
  - posts
```

For YAML-dashboards tilføjes resource-URL'en i dashboardets `resources` med `type: module`.

### Emner og visning

| Emne i editoren | YAML-værdi | Viser |
| --- | --- | --- |
| Lektier | `homework` | Lektier og opgaver |
| Kalender | `calendar` | De næste syv dages kalenderaftaler |
| Skoleskema | `timetable` | Den valgte uges skema, opdelt efter dag med start/sluttid |
| Beskeder | `messages` | Fælles beskeder og ulæsttal |
| Ugeplan | `weekly_plans` | Den valgte uges planer |
| Opslag | `posts` | Fælles aktive opslag |

Vælg mindst ét emne under **Emner på kortet**. Uden `topics` vises alle seks emner. Et kort med kun `topics: [timetable]` viser skoleskemaet alene. Skjulte emner har hverken fane eller tilhørende tæller; sensorernes data ændres ikke af kortets valg.

- Fanerne ligger i én vandret række med scroll. Skift mellem emner bevarer dashboardets scrollposition.
- Vælg ét barn eller **Alle børn**. Beskeder og opslag er fælles for kontoen, uanset børnevalget. Et kort med kun fælles emner viser ikke børnevælgeren.
- Ugeplan og skoleskema har ugenumre, pile og **Denne uge**. Valgte uger kan hentes uden for sensorernes normale periode og caches i op til fem minutter.
- Ugeplaner for **Alle børn** samles uden dubletter. Støtte i skoleskemaet tilføjes kun for de børn, som støtten vedrører.
- Tryk på et element for at folde teksten ud. **Vis flere** udvider listen. Kortet følger HA's lyse/mørke tema og tidszone.
- Opdateringsknappen henter data igen. **Åbn Zenbi** åbner den originale webapp.

![Zenbi Card med syntetiske demodata](docs/images/zenbi-card-light.png)

### Standardbarn og profilbilleder

Vælg **Standardbarn** i korteditoren, hvis et bestemt barn skal være valgt, når kortet åbnes, fx i en popup. Valget gælder kun dette kort; du kan stadig skifte barn. Uden et valg vises **Alle børn**. Hvis standardbarnet ikke er tilgængeligt, falder kortet tilbage til **Alle børn**.

Kortet viser fornavne som standard. Klasse og profilbillede hentes fra Zenbi, hvis oplysningerne findes. Under **Børnenes profilbilleder** kan du vælge en eksisterende `person`-entitet og bruge dens billede i stedet. Uden et brugbart billede vises initialer.

Integrationen opretter ikke `person`-entiteter og ændrer ikke personers lokation. Profilmetadata hentes ved integrationsopstart; genindlæs integrationen efter ændringer i Zenbi.

### Kortets YAML-indstillinger

| Felt | Standard / anvendelse |
| --- | --- |
| `type` | Skal være `custom:zenbi-card` |
| `title` | `Skoleoverblik` |
| `max_items` | `5`; antal elementer før **Vis flere**, mellem 1 og 50 |
| `topics` | Alle seks emner; vælg fra tabellen ovenfor |
| `config_entry` | Automatisk første Zenbi-konto; angiv config entry-id for en bestemt konto |
| `default_child` | `all` / ikke angivet; ellers barnets Zenbi-id fra `barn_id` |
| `full_names` | `false`; sæt `true` for fulde navne i børnevælgeren |
| `persons` | Map fra barnets id til en eksisterende HA-person |
| `children` | Valgfri liste til manuel binding af børn og entiteter |
| `homework_entity`, `tasks_entity`, `weekly_plans_entity`, `calendar_entity` | Valgfri manuel binding af lektier, opgaver, ugeplaner og kalender |
| `messages_entity`, `unread_entity`, `posts_entity`, `status_entity`, `update_entity` | Valgfri manuel binding af fælles data og opdateringsknap |
| `show_posts` | Ældre indstilling; `false` skjuler opslag, hvis `topics` ikke er angivet |

Eksempel til et enkelt barn. Erstat `BARNETS_ZENBI_ID` og person-id med dine egne værdier; `persons` er valgfrit:

```yaml
type: custom:zenbi-card
title: Skoleoverblik
# Find id'et i barnets sensorattribut barn_id.
default_child: BARNETS_ZENBI_ID
topics: [homework, timetable, weekly_plans]
persons:
  BARNETS_ZENBI_ID: person.barn
```

<details>
<summary>Avanceret: bind entiteter manuelt</summary>

Brug dine faktiske entity-id'er. Ved manuelle børn bruges deres `id` som `default_child` og nøgle i `persons`. Hvis `id` udelades, bruger kortet `custom-0`, `custom-1` osv.

```yaml
type: custom:zenbi-card
title: Familiens skoleoverblik
homework_entity: sensor.zenbi_alle_lektier
tasks_entity: sensor.zenbi_alle_opgaver
calendar_entity: calendar.zenbi_kalender
messages_entity: sensor.zenbi_beskeder
unread_entity: sensor.zenbi_ulaeste_beskeder
posts_entity: sensor.zenbi_opslag
status_entity: sensor.zenbi_datastatus
update_entity: button.zenbi_opdater
default_child: barn_1
children:
  - id: barn_1
    name: Barn 1
    homework_entity: sensor.zenbi_barn_1_lektier
    tasks_entity: sensor.zenbi_barn_1_opgaver
    weekly_plans_entity: sensor.zenbi_barn_1_ugeplaner
    calendar_entity: calendar.zenbi_barn_1_kalender
```

</details>

## Påmindelser og blueprints

Installation aktiverer ikke automatisk notifikationer. Importer den ønskede blueprint, opret en automation, vælg datakilder og modtagere, og gem/aktivér automationen. Du kan vælge flere børn og telefoner i samme automation. Påmindelser bruger barnets **fornavn**.

### Fagpåmindelse fra skoleskemaet

[Importer fagpåmindelsen i HA](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FTimhonore%2Fha-zenbi%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fzenbi_subject_reminder.yaml) · [Se blueprintens YAML](blueprints/automation/zenbi_subject_reminder.yaml)

1. Vælg børnenes **Kalender**-entiteter — én eller flere. Brug barnets kalender frem for **Lektiefrister** eller kontoens fælles kalender.
2. Vælg telefonerne, der skal modtage beskederne, eller opsæt TTS nedenfor.
3. Vælg fag/aktivitet, påmindelsestider og huskebesked.
4. Vælg eventuelt oplæsning om morgenen og/eller aftenen, og gem automationen.

| Indstilling | Standard |
| --- | --- |
| Fag/aktivitet | `idræt`; søger i aftalens titel |
| Påmindelse dagen før | Til, kl. **18.00** |
| Påmindelse samme morgen | Til, kl. **07.00** |
| Huskebesked | Husk idrætstøj, sko og håndklæde. |
| TTS dagen før | Fra |
| TTS samme morgen | Til, når TTS-tjeneste og højttalere er valgt |

Der sendes kun noget, hvis faget findes på den relevante dag. Flere matchende timer giver én besked pr. barn til hver valgt telefon med dagens første starttid. Aftenbeskeden siger **i morgen**; morgenbeskeden siger **i dag**. Begge tidspunkter kan ændres eller slås fra uafhængigt af hinanden.

Manuel kørsel bruger aftenpåmindelsen, medmindre kun morgenpåmindelsen er slået til. Ved tidligere automationer bevares enkeltvalgene i sektionen **Tidligere enkeltvalg**; udfyldte flervalgsfelter har forrang.

### Huskeliste fra ugeplanen

[Importer ugeplanspåmindelsen i HA](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FTimhonore%2Fha-zenbi%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fzenbi_weekly_reminders.yaml) · [Se blueprintens YAML](blueprints/automation/zenbi_weekly_reminders.yaml)

1. Vælg ét eller flere børns **Husk i morgen**-sensorer.
2. Vælg telefoner og eventuelt TTS/højttalere.
3. Vælg tidspunktet dagen før — standard er **18.00**.
4. Lad **Kun bestemte ting** være tomt for alle fundne pakkebeskeder, eller skriv fx `bibliotek, turtaske`.

Sensoren læser ugeplanen lokalt uden ekstern AI-tjeneste eller API-nøgle. Både dagsopdelte **Husk/To do**-lister og løbende tekst med en tydelig ugedag/dato understøttes. Fx giver **Tirsdag: Biblioteksbog** en påmindelse mandag aften, mens **Fredag skal børnene medbringe madpakke og drikkedunk** giver besked torsdag aften.

Læsningen genkender følgende grupper af ting:

| Gruppe | Eksempler på genkendt tekst |
| --- | --- |
| Biblioteksbøger | Biblioteksbog, biblioteksbøger |
| Bogstavsark | Bogstavsark |
| Turtaske | Turtaske, rygsæk |
| Madpakke | Madpakke, 10-mad, 12-mad |
| Drikkedunk | Drikkedunk, vandflaske |
| Idrætstøj | Idrætstøj, gymnastiktøj, sportstøj |
| Varmt tøj | Varmt tøj, varmt overtøj, varm jakke, vanter, vintertøj |
| Skiftetøj | Skiftetøj |
| Regntøj | Regntøj, gummistøvler |
| Legetøj | Legetøj |
| Materialer | Skotøjsæske, penalhus, lommelygte, sovepose, håndklæde, indesko/futter, læseregnskab, læsebog/læsebøger/læsemappe |

Lærerens korte huskeliste foretrækkes; dateret løbende tekst tilføjes, når den nævner yderligere udstyr. Beskeden indeholder lærerens tekst. Ordfilteret matcher tekst, ikke automatisk synonymer — skriv fx også `rygsæk`, hvis du filtrerer på turtasker.

Generelle beskeder uden en tydelig dag, tabeller med elevoversigter og modstridende dato/ugedag bliver ikke tildelt en dato. Læsningen er regelbaseret og kan overse andre formuleringer; den originale ugeplan er fortsat kilden.

Sensorens `dato` er næste dags dato, og dens `items` indeholder `date`, `text`, `tags`, `source_id` og `source`. Blueprinten opdaterer sensorerne før afsendelse og springer utilgængelige sensorer eller data for en anden dato over. Der sendes kun en besked, hvis der findes matchende ting til næste dag. Denne blueprint har ét tidspunkt dagen før; brug fagpåmindelsen til kalenderbaserede aften- og morgenpåmindelser.

### TTS som annoncering

Begge blueprints kan bruge telefonnotifikationer, TTS eller begge dele. Til oplæsning skal du vælge **både en TTS-tjeneste og én eller flere højttalere**. Stemme og sprog følger den valgte TTS-tjeneste. Flere børns beskeder samles til én oplæsning pr. højttaler.

I v1.3.1 bruges `media_player.play_media` med **`announce: true`** og en TTS-mediekilde. På understøttede Sonos S2-højttalere lægges talen over musikken, som dæmpes under beskeden og får sin oprindelige lydstyrke tilbage bagefter. Der bruges ingen stop-, pause- eller snapshot-handlinger.

Højttalerens integration skal angive annonceunderstøttelse. Hvis den mangler, stopper oplæsningen med en forklarende fejl i automationens spor; blueprinten falder ikke tilbage til almindelig afspilning, der kunne erstatte musikken. Fysisk afspilning skal kontrolleres på dine egne højttalere.

### Egne automationer

Brug barnets **Kalender** til egne påmindelser om fag og aktiviteter. Eksempel på en handling, der henter morgendagens aftaler; erstat kalender-id'et med dit eget:

```yaml
action: calendar.get_events
target:
  entity_id: calendar.zenbi_barn_kalender
data:
  start_date_time: "{{ (today_at('00:00') + timedelta(days=1)).isoformat() }}"
  end_date_time: "{{ (today_at('00:00') + timedelta(days=2)).isoformat() }}"
response_variable: skoledag
```

Brug **Husk i morgen** og dens `items` til ugeplanens pakkebeskeder. Handlinger til telefonnotifikationer kan bruge `zenbi.send_reminder` med `device_ids`, `title` og `message`. Blueprints slår telefonernes Companion App-registrering op automatisk; du skal ikke gætte et `notify`-servicenavn eller oprette en notifikationsgruppe.

Et [eksempel på notifikation ved flere ulæste beskeder](examples/notifications.yaml) findes også. Tilpas sensor og telefon til din installation, før du aktiverer det.

## Indstillinger og login

Under integrationens indstillinger kan du ændre:

| Indstilling | Standard | Mulige værdier |
| --- | --- | --- |
| Opdateringsinterval | 15 minutter | 5–120 minutter |
| Dage frem | 30 dage | 7–90 dage |

Den normale datahentning starter to dage tilbage. Ved en server-rategrænse øges intervallet midlertidigt til mindst 30 minutter. Ugevælgeren og almindelige kalenderforespørgsler kan hente andre perioder uden at ændre sensorernes normale periode.

Brug **Genkonfigurer** til at ændre de valgte børn. Gamle entiteter, der ikke længere oprettes, kan bagefter fjernes manuelt fra entitetsregisteret.

Sessionen fornyes automatisk og gemmes, så HA kan genstarte uden nyt login. Hvis Zenbi udløber eller tilbagekalder sessionen, skal du genautentificere den eksisterende integration. Adgangskoden gemmes ikke. Tokens og sessionscookies gemmes i HA's integrationsopsætning og kan indgå i HA-backups.

## Fejlfinding

| Problem | Kontrollér |
| --- | --- |
| Data mangler | Se **Datastatus → datakilder**, og prøv knappen **Opdater** |
| Et barns sensor er utilgængelig | Kontrollér de valgte børn og `uden_barnetilknytning`; usikker tilknytning vises ikke som et misvisende nul |
| Barnets navn, klasse eller billede mangler | Kontrollér metadata i Zenbi, og genindlæs integrationen. Kortet kan bruge en HA-persons billede eller initialer |
| Kortet findes ikke eller viser gammel kode | Kontrollér resource-URL og typen **JavaScript Module**; genstart HA efter integrationsopdatering, og genindlæs dashboardsiden |
| Flere konti vises forkert | Vælg den rigtige Zenbi-konto i korteditoren |
| HACS viser ingen opdatering endnu | Brug **Opdater oplysninger** på Zenbi, og kontrollér den [seneste release](https://github.com/Timhonore/ha-zenbi/releases/latest) |
| En gammel blueprint opfører sig uændret | Genimporter den og genindlæs automationerne; en HACS-opdatering udskifter ikke blueprinten |
| Fagpåmindelsen sender intet | Kontrollér barnets **Kalender**, fagets titel, valgt dag, modtagere og automationens spor |
| Ugeplanspåmindelsen sender intet | Kontrollér sensorens `dato` og `items`, ordfilteret, og at beskeden har en understøttet dag/formulering |
| TTS afvises | Vælg både TTS-tjeneste og højttaler; højttaleren skal understøtte annoncering |
| Login afvises | Kontrollér oplysningerne i Zenbis webapp og eventuelt krav om adgangskodeskift; brug derefter genlogin i HA |

Ved vedvarende kildefejl som `SchemaError` eller `PermissionError`: download integrationens **Diagnostik**, og [opret et issue](https://github.com/Timhonore/ha-zenbi/issues). Diagnostikken indeholder version, kildestatus, antal, indstillinger og opdateringsstatus; navne, id'er, skoletekster, adgangskoder og tokens medtages ikke.

### Ikon i HACS' opdateringsdialog

Integrationen og kortet leverer Zenbis ikon lokalt. HACS' opdateringsentitet kan bruge en anden billedkilde og derfor vise **icon not available**.

Hvis du bruger packages, kan du tilpasse opdateringsentitetens billede som i [branding-eksemplet](examples/zenbi_branding.yaml):

```yaml
homeassistant:
  customize_glob:
    "update.*zenbi*":
      entity_picture: /zenbi-card/icon.png
```

Ved almindelig YAML-konfiguration tilføjes `customize_glob` under din eksisterende `homeassistant:`-sektion. Opret ikke to sektioner med samme navn. Tilpas mønsteret, hvis opdateringsentiteten er omdøbt til et id uden `zenbi`. Genstart HA efter ændringen; integrationen skal være indlæst for at levere billedet.

## Begrænsninger og privatliv

- Integrationen er uofficiel og er ikke udgivet eller godkendt af Zenbi. Det anvendte API er udledt af webappen og kan ændre sig.
- Totrinslogin og passkeys understøttes ikke i HA-dialogen. Et påkrævet logintrin, som ikke understøttes, stopper opsætningen med en besked.
- Beskeder hentes fra den første API-side, ikke hele historikken. Hentningen omfatter op til 50 beskeder; antallet af rækker er ikke nødvendigvis antallet af tråde. Ulæsttallet kan også omfatte svar/kommentarer.
- Opslag hentes som aktive opslag fra forsiden, højst 100 ved hentningen; sensorens tekstliste er stadig begrænset til 50 elementer.
- Daglige og ugentlige kalendergentagelser med interval, antal og flytninger understøttes. Andre frekvenser rapporteres som en schemafejl.
- Fødselsdage, fravær, vedhæftede filers indhold og svar/tilmeldinger hentes ikke. Antal vedhæftninger medtages, hvor API'et leverer det.
- En kildefejl vises som manglende/utilgængelige data. Andre fungerende kilder kan fortsætte; fejl tolkes ikke som tomme lister.
- Kortet får ikke Zenbi-tokens. Det læser HA-entiteter og bruger integrationens adgangskontrollerede kalender-/ugeforespørgsler.
- Skoledata læses med GET-kald. Beskeder markeres ikke læst, og der skrives ikke beskeder, lektier eller aftaler tilbage til Zenbi. Login og sessionsfornyelse bruger autentificeringskald.
- Del ikke config entries, HAR-filer eller rå netværkslogger med loginoplysninger. Skoletekster og profilbilleder bør behandles som private data.

## Udvikling og test

Kør Python-testene med Python 3.12+:

```bash
python -m pip install aiohttp jinja2 PyYAML
python -m unittest discover -s tests -v
python -m compileall -q custom_components scripts
```

Kortets browserprøver bruger Node.js 22 og Playwright:

```bash
npm install --no-save playwright@1.56.1
npx playwright install --with-deps chromium
node tests/test_card.cjs
```

v1.3.1 er valideret med **99 Python-tests**, kortets browserprøver, HACS og hassfest. Testene bruger syntetiske skoledata og HA-testdoubles. De dækker bl.a. login/session, barnetilknytning, datakilder, kalendergentagelser, ugeplanslæsning, flere modtagere, TTS-annoncering, korteditor og mobilvisning. De er ikke en fuld test af en rigtig HA-installation eller fysisk højttalerafspilning. Billeder i denne README viser demodata.

Se [GitHub Actions](https://github.com/Timhonore/ha-zenbi/actions) for aktuelle kontroller og [API-noter](docs/API_NOTES.md) for tekniske observationer. Nye stabile versionsnumre udgives automatisk efter godkendt validering; allerede publicerede tags flyttes ikke. Repositoryet installeres som et custom repository i HACS.
