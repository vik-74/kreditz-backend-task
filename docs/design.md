# Designbeslut och tekniska överväganden

## Översikt

Lösningen är byggd för att läsa in bankdata från en JSON-fil, lagra informationen i en relationsdatabas, bearbeta transaktioner och generera månadsrapporter per konto.

Fokus i implementationen har varit:

- korrekt funktionalitet
- tydlig struktur
- enkel lokal körning
- möjlighet att utöka lösningen över tid

Systemet består av tre huvuddelar:

1. **Inläsning (ingestion)** – JSON-data läses och sparas i databasen
2. **Bearbetning (processing)** – transaktioner kategoriseras och avvikelser markeras
3. **Rapportering (reporting)** – månadsrapport genereras per konto

---

## Datamodell

## Varför denna datamodell

Datamodellen är designad för att stödja realistiska bankfrågor och analyser.

- `transactions` är kopplade till `accounts` via en foreign key, vilket gör det enkelt att filtrera transaktioner per konto
- separata tabeller för `accounts`, `balances` och `transactions` gör modellen normaliserad och flexibel
- `ingestion_files` gör det möjligt att spåra datakällor och hantera flera importer över tid

Denna struktur gör det möjligt att effektivt köra frågor som:

- alla transaktioner för ett konto
- månadsrapporter per konto
- filtrering av avvikande transaktioner



Databasen består av följande huvudtabeller:

### `ingestion_files`
Denna tabell lagrar metadata om importerade filer.

Syftet är att lösningen ska kunna hantera flera importer över tid, inte bara en enda JSON-fil. Detta gör det möjligt att spåra när och från vilken fil data importerades.

Exempel på lagrad information:
- filnamn
- tidpunkt för import

---

### `accounts`
Denna tabell lagrar kontoinformation.

Exempel på fält:
- kontoidentitet (`uid`)
- kontoinnehavarens namn
- produkt och kontodetaljer
- valuta
- IBAN och BBAN
- identifieringshash
- kontotyp

Varje konto kopplas till en rad i `ingestion_files`.

---

### `balances`
Denna tabell lagrar saldon separat från kontotabellen.

Detta val gjordes eftersom ett konto kan ha flera olika typer av saldo, till exempel:
- tillgängligt saldo
- förväntat saldo
- andra balanstyper

Varje saldo kopplas till ett konto.

---

### `transactions`
Denna tabell lagrar alla transaktioner.

Exempel på fält:
- koppling till konto
- bokföringsdatum
- valuteringsdatum
- transaktionsdatum
- belopp
- valuta
- beskrivning
- debit/kredit-indikator
- kategori
- avvikelseflagga
- orsak till avvikelse

Bearbetade fält som `category`, `is_anomaly` och `anomaly_reason` sparas direkt i databasen för att rapporteringen ska kunna läsa från ett färdigbearbetat lager.

---

## Designbeslut

### Val av databas
SQLite valdes för den här uppgiften eftersom den:

- är enkel att starta lokalt
- inte kräver separat installation av databasserver
- gör projektet lätt att köra för den som utvärderar lösningen

För en produktionsmiljö hade PostgreSQL varit ett bättre val, eftersom den är bättre anpassad för:
- större datamängder
- högre samtidighet
- bättre indexering och partitionering
- drift i flera miljöer

---

### Separat modell för inläsning, bearbetning och rapportering
Lösningen är uppdelad i tre logiska steg:

1. **ingest**
2. **process**
3. **report**

Denna uppdelning gör lösningen tydligare och mer underhållbar.  
Rapportdelen beräknar inte kategorier och avvikelser själv, utan läser redan bearbetade data från databasen.

Detta följer uppgiftens krav att bearbetning ska ske i processing-lagret, inte i presentationslagret.

---

### Regelbaserad kategorisering
Transaktioner kategoriseras med enkla regler baserade på text i beskrivningen:

- innehåller `salary` → `Income`
- innehåller `transfer` → `Internal Transfer`
- allt annat → `Expense`

Detta val gjordes eftersom en regelbaserad lösning är:

- enkel att förstå
- enkel att testa
- enkel att ändra
- tillräcklig för uppgiftens omfattning

Om lösningen skulle utökas i framtiden kan kategoriseringen förbättras med:
- fler regler
- merchant-normalisering
- externa kodtabeller
- maskininlärningsbaserad klassificering

