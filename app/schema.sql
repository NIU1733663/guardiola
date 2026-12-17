CREATE TABLE IF NOT EXISTS categoria (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL CHECK (length(nom) BETWEEN 1 AND 30),
    tipus TEXT NOT NULL CHECK (tipus IN ('ingres', 'despesa')),
    color TEXT NOT NULL CHECK (
        color GLOB '#[0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f]'
    ),
    UNIQUE (nom COLLATE NOCASE, tipus)
);

CREATE TABLE IF NOT EXISTS moviment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipus TEXT NOT NULL CHECK (tipus IN ('ingres', 'despesa')),
    import_centims INTEGER NOT NULL CHECK (
        import_centims > 0 AND import_centims <= 100000000
    ),
    data TEXT NOT NULL CHECK (
        data GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
    ),
    categoria_id INTEGER NOT NULL,
    descripcio TEXT CHECK (length(descripcio) <= 100),
    creat_el TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (categoria_id) REFERENCES categoria (id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_moviment_data ON moviment (data);

CREATE TABLE IF NOT EXISTS pressupost (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    categoria_id INTEGER NOT NULL,
    mes TEXT NOT NULL CHECK (mes GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]'),
    limit_centims INTEGER NOT NULL CHECK (limit_centims > 0),
    UNIQUE (categoria_id, mes),
    FOREIGN KEY (categoria_id) REFERENCES categoria (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS objectiu_estalvi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL CHECK (length(nom) > 0),
    import_objectiu_centims INTEGER NOT NULL CHECK (import_objectiu_centims > 0),
    data_limit TEXT CHECK (
        data_limit GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
    ),
    creat_el TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS aportacio (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    objectiu_id INTEGER NOT NULL,
    import_centims INTEGER NOT NULL CHECK (import_centims > 0),
    data TEXT NOT NULL CHECK (
        data GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
    ),
    FOREIGN KEY (objectiu_id) REFERENCES objectiu_estalvi (id) ON DELETE CASCADE
);
