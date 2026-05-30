from flask import Flask, jsonify, request, render_template
from database import init_db, get_db_connection

app = Flask(__name__)
init_db()


# ─────────────────── PÁGINAS ───────────────────

@app.route('/')
def dashboard():
    return render_template('index.html')


@app.route('/productos')
def productos():
    return render_template('productos.html')


# ─────────────────── API: PRODUCTOS ───────────────────

@app.route('/api/productos', methods=['GET'])
def listar_productos():
    q = request.args.get('q', '').strip()
    conn = get_db_connection()
    if q:
        rows = conn.execute(
            "SELECT * FROM productos WHERE nombre LIKE ? OR CAST(id AS TEXT) = ? ORDER BY fecha_creacion DESC",
            (f'%{q}%', q)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM productos ORDER BY fecha_creacion DESC"
        ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/productos/<int:pid>', methods=['GET'])
def obtener_producto(pid):
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM productos WHERE id = ?", (pid,)).fetchone()
    conn.close()
    if row is None:
        return jsonify({'error': 'Producto no encontrado'}), 404
    return jsonify(dict(row))


@app.route('/api/productos', methods=['POST'])
def crear_producto():
    data = request.get_json(silent=True) or {}
    errores = _validar(data)
    if errores:
        return jsonify({'errores': errores}), 400

    conn = get_db_connection()
    cur = conn.execute(
        "INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria) VALUES (?, ?, ?, ?, ?)",
        (_s(data, 'nombre'), _s(data, 'descripcion'), int(data['cantidad']),
         float(data['precio']), _s(data, 'categoria'))
    )
    conn.commit()
    nuevo = dict(conn.execute("SELECT * FROM productos WHERE id = ?", (cur.lastrowid,)).fetchone())
    conn.close()
    return jsonify(nuevo), 201


@app.route('/api/productos/<int:pid>', methods=['PUT'])
def actualizar_producto(pid):
    conn = get_db_connection()
    if conn.execute("SELECT id FROM productos WHERE id = ?", (pid,)).fetchone() is None:
        conn.close()
        return jsonify({'error': 'Producto no encontrado'}), 404

    data = request.get_json(silent=True) or {}
    errores = _validar(data)
    if errores:
        conn.close()
        return jsonify({'errores': errores}), 400

    conn.execute(
        "UPDATE productos SET nombre=?, descripcion=?, cantidad=?, precio=?, categoria=? WHERE id=?",
        (_s(data, 'nombre'), _s(data, 'descripcion'), int(data['cantidad']),
         float(data['precio']), _s(data, 'categoria'), pid)
    )
    conn.commit()
    actualizado = dict(conn.execute("SELECT * FROM productos WHERE id = ?", (pid,)).fetchone())
    conn.close()
    return jsonify(actualizado)


@app.route('/api/productos/<int:pid>', methods=['DELETE'])
def eliminar_producto(pid):
    conn = get_db_connection()
    if conn.execute("SELECT id FROM productos WHERE id = ?", (pid,)).fetchone() is None:
        conn.close()
        return jsonify({'error': 'Producto no encontrado'}), 404
    conn.execute("DELETE FROM productos WHERE id = ?", (pid,))
    conn.commit()
    conn.close()
    return jsonify({'mensaje': 'Producto eliminado exitosamente'})


# ─────────────────── API: DASHBOARD ───────────────────

@app.route('/api/dashboard/stats', methods=['GET'])
def stats():
    conn = get_db_connection()
    total      = conn.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
    valor      = conn.execute("SELECT COALESCE(SUM(cantidad * precio), 0) FROM productos").fetchone()[0]
    stock_bajo = conn.execute("SELECT COUNT(*) FROM productos WHERE cantidad > 0 AND cantidad <= 5").fetchone()[0]
    sin_stock  = conn.execute("SELECT COUNT(*) FROM productos WHERE cantidad = 0").fetchone()[0]
    cats       = conn.execute("SELECT COUNT(DISTINCT categoria) FROM productos WHERE categoria != ''").fetchone()[0]
    recientes  = [dict(r) for r in conn.execute(
        "SELECT * FROM productos ORDER BY fecha_creacion DESC LIMIT 5").fetchall()]
    alertas    = [dict(r) for r in conn.execute(
        "SELECT * FROM productos WHERE cantidad <= 5 ORDER BY cantidad ASC LIMIT 5").fetchall()]
    conn.close()
    return jsonify({
        'total_productos': total,
        'valor_total':     round(float(valor), 2),
        'stock_bajo':      stock_bajo,
        'sin_stock':       sin_stock,
        'categorias':      cats,
        'recientes':       recientes,
        'alertas':         alertas,
    })


# ─────────────────── HELPERS ───────────────────

def _s(data, key):
    return str(data.get(key, '')).strip()


def _validar(data):
    errores = []
    if not _s(data, 'nombre'):
        errores.append('El nombre es obligatorio.')
    try:
        if int(data.get('cantidad', -1)) < 0:
            errores.append('La cantidad debe ser 0 o mayor.')
    except (TypeError, ValueError):
        errores.append('La cantidad debe ser un número entero.')
    try:
        if float(data.get('precio', -1)) < 0:
            errores.append('El precio debe ser 0 o mayor.')
    except (TypeError, ValueError):
        errores.append('El precio debe ser un número.')
    return errores


# ─────────────────── INICIO ───────────────────

if __name__ == '__main__':
    print()
    print('=' * 52)
    print('   GastroInvent  -  Sistema de Inventario')
    print('=' * 52)
    print('   Abre tu navegador en: http://localhost:5000')
    print('   Presiona CTRL+C para detener el servidor')
    print('=' * 52)
    print()
    app.run(debug=True, host='0.0.0.0', port=5000)
