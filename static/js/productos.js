/* ══════════════════════════════════════════
   GastroInvent — CRUD Productos
   ══════════════════════════════════════════ */

const API = '/api/productos';

// Bootstrap modal instances
const modalProd = new bootstrap.Modal(document.getElementById('modalProducto'));
const modalDel  = new bootstrap.Modal(document.getElementById('modalEliminar'));

let todos = [];          // caché local de productos
let pendingDeleteId = null;


// ─────────────────── FETCH: listar ───────────────────

async function cargarProductos(q = '') {
  const url = q ? `${API}?q=${encodeURIComponent(q)}` : API;
  try {
    const res  = await fetch(url);
    todos = await res.json();
    renderTabla(todos);
  } catch {
    showToast('Error al cargar los productos.', 'error');
  }
}

function renderTabla(lista) {
  const tbody = document.getElementById('tbodyProductos');
  document.getElementById('counter').textContent =
    lista.length === 0 ? '' : `${lista.length} producto${lista.length !== 1 ? 's' : ''} encontrado${lista.length !== 1 ? 's' : ''}`;

  if (lista.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="7" class="text-center py-5 text-muted">
          <i class="bi bi-inbox fs-2 d-block mb-2"></i>
          No se encontraron productos.
        </td>
      </tr>`;
    return;
  }

  tbody.innerHTML = lista.map(p => {
    const stockBadge = p.cantidad === 0
      ? `<span class="badge bg-danger">Sin stock</span>`
      : p.cantidad <= 5
        ? `<span class="badge bg-warning text-dark">${p.cantidad}</span>`
        : `<span class="badge bg-success">${p.cantidad}</span>`;

    const precioFmt = parseFloat(p.precio).toLocaleString('es-CO', {
      minimumFractionDigits: 2, maximumFractionDigits: 2
    });

    const rowClass = p.cantidad === 0 ? ' class="no-stock"' : '';

    return `
      <tr${rowClass} data-id="${p.id}">
        <td><span class="badge bg-secondary">#${p.id}</span></td>
        <td><strong>${esc(p.nombre)}</strong></td>
        <td class="text-muted small">${esc(p.descripcion) || '—'}</td>
        <td>${p.categoria ? `<span class="badge bg-light text-dark border">${esc(p.categoria)}</span>` : '<span class="text-muted">—</span>'}</td>
        <td class="text-center">${stockBadge}</td>
        <td class="text-end fw-semibold">$ ${precioFmt}</td>
        <td class="text-center">
          <button class="btn-action btn-edit me-1"   onclick="abrirEditar(${p.id})"   title="Editar">
            <i class="bi bi-pencil-fill"></i>
          </button>
          <button class="btn-action btn-delete"      onclick="abrirEliminar(${p.id}, '${esc(p.nombre)}')" title="Eliminar">
            <i class="bi bi-trash3-fill"></i>
          </button>
        </td>
      </tr>`;
  }).join('');
}


// ─────────────────── CREAR ───────────────────

document.getElementById('btnNuevo').addEventListener('click', () => {
  limpiarModal();
  document.getElementById('modalTitulo').textContent = 'Nuevo producto';
  modalProd.show();
  document.getElementById('prodNombre').focus();
});


// ─────────────────── EDITAR ───────────────────

async function abrirEditar(id) {
  limpiarModal();
  document.getElementById('modalTitulo').textContent = 'Editar producto';
  try {
    const res = await fetch(`${API}/${id}`);
    if (!res.ok) throw new Error();
    const p = await res.json();
    document.getElementById('prodId').value          = p.id;
    document.getElementById('prodNombre').value      = p.nombre;
    document.getElementById('prodDescripcion').value = p.descripcion;
    document.getElementById('prodCantidad').value    = p.cantidad;
    document.getElementById('prodPrecio').value      = p.precio;
    document.getElementById('prodCategoria').value   = p.categoria;
    modalProd.show();
    document.getElementById('prodNombre').focus();
  } catch {
    showToast('No se pudo cargar el producto.', 'error');
  }
}


// ─────────────────── GUARDAR (crear / actualizar) ───────────────────

document.getElementById('btnGuardar').addEventListener('click', async () => {
  ocultarErrores();

  const id    = document.getElementById('prodId').value;
  const body  = {
    nombre:      document.getElementById('prodNombre').value.trim(),
    descripcion: document.getElementById('prodDescripcion').value.trim(),
    cantidad:    document.getElementById('prodCantidad').value,
    precio:      document.getElementById('prodPrecio').value,
    categoria:   document.getElementById('prodCategoria').value.trim(),
  };

  const url    = id ? `${API}/${id}` : API;
  const method = id ? 'PUT' : 'POST';

  try {
    const res  = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    const data = await res.json();

    if (!res.ok) {
      mostrarErrores(data.errores || [data.error || 'Error desconocido']);
      return;
    }

    modalProd.hide();
    await cargarProductos(document.getElementById('searchInput').value);
    showToast(id ? 'Producto actualizado correctamente.' : 'Producto creado correctamente.', 'success');
  } catch {
    showToast('Error al guardar. Intenta de nuevo.', 'error');
  }
});

// Enter en campos del modal dispara guardar
['prodNombre','prodDescripcion','prodCantidad','prodPrecio','prodCategoria'].forEach(id => {
  document.getElementById(id).addEventListener('keydown', e => {
    if (e.key === 'Enter') document.getElementById('btnGuardar').click();
  });
});


// ─────────────────── ELIMINAR ───────────────────

function abrirEliminar(id, nombre) {
  pendingDeleteId = id;
  document.getElementById('deleteNombre').textContent = nombre;
  modalDel.show();
}

document.getElementById('btnConfirmarEliminar').addEventListener('click', async () => {
  if (!pendingDeleteId) return;
  try {
    const res = await fetch(`${API}/${pendingDeleteId}`, { method: 'DELETE' });
    if (!res.ok) throw new Error();
    modalDel.hide();
    await cargarProductos(document.getElementById('searchInput').value);
    showToast('Producto eliminado.', 'success');
  } catch {
    showToast('Error al eliminar el producto.', 'error');
  } finally {
    pendingDeleteId = null;
  }
});


// ─────────────────── BÚSQUEDA ───────────────────

let debounceTimer;
document.getElementById('searchInput').addEventListener('input', e => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => cargarProductos(e.target.value.trim()), 300);
});

document.getElementById('btnClearSearch').addEventListener('click', () => {
  document.getElementById('searchInput').value = '';
  cargarProductos();
});


// ─────────────────── HELPERS ───────────────────

function limpiarModal() {
  ['prodId','prodNombre','prodDescripcion','prodCantidad','prodPrecio','prodCategoria']
    .forEach(id => { document.getElementById(id).value = ''; });
  ocultarErrores();
}

function mostrarErrores(lista) {
  const el = document.getElementById('formErrores');
  el.innerHTML = lista.map(e => `<div>• ${e}</div>`).join('');
  el.classList.remove('d-none');
}

function ocultarErrores() {
  const el = document.getElementById('formErrores');
  el.innerHTML = '';
  el.classList.add('d-none');
}

function esc(str) {
  return String(str || '')
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
    .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}


// ─────────────────── INICIO ───────────────────

cargarProductos();