---

### Signerade transaktionsbelopp
Transaktionsbelopp normaliseras till signerade värden:

- `CRDT` lagras som positivt belopp
- `DBIT` lagras som negativt belopp

Detta gör rapporteringen enklare eftersom inkomst och utgifter då kan summeras direkt från samma fält.

---

### Avvikelsedetektering
Två typer av avvikelser detekteras i nuvarande version:

1. **högt belopp**
   - absolut transaktionsbelopp större än `10 000 SEK`
2. **dubblett**
   - samma konto
   - samma bokföringsdatum
   - samma belopp
   - samma normaliserade beskrivning

Denna lösning är enkel men tydlig, och den går att bygga vidare på senare.

Begränsning:

Den nuvarande implementationen använder enkla regler och fångar endast upp grundläggande avvikelser.

I en mer avancerad lösning skulle man kunna lägga till:

- beteendebaserad analys (ovanliga köp)
- frekvensanalys (ovanligt många transaktioner)
- geografiska avvikelser
- statistiska modeller eller ML-baserade metoder
---

## Trade-offs

Följande val har gjorts medvetet för att hålla lösningen fokuserad och rimlig i omfattning:

- ingen webbapplikation
- ingen asynkron köhantering
- inga databasmigreringar
- ingen avancerad valideringspipeline
- ingen extern klassificeringstjänst
- ingen ML-baserad avvikelsemodell

I stället har fokus lagts på:
- fungerande kärnfunktionalitet
- tydlig datamodell
- enkel körbarhet
- läsbar kod

---

## Skalning till miljontals transaktioner

Om systemet ska hantera miljontals transaktioner behöver flera delar förbättras.

### Databas
- byta från SQLite till PostgreSQL
- lägga till index på vanliga sökfält, till exempel:
  - `account_id`
  - `booking_date`
  - `category`
  - `is_anomaly`
  - `external_transaction_id`
- eventuellt partitionera transaktionstabellen per månad eller tidsintervall

### Inläsning
- använda batch- eller bulk-insert i stället för rad-för-rad
- göra importen idempotent
- validera indata tydligare
- hantera felaktiga rader separat

### Bearbetning
- köra processing i batchar
- separera ingestion och processing i olika jobb eller tjänster
- använda kö- eller eventdriven arkitektur om inflödet blir kontinuerligt

### Rapportering
- skapa föraggregerade månadsdata
- använda materialiserade vyer eller sammanställningstabeller
- cacha dyra rapportfrågor

---

## Integritet och säkerhet

Bankdata kräver stark säkerhet och tydliga skyddsåtgärder.

### Kryptering
- kryptering i vila för databas och säkerhetskopior
- kryptering i transit mellan tjänster och klienter

### Åtkomstkontroll
- rollbaserad åtkomstkontroll
- principen om minsta möjliga behörighet
- separata roller för läsning, skrivning och administration

### Spårbarhet
- audit-loggar för känsliga operationer
- loggning av åtkomst till kunddata
- övervakning av avvikande åtkomstmönster

### GDPR och PSD2
För en produktionslösning behöver man ta hänsyn till:

- dataminimering
- tydlig lagringspolicy
- rätt till radering
- säker hantering av kontodata
- spårbar åtkomst
- tydlig ansvarsfördelning

Det är också lämpligt att överväga pseudonymisering eller tokenisering av personrelaterade uppgifter där det är möjligt.

---

## Förbättringar som kan göras vidare

Möjliga nästa steg:

- fler kategoriseringsregler
- konfigurerbara tröskelvärden per konto eller kund
- bättre dubbletthantering
- fler typer av avvikelsedetektering
- export av rapport till filformat
- API eller enkel webbvy för rapporter
- bättre testtäckning


## Hur systemet kan deployas

I en produktionsmiljö skulle systemet delas upp i flera komponenter:

- en ingestion-tjänst som läser in data
- en processing-tjänst som bearbetar transaktioner
- en databas (t.ex. PostgreSQL)
- en rapporttjänst eller API

Deployment kan ske via:

- Docker containers
- molnplattformar som AWS eller GCP
- schemalagda jobb (t.ex. batch processing)

Detta gör systemet mer skalbart och robust.