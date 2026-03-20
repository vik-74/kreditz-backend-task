# KREDITZ BACKEND TASK

A Python-based backend solution for ingesting, storing, processing, and reporting bank transaction data from a JSON file.

En Python-baserad backendlösning för att läsa in, lagra, bearbeta och rapportera banktransaktionsdata från en JSON-fil.

---

# ENGLISH

## 1. Project purpose

This project was built to solve the technical exercise of processing bank data.

The system performs four main tasks:

1. it reads structured bank data from a JSON file
2. it stores the data in a relational database
3. it processes transaction records by assigning categories and anomaly flags
4. it generates a monthly report per account

The goal of the solution is not only to parse the file, but also to demonstrate a clear and maintainable backend design that separates ingestion, processing, and reporting.

---

## 2. What the system does

The solution works in three logical stages:

### Stage 1 — Data ingestion
The ingestion step reads the JSON file and saves the contents into a SQLite database.

This includes:
- account information
- balance information
- transaction information
- metadata about the imported source file

The ingestion layer is designed so that the system can support multiple file imports over time.

### Stage 2 — Transaction processing
After the data has been stored, the system processes the transactions.

This processing step:
- assigns a category to each transaction
- checks whether a transaction should be flagged as an anomaly
- stores those computed results back into the database

This means that the reporting layer reads already processed data and does not compute categories or anomalies by itself.

### Stage 3 — Reporting
The report step generates a monthly report for each account.

The report shows:
- total income
- total expenses
- transaction counts by category
- anomalies found for the selected month

---

## 3. Technology stack

This project uses:

- **Python 3.13** for implementation
- **SQLite** as the relational database
- **SQLAlchemy** as the ORM and database access layer
- **Pytest** for basic automated tests

### Why these choices
These tools were chosen because they make the project easy to run, easy to review, and easy to extend.

SQLite is especially useful for a take-home exercise because it does not require any external database installation.

---

## 4. Project structure

The project is organized as follows:

