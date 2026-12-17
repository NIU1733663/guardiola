# SPECIFICATIONS.md — Guardiola (v1.0)

Gestor de finances personals amb pressupostos i dashboard.
Grup SSD_422_3 — Pràctica de Requisits del Software, Sessió 6 (Opció 1: aplicació centrada en dades i persistència).

---

## 1. Visió General

### 1.1 Propòsit

Guardiola és una aplicació web per controlar les finances personals de gent jove (estudiants amb feina a temps parcial, beques o classes particulars). L'usuari registra ingressos i despeses, els classifica per categories i veu quant ha gastat, en què i quant li queda. A l'Increment 2 s'hi afegeixen límits de despesa mensuals (pressupostos), objectius d'estalvi i un dashboard amb gràfics.

### 1.2 Abast

- **Mono-usuari i local**: no hi ha registre ni inici de sessió. Tota la informació és de l'únic usuari que executa l'aplicació.
- **Stack**: Flask 3 (Python 3.11) + SQLite3 (mòdul estàndard `sqlite3`, sense ORM) + plantilles Jinja2 + HTML/CSS propi + JavaScript vanilla. Única llibreria externa de frontend: Chart.js (via CDN), només a l'Increment 2.
- **Fora d'abast**: multiusuari, connexió amb bancs, múltiples monedes (tot és en euros), aplicació mòbil.

### 1.3 Glossari

| Terme | Definició |
|---|---|
| Moviment | Registre d'un ingrés o d'una despesa: tipus, import, data, categoria i descripció. |
| Categoria | Classificació d'un moviment. Cada categoria és d'un únic tipus: `ingres` o `despesa`. |
| Saldo del mes | Ingressos del mes − despeses del mes. |
| Saldo acumulat | Ingressos − despeses de tots els moviments amb data anterior o igual a l'últim dia del mes seleccionat. |
| Pressupost | Límit màxim de despesa d'una categoria de despesa per a un mes concret. |
| Objectiu d'estalvi | Import que l'usuari vol reunir (per exemple, "Viatge a Roma: 300 €"). |
| Aportació | Quantitat que l'usuari destina a un objectiu d'estalvi. No és un moviment i no modifica el saldo. |
| Mes | Període en format `AAAA-MM` (per exemple, `2026-12`). |

### 1.4 Pantalles i rutes

| Ruta | Mètode | Descripció | Increment |
|---|---|---|---|
| `/` | GET | Redirigeix a `/dashboard`. | 1 |
| `/dashboard?mes=AAAA-MM` | GET | Resum del mes (4 targetes), formulari "Nou moviment" i últims moviments. A l'Increment 2 també mostra pressupostos i gràfics. | 1 (+2) |
| `/moviments` | GET | Llistat paginat amb filtres `mes`, `categoria`, `q` i `pagina`. | 1 |
| `/moviments/nou` | GET, POST | Formulari i alta de moviment. | 1 |
| `/moviments/<id>/editar` | GET, POST | Edició de moviment. | 1 |
| `/moviments/<id>/esborrar` | POST | Esborrat de moviment. | 1 |
| `/categories` | GET | Llistat de categories (ingrés i despesa). | 1 |
| `/categories/nova` | GET, POST | Alta de categoria. | 1 |
| `/categories/<id>/editar` | GET, POST | Reanomenar categoria. | 1 |
| `/categories/<id>/esborrar` | POST | Esborrat de categoria. | 1 |
| `/pressupostos?mes=AAAA-MM` | GET, POST | Assignar i consultar límits mensuals. | 2 |
| `/objectius` | GET | Llista d'objectius amb barra de progrés. | 2 |
| `/objectius/nou` | GET, POST | Alta d'objectiu d'estalvi. | 2 |
| `/objectius/<id>/aportacions` | POST | Registrar una aportació. | 2 |
| `/api/dashboard?mes=AAAA-MM` | GET | Dades JSON per als gràfics del dashboard. | 2 |
| `/exportar?mes=AAAA-MM` | GET | Descàrrega CSV dels moviments del mes. | 2 |

---

## 2. User Stories (Històries d'Usuari)

Actor únic: **l'usuari**, un estudiant que gestiona els seus propis diners.

### Increment 1 — Producte mínim viable

