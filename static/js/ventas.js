// static/js/ventas.js
document.addEventListener('DOMContentLoaded', () => {
    // Referencias a elementos del DOM (sin cambios)
    const tabsContainer = document.getElementById('tabs-container');
    const ventaContent = document.getElementById('venta-content');
    const devolucionBtn = document.getElementById('devolucion-mode-btn');
    const MAX_VENTAS = 10;

    // Estado de la aplicación (sin cambios)
    let ventas = {};
    let ventaActiva = 'venta-1';
    let modoDevolucion = false;

    // --- LÓGICA DE MANEJO DE CANTIDADES ---
    
    function agregarProductoAlTicket(producto) {
        const ventaActual = ventas[ventaActiva];
        
        // Buscamos si el producto ya existe en el ticket
        const itemExistente = ventaActual.items.find(item => item.id === producto.id);

        if (itemExistente) {
            // Si existe, solo incrementamos la cantidad
            if (itemExistente.quantity < producto.stock) {
                itemExistente.quantity++;
            } else {
                alert(`Stock máximo alcanzado para ${producto.name}`);
            }
        } else {
            // Si es nuevo, lo agregamos con cantidad 1
            ventaActual.items.push({ ...producto, quantity: 1 });
        }
        recalcularTotal();
        renderizarTicket();
    }
    
    function cambiarCantidad(itemIndex, cambio) {
        const ventaActual = ventas[ventaActiva];
        const item = ventaActual.items[itemIndex];

        if (!item) return;

        const nuevaCantidad = item.quantity + cambio;
        
        if (nuevaCantidad > item.stock) {
             alert(`Stock máximo alcanzado para ${item.name}`);
             return;
        }

        if (nuevaCantidad <= 0) {
            // Si la cantidad llega a 0 o menos, eliminamos el producto del ticket
            ventaActual.items.splice(itemIndex, 1);
        } else {
            item.quantity = nuevaCantidad;
        }
        recalcularTotal();
        renderizarTicket();
    }

    function recalcularTotal() {
        const ventaActual = ventas[ventaActiva];
        ventaActual.total = ventaActual.items.reduce((sum, item) => {
            return sum + (item.sell_price * item.quantity);
        }, 0);
    }

    // --- RENDERIZADO Y EVENTOS (ACTUALIZADOS) ---

    function renderizarTicket() {
        const ventaActual = ventas[ventaActiva];
        const container = document.getElementById(ventaActiva);
        const itemsDiv = container.querySelector('.ticket-items');
        const totalAmountSpan = container.querySelector('.total-amount');
        const cobrarButton = container.querySelector('.cobrar-button');

        itemsDiv.innerHTML = '';
        if (ventaActual.items.length === 0) {
            itemsDiv.innerHTML = '<p class="empty-ticket">Agregue productos para iniciar la venta</p>';
        } else {
            ventaActual.items.forEach((item, index) => {
                const itemEl = document.createElement('div');
                itemEl.className = 'ticket-item';
                itemEl.innerHTML = `
                    <div class="item-info">
                        <span class="item-name">${item.name}</span>
                        <span class="item-price">$${item.sell_price.toFixed(2)} c/u</span>
                    </div>
                    <div class="item-controls">
                        <button class="quantity-btn" data-index="${index}" data-action="decrease">-</button>
                        <span class="item-quantity">${item.quantity}</span>
                        <button class="quantity-btn" data-index="${index}" data-action="increase">+</button>
                        <button class="delete-item-btn" data-index="${index}">X</button>
                    </div>
                `;
                itemsDiv.appendChild(itemEl);
            });
        }

        totalAmountSpan.textContent = `$${ventaActual.total.toFixed(2)}`;
        totalAmountSpan.style.color = ventaActual.total < 0 ? '#e74c3c' : '#5cb85c';
        cobrarButton.disabled = ventaActual.items.length === 0;
    }
    
    function handleTicketItemClick(e) {
        const target = e.target;
        const index = parseInt(target.dataset.index, 10);

        if (target.classList.contains('delete-item-btn')) {
            ventas[ventaActiva].items.splice(index, 1);
            recalcularTotal();
            renderizarTicket();
        } else if (target.classList.contains('quantity-btn')) {
            const action = target.dataset.action;
            if (action === 'increase') {
                cambiarCantidad(index, 1);
            } else if (action === 'decrease') {
                cambiarCantidad(index, -1);
            }
        }
    }
    
    // --- BÚSQUEDA Y FINALIZACIÓN (ACTUALIZADOS) ---

    async function buscarYAgregarProducto(query) {
        if (!query || modoDevolucion) { // Desactivamos la búsqueda en modo devolución para simplificar
            if(modoDevolucion) alert("La devolución se maneja por separado. Agregue el producto primero y luego cambie la cantidad a negativo si es necesario.");
            return;
        };

        try {
            const response = await fetch(`/api/buscar_producto?query=${encodeURIComponent(query)}`);
            const data = await response.json();

            if (data.success) {
                if (data.product.stock < 1) {
                    alert(`¡Sin stock! No quedan unidades de ${data.product.name}.`);
                    return;
                }
                agregarProductoAlTicket(data.product);
            } else {
                alert('Producto no encontrado.');
            }
        } catch (error) {
            console.error('Error al buscar producto:', error);
            alert('Error de conexión al buscar el producto.');
        }
    }
    
    async function finalizarVenta() {
        const ventaActual = ventas[ventaActiva];
        if (ventaActual.items.length === 0) return;
    
        try {
            const response = await fetch('/api/finalizar_venta', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ items: ventaActual.items }),
            });
            const data = await response.json();
    
            if (response.ok && data.success) {
                ventas[ventaActiva] = { items: [], total: 0 };
                window.location.href = `/ticket/${data.sale_id}`;
            } else {
                alert(`Error al cobrar: ${data.message}`);
            }
        } catch (error) {
            console.error('Error al finalizar la venta:', error);
            alert('Error de conexión al finalizar la venta.');
        }
    }

    // --- INICIALIZACIÓN (ACTUALIZADA) ---

    function init() {
        for (let i = 1; i <= MAX_VENTAS; i++) {
            const idVenta = `venta-${i}`;
            ventas[idVenta] = { items: [], total: 0 };
            
            const tab = document.createElement('button');
            tab.className = 'tab-button';
            tab.textContent = `Venta ${i}`;
            tab.dataset.target = idVenta;
            tabsContainer.appendChild(tab);

            const contenido = document.createElement('div');
            contenido.id = idVenta;
            contenido.className = 'venta-container';
            contenido.innerHTML = `
                <div class="product-search">
                    <input type="text" class="search-input" placeholder="Escanear código o buscar por nombre...">
                    <button class="add-button">Agregar</button>
                </div>
                <div class="ticket-items"></div>
                <div class="ticket-total">
                    <span class="total-label">TOTAL:</span>
                    <span class="total-amount">$0.00</span>
                </div>
                <button class="cobrar-button" disabled>COBRAR</button>
            `;
            ventaContent.appendChild(contenido);
        }
        
        activarVenta(ventaActiva);

        tabsContainer.addEventListener('click', handleTabClick);
        ventaContent.addEventListener('click', handleVentaButtonClick);
        ventaContent.addEventListener('keydown', handleSearchEnter);
        ventaContent.addEventListener('click', handleTicketItemClick); // Un solo listener para los items
        
        // Listener del modo devolución (sin cambios)
        devolucionBtn.addEventListener('click', () => {
            modoDevolucion = !modoDevolucion;
            devolucionBtn.classList.toggle('active', modoDevolucion);
            devolucionBtn.textContent = modoDevolucion ? 'Modo Devolución ACTIVADO' : 'Activar Modo Devolución';
        });
    }

    // El resto de funciones (handleTabClick, handleVentaButtonClick, etc.) se mantienen como en el JS que te di, pero las incluyo aquí para que sea un reemplazo completo.
    function handleTabClick(e) { if (e.target.classList.contains('tab-button')) activarVenta(e.target.dataset.target); }
    function handleVentaButtonClick(e) {
        if (e.target.classList.contains('add-button')) {
            const searchInput = e.target.previousElementSibling;
            buscarYAgregarProducto(searchInput.value);
            searchInput.value = '';
            searchInput.focus();
        }
        if (e.target.classList.contains('cobrar-button')) {
            finalizarVenta();
        }
    }
    function handleSearchEnter(e) {
        if (e.key === 'Enter' && e.target.classList.contains('search-input')) {
            buscarYAgregarProducto(e.target.value);
            e.target.value = '';
        }
    }
    function activarVenta(idVenta) {
        ventaActiva = idVenta;
        document.querySelectorAll('.tab-button').forEach(tab => tab.classList.toggle('active', tab.dataset.target === idVenta));
        document.querySelectorAll('.venta-container').forEach(container => container.style.display = container.id === idVenta ? 'flex' : 'none');
        renderizarTicket();
    }
    
    init();
});