```text
kreditz-backend-task/
├── data/
│   └── kreditz-demo-bank-data.json
├── docs/
│   └── design.md
├── src/
│   ├── db.py
│   ├── ingest.py
│   ├── main.py
│   ├── models.py
│   ├── process.py
│   └── report.py
├── tests/
│   └── test_processing.py
├── .gitignore
├── README.md
└── requirements.txt


Explanation of each part
data/

This folder contains the input JSON file used by the system.

docs/design.md

This file contains the design write-up, including:

design decisions

trade-offs

scaling considerations

privacy and security considerations

src/

This folder contains the actual application code.

db.py defines database connection setup

models.py defines database tables

ingest.py handles file ingestion

process.py handles categorization and anomaly detection

report.py generates monthly reports

main.py provides a command-line entry point

tests/

This folder contains automated tests for important processing logic.

README.md

This file explains how the project works and how to run it.

requirements.txt

This file lists Python dependencies required by the project.




5. Setup

Setup means preparing the project so that it can run correctly on a local machine.

Step 1 — Create a virtual environment
py -3.13 -m venv venv

What this does:
This creates a local Python virtual environment inside the project folder.
A virtual environment keeps project dependencies isolated from the global Python installation.

Step 2 — Install dependencies
.\venv\Scripts\python.exe -m pip install sqlalchemy tabulate pytest

What this does:
This installs the libraries required by the project:

sqlalchemy for database access

tabulate for clean table-like output if needed

pytest for tests

Step 3 — Optional dependency snapshot
.\venv\Scripts\python.exe -m pip freeze > requirements.txt

What this does:
This writes the currently installed dependencies into requirements.txt.




6. How to run the project

After setup is complete, run the project in the following order.

Step 1 — Initialize the database
.\venv\Scripts\python.exe -m src.main init-db

What this does:
This creates the SQLite database file and all required tables.

Expected output:

Database initialized
Step 2 — Ingest the JSON file
.\venv\Scripts\python.exe -m src.main ingest data/kreditz-demo-bank-data.json

What this does:
This command reads the source JSON file and inserts:

accounts

balances

transactions

into the database.

It also records which source file was imported.

Expected output example:

Database import completed successfully
Imported accounts: 2
Imported balances: 4
Imported transactions: 631
Step 3 — Process transactions
.\venv\Scripts\python.exe -m src.main process

What this does:
This command processes all stored transactions.

It:

assigns categories

detects anomalies

stores the results in the transaction table

Expected output example:

Processed transactions: 631
Step 4 — Generate a monthly report

Example for September 2024:

.\venv\Scripts\python.exe -m src.main report --year 2024 --month 9

What this does:
This command prints a monthly report for each account.

The report includes:

total income

total expenses

count of transactions by category

anomaly summary





7. Data model summary

The main database entities are:

ingestion_files

Stores metadata about imported files so that the system can support multiple imports over time.

accounts

Stores account-level data such as:

account identifier

holder name

product information

currency

IBAN / BBAN

balances

Stores balance data separately because an account can have multiple balance types.

transactions

Stores transaction-level data including:

account reference

dates

signed amount

transaction description

processing results such as category and anomaly flags




8. Categorization rules

The current solution uses simple rule-based categorization based on transaction description text.

Rules:

if the description contains salary, the transaction is categorized as Income

if the description contains transfer, the transaction is categorized as Internal Transfer

all other transactions are categorized as Expense

Why this approach

This method was chosen because it is:

simple

transparent

easy to test

easy to extend

Current limitation

This rule set is intentionally simple.
A larger production system would likely require:

a richer rule engine

merchant normalization

external classification tables

or machine learning support





9. Anomaly detection rules

The current solution flags two types of anomalies.

High-value anomaly

A transaction is flagged if the absolute amount is greater than:

10,000 SEK
Duplicate anomaly

A transaction is flagged as a duplicate if another transaction has the same:

account

booking date

amount

normalized description

Why this approach

These rules are easy to understand and sufficient for a first implementation.

Current limitation

In a more advanced version, anomaly detection could be improved with:

behavioral analysis

frequency anomalies

location-based anomalies

statistical or ML-based models





10. Running tests

Run tests with:

.\venv\Scripts\python.exe -m pytest

What this does:
This runs the automated test suite.

The current tests validate:

transaction categorization

duplicate anomaly detection logic

Expected output example:

4 passed




11. Notes about the current implementation

Some practical choices were made to keep the solution focused and realistic for the exercise.

SQLite instead of PostgreSQL

SQLite was chosen for portability and simplicity.

CLI instead of web UI

A command-line interface was chosen because correctness matters more than presentation in this task.

Stored processing results

Categories and anomaly flags are stored in the transaction table so that reporting reads preprocessed data.

Signed transaction amounts

Transaction amounts are normalized as signed values:

CRDT becomes positive

DBIT becomes negative

This makes report calculations simpler and more consistent.





12. How to recreate the full flow

To run the complete flow from start to finish:

.\venv\Scripts\python.exe -m src.main init-db
.\venv\Scripts\python.exe -m src.main ingest data/kreditz-demo-bank-data.json
.\venv\Scripts\python.exe -m src.main process
.\venv\Scripts\python.exe -m src.main report --year 2024 --month 9




13. Possible future improvements

Possible next steps for the system:

use PostgreSQL instead of SQLite

add indexes and batch inserts for scale

add more transaction categorization rules

support configurable anomaly thresholds

add export to CSV or PDF

expose reports through an API or web interface

improve test coverage




SVENSKA

1. Syfte med projektet

Det här projektet byggdes för att lösa den tekniska uppgiften om behandling av bankdata.

Systemet utför fyra huvuduppgifter:

det läser strukturerad bankdata från en JSON-fil

det lagrar datan i en relationsdatabas

det bearbetar transaktioner genom att tilldela kategorier och avvikelseflaggor

det genererar en månadsrapport per konto

Målet med lösningen är inte bara att läsa filen, utan också att visa en tydlig och underhållbar backenddesign där inläsning, bearbetning och rapportering är separerade.




2. Vad systemet gör

Lösningen fungerar i tre logiska steg.

Steg 1 — Inläsning av data

Inläsningssteget läser JSON-filen och sparar innehållet i en SQLite-databas.

Detta inkluderar:

kontoinformation

saldoinformation

transaktionsinformation

metadata om den importerade källfilen

Inläsningslagret är utformat för att kunna stödja flera filimporter över tid.

Steg 2 — Bearbetning av transaktioner

När datan har sparats bearbetar systemet transaktionerna.

Detta steg:

tilldelar en kategori till varje transaktion

kontrollerar om en transaktion ska markeras som en avvikelse

sparar de beräknade resultaten tillbaka i databasen

Det innebär att rapportlagret läser redan bearbetad data och inte själv beräknar kategorier eller avvikelser.

Steg 3 — Rapportering

Rapportsteget genererar en månadsrapport för varje konto.

Rapporten visar:

total inkomst

totala utgifter

antal transaktioner per kategori

avvikelser som hittats för vald månad




3. Teknikstack

Projektet använder:

Python 3.13 för implementation

SQLite som relationsdatabas

SQLAlchemy som ORM och databaslager

Pytest för grundläggande automatiserade tester

Varför dessa val

Dessa verktyg valdes eftersom de gör projektet enkelt att köra, enkelt att granska och enkelt att vidareutveckla.

SQLite är särskilt praktiskt i en take-home-uppgift eftersom det inte kräver någon extern databasserver.




4. Projektstruktur

Projektet är organiserat enligt följande:

kreditz-backend-task/
├── data/
│   └── kreditz-demo-bank-data.json
├── docs/
│   └── design.md
├── src/
│   ├── db.py
│   ├── ingest.py
│   ├── main.py
│   ├── models.py
│   ├── process.py
│   └── report.py
├── tests/
│   └── test_processing.py
├── .gitignore
├── README.md
└── requirements.txt
Förklaring av varje del
data/

Denna mapp innehåller JSON-filen som används som indata.

docs/design.md

Denna fil innehåller designbeskrivningen, inklusive:

designbeslut

trade-offs

skalningsöverväganden

integritets- och säkerhetsöverväganden

src/

Denna mapp innehåller applikationens kod.

db.py definierar databasanslutningen

models.py definierar databastabellerna

ingest.py hanterar inläsning av filer

process.py hanterar kategorisering och avvikelsedetektering

report.py genererar månadsrapporter

main.py ger en kommandoradsingång till systemet

tests/

Denna mapp innehåller automatiserade tester för viktig logik i bearbetningen.

README.md

Denna fil förklarar hur projektet fungerar och hur det körs.

requirements.txt

Denna fil listar Pythonberoenden som krävs av projektet.





5. Installation

Installation betyder att förbereda projektet så att det kan köras korrekt på en lokal dator.

Steg 1 — Skapa en virtuell miljö
py -3.13 -m venv venv

Vad detta gör:
Detta skapar en lokal Python-miljö i projektmappen.
En virtuell miljö håller projektets beroenden separerade från den globala Python-installationen.

Steg 2 — Installera beroenden
.\venv\Scripts\python.exe -m pip install sqlalchemy tabulate pytest

Vad detta gör:
Detta installerar de bibliotek som projektet behöver:

sqlalchemy för databasåtkomst

tabulate för ren tabelliknande utskrift vid behov

pytest för tester

Steg 3 — Valfri beroendesnapshot
.\venv\Scripts\python.exe -m pip freeze > requirements.txt

Vad detta gör:
Detta skriver de installerade beroendena till requirements.txt.





6. Hur projektet körs

När installationen är klar körs projektet i följande ordning.

Steg 1 — Initiera databasen
.\venv\Scripts\python.exe -m src.main init-db

Vad detta gör:
Detta skapar SQLite-databasen och alla nödvändiga tabeller.

Förväntad utskrift:

Database initialized
Steg 2 — Läs in JSON-filen
.\venv\Scripts\python.exe -m src.main ingest data/kreditz-demo-bank-data.json

Vad detta gör:
Detta kommando läser JSON-filen och sparar:

konton

saldon

transaktioner

i databasen.

Det registrerar också vilken källfil som importerades.

Exempel på utskrift:

Database import completed successfully
Imported accounts: 2
Imported balances: 4
Imported transactions: 631
Steg 3 — Bearbeta transaktioner
.\venv\Scripts\python.exe -m src.main process

Vad detta gör:
Detta kommando bearbetar alla lagrade transaktioner.

Det:

tilldelar kategorier

detekterar avvikelser

sparar resultaten i transaktionstabellen

Exempel på utskrift:

Processed transactions: 631
Steg 4 — Generera en månadsrapport

Exempel för september 2024:

.\venv\Scripts\python.exe -m src.main report --year 2024 --month 9

Vad detta gör:
Detta kommando skriver ut en månadsrapport för varje konto.

Rapporten innehåller:

total inkomst

totala utgifter

antal transaktioner per kategori

sammanfattning av avvikelser





7. Sammanfattning av datamodellen

De viktigaste databasenheterna är:

ingestion_files

Lagrar metadata om importerade filer så att systemet kan stödja flera importer över tid.

accounts

Lagrar kontodata såsom:

kontoidentifierare

kontoinnehavarens namn

produktinformation

valuta

IBAN / BBAN

balances

Lagrar saldodata separat eftersom ett konto kan ha flera typer av saldo.

transactions

Lagrar transaktionsdata inklusive:

kontoreferens

datum

signerat belopp

transaktionsbeskrivning

bearbetningsresultat som kategori och avvikelseflaggor





8. Regler för kategorisering

Den nuvarande lösningen använder enkel regelbaserad kategorisering baserad på text i transaktionsbeskrivningen.

Regler:

om beskrivningen innehåller salary kategoriseras transaktionen som Income

om beskrivningen innehåller transfer kategoriseras transaktionen som Internal Transfer

alla andra transaktioner kategoriseras som Expense

Varför detta angreppssätt

Denna metod valdes eftersom den är:

enkel

tydlig

lätt att testa

lätt att utöka

Nuvarande begränsning

Regeluppsättningen är avsiktligt enkel.
Ett större produktionssystem skulle sannolikt kräva:

en rikare regelmotor

merchant-normalisering

externa klassificeringstabeller

eller stöd från maskininlärning





9. Regler för avvikelsedetektering

Den nuvarande lösningen markerar två typer av avvikelser.

Avvikelse för högt belopp

En transaktion markeras om det absoluta beloppet är större än:

10,000 SEK
Dubblettavvikelse

En transaktion markeras som dubblett om en annan transaktion har samma:

konto

bokföringsdatum

belopp

normaliserade beskrivning

Varför detta angreppssätt

Dessa regler är lätta att förstå och tillräckliga för en första implementation.

Nuvarande begränsning

I en mer avancerad version kan avvikelsedetektering förbättras med:

beteendeanalys

frekvensavvikelser

platsbaserade avvikelser

statistiska eller ML-baserade modeller





10. Köra tester

Kör tester med:

.\venv\Scripts\python.exe -m pytest

Vad detta gör:
Detta kör den automatiserade testsviten.

De nuvarande testerna validerar:

transaktionskategorisering

logik för dubblettavvikelser

Exempel på utskrift:

4 passed





11. Kommentarer om den nuvarande implementationen

Några praktiska val gjordes för att hålla lösningen fokuserad och rimlig för uppgiften.

SQLite i stället för PostgreSQL

SQLite valdes för portabilitet och enkelhet.

CLI i stället för webbgränssnitt

Ett kommandoradsgränssnitt valdes eftersom korrekt funktion är viktigare än presentation i denna uppgift.

Sparade bearbetningsresultat

Kategorier och avvikelseflaggor sparas i transaktionstabellen så att rapporteringen läser färdigbearbetad data.

Signerade transaktionsbelopp

Transaktionsbelopp normaliseras som signerade värden:

CRDT blir positivt

DBIT blir negativt

Det gör rapportberäkningar enklare och mer konsekventa.





12. Hur hela flödet körs

För att köra hela flödet från början till slut:

.\venv\Scripts\python.exe -m src.main init-db
.\venv\Scripts\python.exe -m src.main ingest data/kreditz-demo-bank-data.json
.\venv\Scripts\python.exe -m src.main process
.\venv\Scripts\python.exe -m src.main report --year 2024 --month 9





13. Möjliga framtida förbättringar

Möjliga nästa steg för systemet:

använda PostgreSQL i stället för SQLite

lägga till index och batchinläsning för skala

lägga till fler regler för kategorisering

stödja konfigurerbara avvikelsetrösklar

lägga till export till CSV eller PDF

exponera rapporter via API eller webbgränssnitt

förbättra testtäckningen