| ID | Història d'usuari | Requisits |
|---|---|---|
| HU-01 | Com a usuari, vull tenir categories precarregades en obrir l'aplicació per primer cop, per poder començar a registrar moviments sense configurar res. | RF-01 |
| HU-02 | Com a usuari, vull crear, reanomenar i esborrar categories d'ingrés i de despesa, per adaptar la classificació a la meva vida. | RF-02, RF-03, RF-04, RF-05 |
| HU-03 | Com a usuari, vull registrar un ingrés o una despesa amb import, data, categoria i descripció, per tenir constància de tots els meus diners. | RF-06, RF-07 |
| HU-04 | Com a usuari, vull editar i esborrar moviments, per corregir els errors que cometi en introduir-los. | RF-08, RF-09 |
| HU-05 | Com a usuari, vull veure els meus moviments ordenats per data, filtrar-los per mes i categoria i cercar-los per descripció, per trobar ràpidament una despesa concreta. | RF-10, RF-11, RF-12, RF-13 |
| HU-06 | Com a usuari, vull veure un resum del mes amb ingressos, despeses, saldo del mes i saldo acumulat, per saber quants diners em queden. | RF-14, RF-15 |

### Increment 2 — Funcionalitats avançades

| ID | Història d'usuari | Requisits |
|---|---|---|
| HU-07 | Com a usuari, vull fixar un límit mensual de despesa per categoria i rebre un avís quan m'hi acosti o el superi, per no gastar més del compte. | RF-16, RF-17, RF-18, RF-19 |
| HU-08 | Com a usuari, vull crear objectius d'estalvi i registrar-hi aportacions, per veure quant em falta per aconseguir-los. | RF-20, RF-21, RF-22, RF-23 |
| HU-09 | Com a usuari, vull veure gràfics de la despesa per categoria i de l'evolució dels últims 6 mesos, per entendre en què gasto i si milloro. | RF-24, RF-25, RF-26 |
| HU-10 | Com a usuari, vull exportar els moviments d'un mes a CSV, per obrir-los amb un full de càlcul o guardar-ne una còpia. | RF-27 |

---

## 3. Models (Mermaid)

### 3.1 Model de dades (`classDiagram`) — obligatori

```mermaid
classDiagram
    direction LR

    class TipusMoviment {
        <<enumeration>>
        INGRES
        DESPESA
    }

    class Categoria {
        +int id PK
        +str nom
        +TipusMoviment tipus
        +str color
    }

    class Moviment {
        +int id PK
        +TipusMoviment tipus
        +int import_centims
        +date data
        +int categoria_id FK
        +str descripcio
        +datetime creat_el
    }

    class Pressupost {
        +int id PK
        +int categoria_id FK
        +str mes
        +int limit_centims
        +gastat_centims() int
        +percentatge() float
        +estat() str
    }

    class ObjectiuEstalvi {
        +int id PK
        +str nom
        +int import_objectiu_centims
        +date data_limit
        +datetime creat_el
        +acumulat_centims() int
        +percentatge() float
        +assolit() bool
    }

    class Aportacio {
        +int id PK
        +int objectiu_id FK
        +int import_centims
        +date data
    }

    Categoria "1" --> "0..*" Moviment : classifica
    Categoria "1" --> "0..*" Pressupost : té límit
    ObjectiuEstalvi "1" *-- "0..*" Aportacio : rep
    Categoria ..> TipusMoviment
    Moviment ..> TipusMoviment
```

**Restriccions de l'esquema (`schema.sql`)**

| Entitat | Atribut | Tipus SQLite | Restriccions |
|---|---|---|---|
| Categoria | `nom` | TEXT | NOT NULL, longitud 1–30, UNIQUE(`nom` COLLATE NOCASE, `tipus`) |
| Categoria | `tipus` | TEXT | NOT NULL, CHECK (`tipus` IN ('ingres','despesa')) |
| Categoria | `color` | TEXT | NOT NULL, format `#RRGGBB` (per als gràfics) |
| Moviment | `tipus` | TEXT | NOT NULL, CHECK (`tipus` IN ('ingres','despesa')), igual al `tipus` de la seva categoria |
| Moviment | `import_centims` | INTEGER | NOT NULL, CHECK (`import_centims` > 0 AND `import_centims` <= 100000000) |
| Moviment | `data` | TEXT | NOT NULL, format ISO `AAAA-MM-DD` |
| Moviment | `categoria_id` | INTEGER | NOT NULL, FOREIGN KEY → Categoria(`id`) ON DELETE RESTRICT |
| Moviment | `descripcio` | TEXT | Opcional, màxim 100 caràcters |
| Pressupost | `mes` | TEXT | NOT NULL, format `AAAA-MM`, UNIQUE(`categoria_id`, `mes`) |
| Pressupost | `limit_centims` | INTEGER | NOT NULL, CHECK (`limit_centims` > 0) |
| Pressupost | `categoria_id` | INTEGER | FOREIGN KEY → Categoria(`id`) ON DELETE CASCADE; la categoria ha de ser de tipus `despesa` |
| ObjectiuEstalvi | `import_objectiu_centims` | INTEGER | NOT NULL, CHECK (> 0) |
| ObjectiuEstalvi | `data_limit` | TEXT | Opcional, format `AAAA-MM-DD` |
| Aportacio | `import_centims` | INTEGER | NOT NULL, CHECK (> 0) |
| Aportacio | `objectiu_id` | INTEGER | FOREIGN KEY → ObjectiuEstalvi(`id`) ON DELETE CASCADE |

