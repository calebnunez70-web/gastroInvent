import sqlite3

DATABASE = 'gastroinvent.db'


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre    TEXT    NOT NULL,
            descripcion TEXT  DEFAULT '',
            cantidad  INTEGER NOT NULL DEFAULT 0,
            precio    REAL    NOT NULL DEFAULT 0.0,
            categoria TEXT    DEFAULT '',
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    count = conn.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
    if count == 0:
        datos = [
            ('Harina de Trigo',    'Harina todo uso para repostería y cocina',     50,  3500.00,  'Cereales'),
            ('Aceite de Oliva',    'Aceite extra virgen, 1 litro',                 30,  28000.00, 'Aceites'),
            ('Sal Marina',         'Sal marina fina para cocina',                  100, 1800.00,  'Condimentos'),
            ('Azúcar Blanca',      'Azúcar refinada 1 kg',                         45,  2200.00,  'Endulzantes'),
            ('Leche Entera',       'Leche entera pasteurizada, 1 litro',           60,  3200.00,  'Lácteos'),
            ('Queso Mozzarella',   'Queso mozzarella para pizza, 500 g',           20,  18000.00, 'Lácteos'),
            ('Tomate Cherry',      'Tomates cherry frescos, 250 g',                 5,  4500.00,  'Verduras'),
            ('Pollo Entero',       'Pollo entero fresco, aprox. 1,5 kg',            0,  22000.00, 'Carnes'),
            ('Pimienta Negra',     'Pimienta negra molida, 100 g',                 80,  5500.00,  'Condimentos'),
            ('Mantequilla',        'Mantequilla sin sal, 250 g',                   25,  9800.00,  'Lácteos'),
        ]
        conn.executemany(
            "INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria) VALUES (?, ?, ?, ?, ?)",
            datos
        )

    conn.commit()
    conn.close()
