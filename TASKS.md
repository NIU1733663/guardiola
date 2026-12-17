# TASKS.md — Guardiola

Llista de comprovació de les tasques de desenvolupament, ordenada per dependències. Cada tasca indica els requisits de `SPECIFICATIONS.md` que implementa i les tasques de què depèn.

## Regles d'execució

1. Executa les tasques **en ordre** i **una a una**. No comencis una tasca si alguna de les seves dependències no està marcada com a feta.
2. Cada tasca es dona per acabada només quan:
   - el codi està implementat,
   - els tests de pytest associats estan escrits (a partir dels escenaris Gherkin del requisit),
   - `pytest` passa **sencer** sense errors.
3. Quan una tasca estigui acabada: marca-la amb `[x]` en aquest fitxer i fes **un commit** amb el missatge `Txx: <descripció curta>` (per exemple, `T09: crear categoria amb validacions`).
4. Si una tasca no es pot completar, deixa-la sense marcar, afegeix-hi una línia `> Bloquejada: <motiu>` i atura't.

Llegenda: `RF` = requisit funcional · `RNF` = requisit no funcional · `dep.` = dependències.

---

## Increment 1: Producte mínim viable (HU-01 – HU-06)

### Tasques d'Execució:

**Base del projecte**

- [x] **T01** · Crear l'estructura del projecte: paquet `app/` amb la *factory* `create_app(test_config=None)`, fitxer `run.py`, `.gitignore` (`instance/`, `__pycache__/`, `.pytest_cache/`) i ruta `/` que redirigeix a `/dashboard`. Crear `tests/conftest.py` amb les fixtures `app` (base de dades temporal) i `client`. Test: `GET /` retorna 302 cap a `/dashboard`. *(RNF-01, RNF-05 · dep. —)*
- [x] **T02** · Crear `app/db.py` amb `get_db()`, `close_db()` i `init_db()`, activant `PRAGMA foreign_keys = ON` a cada connexió, i la comanda `flask --app run init-db`. Test: després d'`init_db()`, les claus foranes estan activades. *(RNF-01, RNF-04 · dep. T01)*
- [x] **T03** · Crear `app/schema.sql` amb les taules `categoria` i `moviment`, amb totes les restriccions de la secció 3.1 (CHECK, UNIQUE, FOREIGN KEY ON DELETE RESTRICT) i un índex sobre `moviment(data)`. Test: inserir un moviment amb `import_centims = 0` o amb una categoria inexistent llança `sqlite3.IntegrityError`. *(RNF-01 · dep. T02)*
- [x] **T04** · Inserir les 10 categories predeterminades (4 d'ingrés i 6 de despesa), amb el seu color, en inicialitzar la base de dades per primer cop. Test: escenari "Categories precarregades en el primer inici". *(RF-01 · dep. T03)*
- [x] **T05** · Crear `app/format.py` amb les funcions de conversió: `text_a_centims("12,50") → 1250` (amb les validacions d'import de RF-07: > 0, màxim 2 decimals, màxim 1.000.000 €), `centims_a_text(123456) → "1.234,56 €"` i conversió de dates `DD/MM/AAAA ↔ AAAA-MM-DD`. Registrar `centims_a_text` com a filtre Jinja2 `euros`. Tests unitaris de cada funció, inclosos els casos invàlids. *(RNF-02, RNF-06, RF-07 · dep. T01)*
- [x] **T06** · Crear la plantilla `base.html` (capçalera "Guardiola", menú Dashboard · Moviments · Categories, zona de missatges *flash*) i `static/css/style.css` propi. Test: `GET /categories` conté el menú amb els 3 enllaços. *(RNF-06, RNF-07 · dep. T01)*

**Categories**

- [x] **T07** · Pàgina `GET /categories` amb el llistat de categories separat en dues seccions (Ingressos i Despeses), ordenat alfabèticament. Test: es mostren les 10 categories predeterminades a la secció correcta. *(RF-02 · dep. T04, T06)*
- [x] **T08** · Crear una categoria (`GET/POST /categories/nova`): nom d'1 a 30 caràcters i tipus `ingres`/`despesa`; el color s'assigna automàticament d'una paleta fixa. Rebutjar noms buits o duplicats per al mateix tipus sense distingir majúscules. Tests: escenaris "Crear una categoria nova", "Rebutjar una categoria amb nom buit" i "Rebutjar un nom de categoria duplicat". *(RF-02, RF-04 · dep. T07)*
- [ ] **T09** · Reanomenar una categoria (`GET/POST /categories/<id>/editar`) sense permetre canviar-ne el tipus, amb la mateixa validació de duplicats. Test: escenari "Reanomenar una categoria". *(RF-03, RF-04 · dep. T08)*
- [ ] **T10** · Esborrar una categoria (`POST /categories/<id>/esborrar`) només si no té moviments; si en té, mostrar "No es pot esborrar: la categoria té N moviments". Tests: escenaris "Esborrar una categoria sense moviments" i "No es pot esborrar una categoria amb moviments". *(RF-05 · dep. T08, T03)*

**Moviments**

- [ ] **T11** · Formulari i alta de moviment (`GET/POST /moviments/nou`): tipus, import, data, categoria (desplegable agrupat per tipus) i descripció opcional (màxim 100 caràcters). Desa l'import en cèntims. Test: escenari "Registrar una despesa vàlida". *(RF-06, RNF-02 · dep. T05, T07)*
- [ ] **T12** · Validació al servidor del formulari de moviment: import (via `text_a_centims`), data vàlida, categoria existent i tipus coincident amb la categoria. En cas d'error: codi 400, missatge per camp i valors conservats. Test: esquema "Rebutjar moviments amb dades invàlides" (7 exemples). *(RF-07, RNF-03 · dep. T11)*
- [ ] **T13** · Pàgina `GET /moviments` amb el llistat ordenat per data descendent i, a igualtat de data, per `id` descendent. Ingressos en verd amb `+` i despeses en vermell amb `-`. Test: escenari "Llistat ordenat per data descendent". *(RF-10 · dep. T11)*
- [ ] **T14** · Filtres del llistat per mes (`mes=AAAA-MM`) i per categoria (`categoria=<id>`), combinables i conservats a la URL. Test: escenari "Filtrar per mes i categoria". *(RF-11 · dep. T13)*
- [ ] **T15** · Cerca per descripció (`q=<text>`) sense distingir majúscules, combinable amb els filtres de T14. Test: escenari "Cercar per descripció sense distingir majúscules". *(RF-12 · dep. T14)*
- [ ] **T16** · Paginació del llistat a 20 moviments per pàgina (`pagina=N`) amb enllaços Anterior/Següent que conserven els filtres. Test: escenari "Paginació del llistat". *(RF-13 · dep. T15)*
- [ ] **T17** · Editar un moviment (`GET/POST /moviments/<id>/editar`) reutilitzant el formulari i les validacions de T12. Retorna 404 si el moviment no existeix. Tests: escenaris "Modificar l'import d'un moviment" i "La modificació també es valida". *(RF-08 · dep. T12, T13)*
- [ ] **T18** · Esborrar un moviment (`POST /moviments/<id>/esborrar`) amb confirmació prèvia (`confirm()` de JavaScript vanilla). Test: escenari "Esborrar un moviment amb confirmació". *(RF-09 · dep. T13)*

**Resum mensual i dashboard**

- [ ] **T19** · Crear `app/consultes.py` amb les consultes SQL agregades (`SUM ... GROUP BY tipus`) que calculen ingressos, despeses i saldo d'un mes i el saldo acumulat fins a l'últim dia del mes. Tests unitaris amb les dades de l'escenari "Càlcul del resum del mes". *(RF-14, RNF-04 · dep. T03)*
- [ ] **T20** · Pàgina `GET /dashboard?mes=AAAA-MM` amb el selector de mes i les 4 targetes de resum. Mes actual per defecte; si el format és invàlid, mostrar el mes actual i l'avís "Mes no vàlid". Tests: escenaris "Càlcul del resum del mes", "Mes sense moviments", "Mes per defecte" i "Mes amb format invàlid". *(RF-14, RF-15 · dep. T19, T06)*
- [ ] **T21** · Afegir al dashboard el formulari "Nou moviment" (envia a `/moviments/nou` i torna al dashboard) i la taula dels 5 últims moviments del mes amb les accions Editar i Esborrar. Test: després de crear un moviment des del dashboard, apareix a la taula i les targetes s'actualitzen. *(RF-06, RF-10, RF-14 · dep. T20, T17, T18)*

**Tancament de l'Increment 1**

- [ ] **T22** · Tancar l'increment: `pytest` passa sencer, cada requisit RF-01 – RF-15 té almenys un test, s'actualitzen les seccions 6.1 i 6.2 de `SPECIFICATIONS.md` (versió v1.1), es crea `instruccions.txt` i es fa el tag de Git `increment-1`. *(RNF-05 · dep. T01 – T21)*

---

## Increment 2: Funcionalitats avançades (HU-07 – HU-10)

### Tasques d'Execució:

**Esquema**

- [ ] **T23** · Ampliar `schema.sql` amb les taules `pressupost`, `objectiu_estalvi` i `aportacio`, amb les restriccions de la secció 3.1 (`CREATE TABLE IF NOT EXISTS`, per no perdre les dades de l'Increment 1). Afegir Pressupostos i Objectius al menú. Test: inserir un pressupost duplicat per a la mateixa categoria i mes llança `IntegrityError`. *(RNF-01 · dep. T22)*

**Pressupostos**

- [ ] **T24** · Pàgina `GET/POST /pressupostos?mes=AAAA-MM` per assignar, modificar (si ja existeix, s'actualitza) i eliminar el límit mensual de cada categoria de despesa. Rebutjar categories d'ingrés i límits ≤ 0. Tests: escenaris "Assignar un pressupost", "Només un pressupost per categoria i mes" i "No es pot assignar pressupost a una categoria d'ingrés". *(RF-16 · dep. T23)*
- [ ] **T25** · Afegir a `consultes.py` el càlcul de l'estat de cada pressupost del mes: gastat, límit, percentatge i estat (`ok` < 80 %, `avis` de 80 % a < 100 %, `superat` ≥ 100 %). Test: esquema "Estat del pressupost segons el percentatge consumit" (5 exemples) sobre la funció. *(RF-17, RF-18, RF-19 · dep. T24, T19)*
- [ ] **T26** · Mostrar les barres de progrés (verd, taronja o vermell) i els avisos "<Categoria>: has superat el 80 % del pressupost" / "<Categoria>: has superat el pressupost" a `/pressupostos` i al bloc "Pressupostos del mes" del dashboard. Test: esquema "Estat del pressupost segons el percentatge consumit" sobre l'HTML del dashboard. *(RF-17, RF-18, RF-19 · dep. T25, T20)*

**Objectius d'estalvi**

- [ ] **T27** · Crear un objectiu d'estalvi (`GET/POST /objectius/nou`): nom, import objectiu > 0 i data límit opcional posterior a avui. Tests: escenaris "Crear un objectiu d'estalvi" i "Rebutjar una data límit passada". *(RF-20 · dep. T23, T05)*
- [ ] **T28** · Registrar aportacions a un objectiu (`POST /objectius/<id>/aportacions`) amb import > 0 i data. Test: escenari "Aportacions i percentatge assolit". *(RF-21 · dep. T27)*
- [ ] **T29** · Pàgina `GET /objectius` amb l'import acumulat, el percentatge, la barra de progrés (plena a partir del 100 %) i l'etiqueta "Assolit". Tests: escenaris "Aportacions i percentatge assolit" i "Objectiu assolit". *(RF-22 · dep. T28)*
- [ ] **T30** · Verificar que les aportacions no intervenen en cap consulta de saldo ni de resum. Test: escenari "Les aportacions no modifiquen el saldo". *(RF-23 · dep. T28, T19)*

**Dashboard amb gràfics**

- [ ] **T31** · Ruta `GET /api/dashboard?mes=AAAA-MM` que retorna JSON amb `per_categoria` (despesa del mes per categoria, amb el color) i `evolucio` (ingressos i despeses dels 6 últims mesos, amb 0 als mesos buits). Retorna 400 si el mes és invàlid. Tests: escenaris "Dades del gràfic per categoria" i "Evolució dels últims 6 mesos amb mesos buits". *(RF-24, RF-25, RF-26 · dep. T19)*
- [ ] **T32** · Crear `static/js/dashboard.js` (JavaScript vanilla) que demana `/api/dashboard` i dibuixa amb Chart.js (CDN) el gràfic circular i el de barres; si no hi ha despeses, mostra "Encara no hi ha despeses aquest mes". Test: escenari "Mes sense despeses" (el missatge és a l'HTML quan `per_categoria` és buit). *(RF-24, RF-25, RNF-07 · dep. T31, T26)*

**Exportació**

- [ ] **T33** · Ruta `GET /exportar?mes=AAAA-MM` que descarrega `moviments_AAAA-MM.csv` (UTF-8, separador `;`, decimals amb coma, columnes `data;tipus;categoria;descripcio;import`), i botó "Exportar CSV" al menú. Tests: escenaris "Exportar els moviments d'un mes" i "Exportar un mes sense moviments". *(RF-27 · dep. T23, T05)*

**Tancament de l'Increment 2**

- [ ] **T34** · Comprovar el rendiment: test que insereix 5.000 moviments i verifica que `GET /dashboard` respon en menys de 500 ms. *(RNF-08 · dep. T26, T32)*
- [ ] **T35** · Tancar l'increment: `pytest` passa sencer, cada requisit RF-16 – RF-27 té almenys un test, s'actualitzen les seccions 6.1 i 6.2 de `SPECIFICATIONS.md` (versió v2.0), s'actualitza `instruccions.txt`, es crea `repositori.txt` i es fa el tag de Git `increment-2`. *(RNF-05 · dep. T23 – T34)*

---

## Traçabilitat requisit → tasques

| Requisit | Tasques | Requisit | Tasques |
|---|---|---|---|
| RF-01 | T04 | RF-16 | T24 |
| RF-02 | T07, T08 | RF-17 | T25, T26 |
| RF-03 | T09 | RF-18 | T25, T26 |
| RF-04 | T08, T09 | RF-19 | T25, T26 |
| RF-05 | T10 | RF-20 | T27 |
| RF-06 | T11, T21 | RF-21 | T28 |
| RF-07 | T05, T12 | RF-22 | T29 |
| RF-08 | T17 | RF-23 | T30 |
| RF-09 | T18 | RF-24 | T31, T32 |
| RF-10 | T13, T21 | RF-25 | T31, T32 |
| RF-11 | T14 | RF-26 | T31 |
| RF-12 | T15 | RF-27 | T33 |
| RF-13 | T16 | RNF-01 | T01, T02, T03, T23 |
| RF-14 | T19, T20, T21 | RNF-02 – RNF-04 | T02, T05, T11, T12, T19 |
| RF-15 | T20 | RNF-05 – RNF-08 | T01, T05, T06, T22, T32, T34, T35 |
