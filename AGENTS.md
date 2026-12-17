# AGENTS.md — Directives per a OpenCode

Projecte **Guardiola**: gestor de finances personals (Flask + SQLite). La font de veritat és `SPECIFICATIONS.md`; l'ordre de treball és `TASKS.md`. No implementis res que no estigui especificat en aquests dos fitxers.

## Entorn i Stack Tècnic

- Python 3.11 dins del devcontainer del projecte.
- Backend: Flask 3 amb *application factory* (`create_app`) i un Blueprint per mòdul: `categories`, `moviments`, `dashboard`, `pressupostos`, `objectius`, `exportar`.
- Persistència: SQLite3 amb el mòdul estàndard `sqlite3`, SQL escrit a mà. Esquema a `app/schema.sql`. Base de dades a `instance/guardiola.sqlite`.
- Frontend: plantilles Jinja2 + HTML5 + CSS propi (`app/static/css/style.css`) + JavaScript vanilla (`app/static/js/`). Chart.js via CDN, només per als gràfics del dashboard (Increment 2).
- Tests: pytest + pytest-flask.
- Dependències: només les de `requirements.txt` (Flask, pytest, pytest-flask, python-dotenv).

Estructura de carpetes:

```
app/
  __init__.py          # create_app() i registre de Blueprints
  db.py                # get_db, close_db, init_db, comanda init-db
  schema.sql
  format.py            # conversió d'imports (cèntims) i dates
  consultes.py         # consultes SQL agregades (resums, pressupostos, gràfics)
  blueprints/
    categories.py  moviments.py  dashboard.py
    pressupostos.py  objectius.py  exportar.py
  templates/
    base.html  dashboard.html
    categories/  moviments/  pressupostos/  objectius/
  static/
    css/style.css
    js/dashboard.js
tests/
  conftest.py
  test_<modul>.py
run.py
instance/              # base de dades (no es puja a Git)
```

## Comandes de Desenvolupament

```bash
pip install -r requirements.txt          # instal·lar dependències
flask --app run init-db                  # crear la base de dades i les categories inicials
flask --app run run --debug              # executar l'aplicació a http://127.0.0.1:5000
pytest                                   # executar tots els tests
pytest tests/test_moviments.py -v        # executar els tests d'un mòdul
git add -A && git commit -m "Txx: ..."   # commit en acabar cada tasca
```

## Convencions de Codi

- Codi i noms en català sense accents (`moviment`, `categoria`, `import_centims`), seguint els noms de l'esquema de `SPECIFICATIONS.md` (secció 3.1).
- Estil PEP 8, funcions curtes, sense lògica de negoci a les plantilles.
- Imports sempre en **cèntims (int)** a Python i a la base de dades. La conversió a text només es fa amb `app/format.py` i el filtre Jinja2 `euros`.
- Dates en ISO `AAAA-MM-DD` a la base de dades i `DD/MM/AAAA` a la interfície.
- **Sempre** consultes parametritzades (`?`); mai concatenar valors dins d'una cadena SQL.
- Les consultes agregades (resums, pressupostos, gràfics) van a `app/consultes.py`, no als Blueprints.
- Tota la interfície en català. Els missatges d'error han de ser **exactament** els que indiquen els requisits i els escenaris Gherkin.
- Errors de validació: retornar el formulari amb codi HTTP 400 i els valors introduïts. Recurs inexistent: 404.
- Tests: un fitxer per mòdul (`tests/test_categories.py`, ...). El nom de cada test indica el requisit: `test_rf07_import_zero_es_rebutja`. Cada test fa servir la base de dades temporal de `conftest.py`, mai `instance/guardiola.sqlite`.

## Regles de Gestió de Tasques (`TASKS.md`)

1. Llegeix `TASKS.md` i agafa la **primera tasca sense marcar** que tingui totes les dependències fetes.
2. Abans d'escriure codi, llegeix els requisits (RF/RNF) i els escenaris Gherkin que cita la tasca a `SPECIFICATIONS.md`.
3. Implementa **només aquella tasca**. No avancis feina de tasques posteriors.
4. Escriu els tests a partir dels escenaris Gherkin de la tasca i executa `pytest` sencer.
5. Només si tots els tests passen: marca la tasca amb `[x]` a `TASKS.md` i fes un commit `Txx: <descripció curta>`.
6. Si un test falla, corregeix el codi (no el test, llevat que el test contradigui l'especificació). Si no ho aconsegueixes, afegeix `> Bloquejada: <motiu>` sota la tasca i atura't.
7. No comencis l'Increment 2 fins que T22 estigui feta.
8. Atura't després de cada tasca i espera confirmació abans de continuar amb la següent.

## Restriccions de Desenvolupament

- **Prohibit**: ORMs (SQLAlchemy o similars), frameworks o llibreries de frontend (React, Vue, Bootstrap, jQuery, Tailwind) i qualsevol dependència Python que no sigui a `requirements.txt`.
- **Prohibit**: sistemes d'usuaris, login o registre (l'aplicació és mono-usuari).
- **Prohibit**: modificar `SPECIFICATIONS.md`, excepte les seccions 6.1 i 6.2 a les tasques de tancament (T22 i T35).
- No esborrar ni desactivar tests existents per fer passar la suite.
- No guardar imports com a `float` ni fer càlculs de diners amb decimals.
- No pujar a Git la carpeta `instance/`, la base de dades ni fitxers `__pycache__`.
- Si l'especificació és ambigua o incompleta per fer una tasca, **no improvisis**: atura't i pregunta quina interpretació cal seguir.