Els imports es guarden sempre en **cèntims (enters)** per evitar errors d'arrodoniment dels nombres decimals. Es mostren a la interfície amb el format `1.234,56 €`.

### 3.2 Generació del dashboard (`sequenceDiagram`) — opcional

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuari
    participant N as Navegador (dashboard.js + Chart.js)
    participant F as Flask (blueprint dashboard)
    participant DB as SQLite

    U->>N: Selecciona el mes 2026-12
    N->>F: GET /dashboard?mes=2026-12
    F->>F: Valida el format AAAA-MM
    alt Mes amb format invàlid
        F-->>N: 302 Redirect a /dashboard (mes actual) + avís "Mes no vàlid"
    else Mes vàlid
        F->>DB: SUM(import_centims) GROUP BY tipus (moviments del mes)
        DB-->>F: ingressos, despeses
        F->>DB: SUM(import_centims) GROUP BY tipus (data <= últim dia del mes)
        DB-->>F: saldo acumulat
        F->>DB: pressupostos del mes + despesa de cada categoria
        DB-->>F: [categoria, límit, gastat]
        F->>F: Calcula percentatge i estat (ok / avís / superat)
        F-->>N: 200 HTML (targetes, pressupostos, últims moviments)
        N->>F: GET /api/dashboard?mes=2026-12
        F->>DB: SUM(import_centims) GROUP BY categoria (despeses del mes)
        DB-->>F: [categoria, color, total]
        F->>DB: SUM(import_centims) GROUP BY mes, tipus (últims 6 mesos)
        DB-->>F: [mes, tipus, total]
        F->>F: Omple amb 0 els mesos sense moviments
        F-->>N: 200 JSON {per_categoria, evolucio}
        alt Hi ha despeses al mes
            N->>N: Chart.js dibuixa el gràfic circular i el de barres
        else No hi ha despeses
            N->>N: Mostra "Encara no hi ha despeses aquest mes" i el gràfic de barres
        end
    end
    N-->>U: Dashboard complet
