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