```

---

## 4. Requisits

Els requisits segueixen el patró **SOPHIST**:

> [Quan / Si <condició>] el sistema **ha de / hauria de / podrà** <procés> | **proporcionar a** <actor> **la capacitat de** <procés> | **ser capaç de** <procés> <objecte> <complement>.

- **ha de**: obligatori. **hauria de**: desitjable. **podrà**: opcional.

### 4.1 Requisits funcionals — Increment 1

**Categories**

- **RF-01** — Quan la base de dades s'inicialitzi per primer cop, el sistema **ha de** crear les categories predeterminades: *Feina*, *Beca*, *Classes particulars* i *Altres ingressos* (tipus `ingres`), i *Menjar*, *Transport*, *Oci*, *Menjar fora*, *Estudis* i *Altres despeses* (tipus `despesa`).
- **RF-02** — El sistema **ha de proporcionar a** l'usuari **la capacitat de** crear una categoria indicant-ne el nom (d'1 a 30 caràcters) i el tipus (`ingres` o `despesa`).
- **RF-03** — El sistema **ha de proporcionar a** l'usuari **la capacitat de** reanomenar una categoria existent, sense canviar-ne el tipus.
- **RF-04** — Si l'usuari intenta crear o reanomenar una categoria amb un nom que ja existeix per al mateix tipus (sense distingir majúscules i minúscules), el sistema **ha de** rebutjar l'operació i mostrar el missatge "Ja existeix una categoria amb aquest nom".
- **RF-05** — El sistema **ha de proporcionar a** l'usuari **la capacitat d'**esborrar una categoria sense moviments associats. Si la categoria té moviments, el sistema **ha de** rebutjar l'esborrat i mostrar el missatge "No es pot esborrar: la categoria té N moviments".

**Moviments**

- **RF-06** — El sistema **ha de proporcionar a** l'usuari **la capacitat de** registrar un moviment indicant-ne el tipus, l'import en euros, la data, la categoria i, opcionalment, una descripció de 100 caràcters com a màxim.
- **RF-07** — Quan l'usuari enviï el formulari d'un moviment, el sistema **ha de** validar al servidor que l'import és més gran que 0, té 2 decimals com a màxim i no supera 1.000.000 €; que la data és una data vàlida; que la categoria existeix; i que el tipus del moviment coincideix amb el de la categoria. Si alguna validació falla, el sistema **ha de** retornar el formulari amb el codi HTTP 400, sense desar res, amb un missatge d'error per camp i conservant els valors introduïts.
- **RF-08** — El sistema **ha de proporcionar a** l'usuari **la capacitat de** modificar qualsevol camp d'un moviment existent, aplicant-hi les mateixes validacions de RF-07.
- **RF-09** — El sistema **ha de proporcionar a** l'usuari **la capacitat d'**esborrar un moviment, després de demanar-ne confirmació.
- **RF-10** — El sistema **ha de** mostrar els moviments ordenats per data de més recent a més antiga i, a igualtat de data, pel més recent introduït.
- **RF-11** — El sistema **ha de proporcionar a** l'usuari **la capacitat de** filtrar el llistat de moviments per mes i per categoria, de manera combinable.
- **RF-12** — El sistema **ha de proporcionar a** l'usuari **la capacitat de** cercar moviments pel text de la descripció, sense distingir majúscules i minúscules, combinable amb els filtres de RF-11.
- **RF-13** — El sistema **ha de** paginar el llistat de moviments a 20 moviments per pàgina.

**Resum mensual**

- **RF-14** — El sistema **ha de** mostrar al dashboard, per al mes seleccionat, el total d'ingressos, el total de despeses, el saldo del mes i el saldo acumulat, calculats amb consultes SQL agregades (`SUM`).
- **RF-15** — Quan l'usuari accedeixi al dashboard sense indicar el mes, el sistema **ha de** mostrar el mes actual. Si el mes indicat no té el format `AAAA-MM`, el sistema **ha de** mostrar el mes actual i l'avís "Mes no vàlid".

### 4.2 Requisits funcionals — Increment 2

**Pressupostos**

- **RF-16** — El sistema **ha de proporcionar a** l'usuari **la capacitat d'**assignar, modificar i eliminar un límit mensual de despesa (més gran que 0) per a cada categoria de tipus `despesa`, amb un únic límit per categoria i mes.
- **RF-17** — El sistema **ha de** mostrar, per a cada pressupost del mes seleccionat, l'import gastat, el límit, el percentatge consumit i una barra de progrés.
- **RF-18** — Quan la despesa d'una categoria arribi al 80 % del seu límit i no arribi al 100 %, el sistema **ha de** mostrar la barra en color taronja i l'avís "<Categoria>: has superat el 80 % del pressupost".
- **RF-19** — Quan la despesa d'una categoria arribi al 100 % del seu límit o el superi, el sistema **ha de** mostrar la barra en color vermell i l'avís "<Categoria>: has superat el pressupost".

**Objectius d'estalvi**

- **RF-20** — El sistema **ha de proporcionar a** l'usuari **la capacitat de** crear un objectiu d'estalvi indicant-ne el nom, l'import objectiu (més gran que 0) i, opcionalment, una data límit posterior a la data actual.
- **RF-21** — El sistema **ha de proporcionar a** l'usuari **la capacitat de** registrar aportacions (import més gran que 0 i data) a un objectiu d'estalvi.
- **RF-22** — El sistema **ha de** mostrar, per a cada objectiu, l'import acumulat, el percentatge assolit i una barra de progrés. Quan el percentatge sigui com a mínim el 100 %, el sistema **ha de** marcar l'objectiu com a "Assolit".
- **RF-23** — El sistema **ha de** tractar les aportacions de manera independent dels moviments: una aportació no modifica cap saldo ni cap resum mensual.

**Dashboard i exportació**

- **RF-24** — El sistema **ha de** mostrar al dashboard un gràfic circular amb la distribució de la despesa del mes seleccionat per categoria, fent servir el color de cada categoria.
- **RF-25** — El sistema **ha de** mostrar al dashboard un gràfic de barres amb els ingressos i les despeses dels 6 últims mesos (inclòs el seleccionat), amb valor 0 als mesos sense moviments.
- **RF-26** — El sistema **ha de** ser capaç de proporcionar les dades dels gràfics en format JSON a la ruta `/api/dashboard?mes=AAAA-MM`.
- **RF-27** — El sistema **ha de proporcionar a** l'usuari **la capacitat d'**exportar els moviments d'un mes en un fitxer CSV anomenat `moviments_AAAA-MM.csv`, codificat en UTF-8, amb separador `;`, decimals amb coma i les columnes `data;tipus;categoria;descripcio;import`. Si el mes no té moviments, el fitxer **ha de** contenir només la capçalera.

### 4.3 Requisits no funcionals

- **RNF-01** — El sistema **ha de** desenvolupar-se amb Flask 3 i SQLite3 mitjançant el mòdul estàndard `sqlite3`, sense cap ORM, amb l'esquema definit a `schema.sql` i les claus foranes activades (`PRAGMA foreign_keys = ON`).
- **RNF-02** — El sistema **ha de** guardar tots els imports com a enters en cèntims i **ha de** mostrar-los amb el format `1.234,56 €`.
- **RNF-03** — El sistema **ha de** fer totes les validacions al servidor, independentment de les validacions que faci el navegador.
- **RNF-04** — El sistema **ha de** fer servir consultes SQL parametritzades a totes les operacions amb la base de dades.
- **RNF-05** — El sistema **ha de** tenir com a mínim un test automatitzat amb pytest per a cada requisit funcional, executat sobre una base de dades SQLite temporal.
- **RNF-06** — El sistema **ha de** mostrar tota la interfície en català i fer servir dates en format `DD/MM/AAAA` a la interfície i `AAAA-MM-DD` a la base de dades.
- **RNF-07** — El sistema **ha de** construir el frontend amb HTML, CSS propi i JavaScript vanilla; l'única llibreria externa permesa és Chart.js, carregada via CDN.
- **RNF-08** — El sistema **hauria de** generar la pàgina del dashboard en menys de 500 ms amb 5.000 moviments a la base de dades.

---

## 5. Criteris d'acceptació i proves (Gherkin scenarios)

Cada escenari porta l'etiqueta del requisit que valida i es correspon amb un test de pytest (`tests/test_<funcionalitat>.py`).

### 5.1 Increment 1

```gherkin
# language: ca
Característica: Gestió de categories
  Com a usuari
  Vull gestionar les categories d'ingrés i de despesa
  Per classificar els meus moviments

  @RF-01
  Escenari: Categories precarregades en el primer inici
    Donat que la base de dades és buida
    Quan s'inicialitza l'aplicació
    Aleshores existeixen 4 categories de tipus "ingres" i 6 de tipus "despesa"
    I existeix la categoria "Transport" de tipus "despesa"

  @RF-02
  Escenari: Crear una categoria nova
    Quan creo la categoria "Gimnàs" de tipus "despesa"
    Aleshores la categoria "Gimnàs" apareix al llistat de categories de despesa

  @RF-02
  Escenari: Rebutjar una categoria amb nom buit
    Quan intento crear una categoria amb nom "" de tipus "despesa"
    Aleshores veig l'error "El nom és obligatori"
    I no s'ha creat cap categoria nova

  @RF-03
  Escenari: Reanomenar una categoria
    Donat que existeix la categoria "Oci" de tipus "despesa"
    Quan la reanomeno a "Oci i cultura"
    Aleshores la categoria "Oci i cultura" apareix al llistat
    I els moviments que eren d'"Oci" ara són d'"Oci i cultura"

  @RF-04
  Escenari: Rebutjar un nom de categoria duplicat
    Donat que existeix la categoria "Transport" de tipus "despesa"
    Quan intento crear la categoria "transport" de tipus "despesa"
    Aleshores veig l'error "Ja existeix una categoria amb aquest nom"

  @RF-05
  Escenari: Esborrar una categoria sense moviments
    Donat que existeix la categoria "Gimnàs" sense moviments
    Quan l'esborro
    Aleshores la categoria "Gimnàs" ja no apareix al llistat

  @RF-05
  Escenari: No es pot esborrar una categoria amb moviments
    Donat que la categoria "Transport" té 3 moviments
    Quan intento esborrar-la
    Aleshores veig l'error "No es pot esborrar: la categoria té 3 moviments"
    I la categoria "Transport" continua al llistat
```

```gherkin
# language: ca
Característica: Gestió de moviments
  Com a usuari
  Vull registrar, modificar i consultar els meus ingressos i despeses
  Per tenir controlats els meus diners

  Rerefons:
    Donat que existeixen les categories predeterminades

  @RF-06
  Escenari: Registrar una despesa vàlida
    Quan registro una despesa de "12,50" € amb data "02/12/2026", categoria "Transport" i descripció "Abonament T-Jove"
    Aleshores el moviment apareix al llistat amb import "-12,50 €"
    I a la base de dades es desa amb import_centims 1250

  @RF-07
  Esquema de l'escenari: Rebutjar moviments amb dades invàlides
    Quan registro una despesa amb import "<import>", data "<data>" i categoria "<categoria>"
    Aleshores la resposta té el codi 400
    I veig l'error "<missatge>"
    I el formulari conserva els valors introduïts
    I no s'ha desat cap moviment

    Exemples:
      | import     | data       | categoria  | missatge                                  |
      | 0          | 02/12/2026 | Transport  | L'import ha de ser més gran que 0         |
      | -5         | 02/12/2026 | Transport  | L'import ha de ser més gran que 0         |
      | 12,345     | 02/12/2026 | Transport  | L'import admet com a màxim 2 decimals     |
      | 2000000    | 02/12/2026 | Transport  | L'import no pot superar 1.000.000 €       |
      | 12,50      | 31/02/2026 | Transport  | La data no és vàlida                      |
      | 12,50      | 02/12/2026 | Inexistent | La categoria no existeix                  |
      | 12,50      | 02/12/2026 | Feina      | El tipus no coincideix amb la categoria   |

  @RF-08
  Escenari: Modificar l'import d'un moviment
    Donat que existeix una despesa de "24,80" € amb descripció "Sopar amb amics"
    Quan en canvio l'import a "20,00" €
    Aleshores el moviment "Sopar amb amics" mostra l'import "-20,00 €"

  @RF-08
  Escenari: La modificació també es valida
    Donat que existeix una despesa de "24,80" € amb descripció "Sopar amb amics"
    Quan en canvio l'import a "0"
    Aleshores veig l'error "L'import ha de ser més gran que 0"
    I el moviment conserva l'import "-24,80 €"

  @RF-09
  Escenari: Esborrar un moviment amb confirmació
    Donat que existeix una despesa amb descripció "Cinema"
    Quan l'esborro i confirmo l'acció
    Aleshores el moviment "Cinema" ja no apareix al llistat

  @RF-10
  Escenari: Llistat ordenat per data descendent
    Donat que existeixen moviments amb dates "27/11/2026", "02/12/2026" i "29/11/2026"
    Quan obro el llistat de moviments
    Aleshores els veig en l'ordre "02/12/2026", "29/11/2026", "27/11/2026"

  @RF-11
  Escenari: Filtrar per mes i categoria
    Donat que existeixen 2 despeses de "Transport" i 3 d'"Oci" al desembre de 2026
    I existeix 1 despesa de "Transport" al novembre de 2026
    Quan filtro pel mes "2026-12" i la categoria "Transport"
    Aleshores veig exactament 2 moviments

  @RF-12
  Escenari: Cercar per descripció sense distingir majúscules
    Donat que existeix una despesa amb descripció "Abonament T-Jove"
    Quan cerco el text "t-jove"
    Aleshores veig el moviment "Abonament T-Jove"

  @RF-13
  Escenari: Paginació del llistat
    Donat que existeixen 25 moviments
    Quan obro la pàgina 1 del llistat
    Aleshores veig 20 moviments
    I quan obro la pàgina 2 veig 5 moviments
```

```gherkin
# language: ca
Característica: Resum mensual
  Com a usuari
  Vull veure el resum del mes
  Per saber quants diners em queden

  @RF-14
  Escenari: Càlcul del resum del mes
    Donat que al novembre de 2026 tinc un ingrés de "3.000,00" € i una despesa de "43,45" €
    I al desembre de 2026 tinc ingressos de "640,00" € i despeses de "412,35" €
    Quan consulto el dashboard del mes "2026-12"
    Aleshores veig "Ingressos del mes" igual a "640,00 €"
    I veig "Despeses del mes" igual a "412,35 €"
    I veig "Saldo del mes" igual a "227,65 €"
    I veig "Saldo acumulat" igual a "3.184,20 €"

  @RF-14
  Escenari: Mes sense moviments
    Donat que no hi ha cap moviment al gener de 2027
    Quan consulto el dashboard del mes "2027-01"
    Aleshores veig "Ingressos del mes", "Despeses del mes" i "Saldo del mes" iguals a "0,00 €"

  @RF-15
  Escenari: Mes per defecte
    Donat que avui és "17/12/2026"
    Quan obro el dashboard sense indicar cap mes
    Aleshores veig el resum del mes "2026-12"

  @RF-15
  Escenari: Mes amb format invàlid
    Donat que avui és "17/12/2026"
    Quan obro el dashboard amb el mes "2026-13"
    Aleshores veig l'avís "Mes no vàlid"
    I veig el resum del mes "2026-12"
```

### 5.2 Increment 2

```gherkin
# language: ca
Característica: Pressupostos mensuals
  Com a usuari
  Vull fixar límits de despesa per categoria
  Per no gastar més del compte

  @RF-16
  Escenari: Assignar un pressupost
    Quan assigno un límit de "100,00" € a la categoria "Oci" per al mes "2026-12"
    Aleshores el pressupost d'"Oci" de "2026-12" té un límit de "100,00 €"

  @RF-16
  Escenari: Només un pressupost per categoria i mes
    Donat que "Oci" ja té un límit de "100,00" € per al mes "2026-12"
    Quan assigno un límit de "120,00" € a "Oci" per al mes "2026-12"
    Aleshores el pressupost d'"Oci" de "2026-12" té un límit de "120,00 €"
    I només existeix un pressupost d'"Oci" per a "2026-12"

  @RF-16
  Escenari: No es pot assignar pressupost a una categoria d'ingrés
    Quan intento assignar un límit de "100,00" € a la categoria "Feina"
    Aleshores veig l'error "Només es poden pressupostar categories de despesa"

  @RF-17
  Esquema de l'escenari: Estat del pressupost segons el percentatge consumit
    Donat que "Oci" té un límit de "100,00" € per al mes "2026-12"
    I he gastat "<gastat>" € en "Oci" al desembre de 2026
    Quan consulto el dashboard del mes "2026-12"
    Aleshores la barra d'"Oci" mostra "<percentatge>" en color "<color>"
    I <avís>

    Exemples:
      | gastat | percentatge | color   | avís                                                        |
      | 50,00  | 50 %        | verd    | no veig cap avís d'"Oci"                                    |
      | 80,00  | 80 %        | taronja | veig l'avís "Oci: has superat el 80 % del pressupost"       |
      | 95,00  | 95 %        | taronja | veig l'avís "Oci: has superat el 80 % del pressupost"       |
      | 100,00 | 100 %       | vermell | veig l'avís "Oci: has superat el pressupost"                |
      | 130,00 | 130 %       | vermell | veig l'avís "Oci: has superat el pressupost"                |
```

> Aquest esquema valida RF-17, RF-18 i RF-19 alhora: les files del 80 % i el 95 % comproven RF-18, i les del 100 % i el 130 %, RF-19.

```gherkin
# language: ca
Característica: Objectius d'estalvi
  Com a usuari
  Vull definir objectius d'estalvi i fer-hi aportacions
  Per saber quant em falta per aconseguir-los

  @RF-20
  Escenari: Crear un objectiu d'estalvi
    Quan creo l'objectiu "Viatge a Roma" amb un import de "300,00" € i data límit "30/06/2027"
    Aleshores l'objectiu "Viatge a Roma" apareix amb un progrés de "0 %"

  @RF-20
  Escenari: Rebutjar una data límit passada
    Donat que avui és "17/12/2026"
    Quan intento crear l'objectiu "Portàtil" amb data límit "01/12/2026"
    Aleshores veig l'error "La data límit ha de ser posterior a avui"

  @RF-21 @RF-22
  Escenari: Aportacions i percentatge assolit
    Donat que existeix l'objectiu "Viatge a Roma" de "300,00" €
    Quan hi faig aportacions de "50,00" € i "25,00" €
    Aleshores l'objectiu mostra "75,00 € de 300,00 €" i un progrés de "25 %"

  @RF-22
  Escenari: Objectiu assolit
    Donat que existeix l'objectiu "Viatge a Roma" de "300,00" € amb "280,00" € acumulats
    Quan hi faig una aportació de "40,00" €
    Aleshores l'objectiu es marca com a "Assolit"
    I la barra de progrés es mostra plena

  @RF-23
  Escenari: Les aportacions no modifiquen el saldo
    Donat que el saldo del mes "2026-12" és "227,65 €"
    Quan faig una aportació de "50,00" € a l'objectiu "Viatge a Roma"
    Aleshores el saldo del mes "2026-12" continua sent "227,65 €"
```

```gherkin
# language: ca
Característica: Dashboard amb gràfics i exportació
  Com a usuari
  Vull veure gràfics i exportar els meus moviments
  Per entendre en què gasto i guardar-ne una còpia

  @RF-24 @RF-26
  Escenari: Dades del gràfic per categoria
    Donat que al desembre de 2026 he gastat "35,00" € en "Oci" i "20,00" € en "Transport"
    Quan demano "/api/dashboard?mes=2026-12"
    Aleshores la resposta és un JSON amb codi 200
    I "per_categoria" conté "Oci" amb 3500 cèntims i "Transport" amb 2000 cèntims

  @RF-25 @RF-26
  Escenari: Evolució dels últims 6 mesos amb mesos buits
    Donat que només hi ha moviments a "2026-12" i "2026-09"
    Quan demano "/api/dashboard?mes=2026-12"
    Aleshores "evolucio" té 6 elements, de "2026-07" a "2026-12"
    I els mesos "2026-07", "2026-08", "2026-10" i "2026-11" tenen ingressos i despeses iguals a 0

  @RF-24
  Escenari: Mes sense despeses
    Donat que no hi ha cap despesa al gener de 2027
    Quan consulto el dashboard del mes "2027-01"
    Aleshores veig el missatge "Encara no hi ha despeses aquest mes" en lloc del gràfic circular

  @RF-27
  Escenari: Exportar els moviments d'un mes
    Donat que al desembre de 2026 hi ha una despesa de "12,50" € amb data "02/12/2026", categoria "Transport" i descripció "Abonament T-Jove"
    Quan exporto el mes "2026-12"
    Aleshores descarrego el fitxer "moviments_2026-12.csv"
    I la primera línia és "data;tipus;categoria;descripcio;import"
    I conté la línia "2026-12-02;despesa;Transport;Abonament T-Jove;12,50"

  @RF-27
  Escenari: Exportar un mes sense moviments
    Quan exporto el mes "2027-01"
    Aleshores el fitxer només conté la línia "data;tipus;categoria;descripcio;import"
```

---

## 6. Evolució per iteracions

### 6.1 Pla d'increments

| Increment | Objectiu | Històries | Requisits | Estat |
|---|---|---|---|---|
| 1 — MVP | Categories, moviments, llistat amb filtres i resum mensual | HU-01 – HU-06 | RF-01 – RF-15, RNF-01 – RNF-07 | Completat |
| 2 — Avançat | Pressupostos, objectius d'estalvi, gràfics i exportació CSV | HU-07 – HU-10 | RF-16 – RF-27, RNF-08 | Completat |

### 6.2 Registre de canvis

| Versió | Data | Increment | Què s'ha incorporat | Tests |
|---|---|---|---|---|
| v1.0 | 17/12/2026 | — | Especificació inicial: visió general, user stories, models Mermaid, requisits SOPHIST i escenaris Gherkin. | — |
| v1.1 | 17/12/2026 | 1 | Categories (precàrrega, alta, reanomenar, esborrar), moviments (alta, edició, esborrat, validacions, filtres, cerca i paginació) i dashboard amb resum mensual. | 88 tests de pytest, tots correctes (RF-01 – RF-15) |
| v2.0 | 17/12/2026 | 2 | Pressupostos mensuals amb barres i avisos, objectius d'estalvi amb aportacions, gràfics del dashboard (Chart.js) amb API JSON i exportació a CSV. | 148 tests de pytest, tots correctes (RF-01 – RF-27 i RNF-08) |

---

## 7. Matriu de traçabilitat

| Requisit | Història | Escenaris Gherkin | Increment |
|---|---|---|---|
| RF-01 | HU-01 | Categories precarregades en el primer inici | 1 |
| RF-02 | HU-02 | Crear una categoria nova · Rebutjar una categoria amb nom buit | 1 |
| RF-03 | HU-02 | Reanomenar una categoria | 1 |
| RF-04 | HU-02 | Rebutjar un nom de categoria duplicat | 1 |
| RF-05 | HU-02 | Esborrar una categoria sense moviments · No es pot esborrar una categoria amb moviments | 1 |
| RF-06 | HU-03 | Registrar una despesa vàlida | 1 |
| RF-07 | HU-03 | Rebutjar moviments amb dades invàlides (7 exemples) | 1 |
| RF-08 | HU-04 | Modificar l'import d'un moviment · La modificació també es valida | 1 |
| RF-09 | HU-04 | Esborrar un moviment amb confirmació | 1 |
| RF-10 | HU-05 | Llistat ordenat per data descendent | 1 |
| RF-11 | HU-05 | Filtrar per mes i categoria | 1 |
| RF-12 | HU-05 | Cercar per descripció sense distingir majúscules | 1 |
| RF-13 | HU-05 | Paginació del llistat | 1 |
| RF-14 | HU-06 | Càlcul del resum del mes · Mes sense moviments | 1 |
| RF-15 | HU-06 | Mes per defecte · Mes amb format invàlid | 1 |
| RF-16 | HU-07 | Assignar un pressupost · Només un pressupost per categoria i mes · No es pot assignar pressupost a una categoria d'ingrés | 2 |
| RF-17 | HU-07 | Estat del pressupost segons el percentatge consumit | 2 |
| RF-18 | HU-07 | Estat del pressupost segons el percentatge consumit (files 80 % i 95 %) | 2 |
| RF-19 | HU-07 | Estat del pressupost segons el percentatge consumit (files 100 % i 130 %) | 2 |
| RF-20 | HU-08 | Crear un objectiu d'estalvi · Rebutjar una data límit passada | 2 |
| RF-21 | HU-08 | Aportacions i percentatge assolit | 2 |
| RF-22 | HU-08 | Aportacions i percentatge assolit · Objectiu assolit | 2 |
| RF-23 | HU-08 | Les aportacions no modifiquen el saldo | 2 |
| RF-24 | HU-09 | Dades del gràfic per categoria · Mes sense despeses | 2 |
| RF-25 | HU-09 | Evolució dels últims 6 mesos amb mesos buits | 2 |
| RF-26 | HU-09 | Dades del gràfic per categoria · Evolució dels últims 6 mesos amb mesos buits | 2 |
| RF-27 | HU-10 | Exportar els moviments d'un mes · Exportar un mes sense moviments | 2 |
