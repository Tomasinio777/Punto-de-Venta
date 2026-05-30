// static/js/pedido.js
document.addEventListener('DOMContentLoaded', () => {

    // --- LÓGICA PARA AGREGAR PRODUCTOS MANUALMENTE ---
    const btnAgregar = document.getElementById('btn-agregar-producto');
    const selectProductos = document.getElementById('select-productos');
    const cuerpoTabla = document.getElementById('cuerpo-tabla-pedido');

    btnAgregar.addEventListener('click', () => {
        const selectedOption = selectProductos.options[selectProductos.selectedIndex];
        if (!selectedOption.value) return;

        const productoId = selectedOption.value;
        const productoNombre = selectedOption.dataset.nombre;

        // Evitar agregar duplicados
        if (document.querySelector(`tr[data-id="${productoId}"]`)) {
            alert('Este producto ya está en la lista.');
            return;
        }

        const newRow = document.createElement('tr');
        newRow.dataset.id = productoId;
        newRow.innerHTML = `
            <td>${productoNombre}</td>
            <td>N/A</td>
            <td>N/A</td>
            <td><input type="number" value="1" min="0" class="form-control input-cantidad"></td>
            <td><button class="btn btn-danger btn-sm" onclick="this.closest('tr').remove()">X</button></td>
        `;
        cuerpoTabla.appendChild(newRow);
        selectProductos.selectedIndex = 0; // Reset dropdown
    });


    // --- LÓGICA PARA LOS BOTONES DE ACCIÓN ---
    
    function generarTextoPedido() {
        let texto = "Solicitud de Pedido - Tu Super UMAEE\n";
        texto += "=====================================\n\n";
        let tieneItems = false;

        const filas = document.querySelectorAll('#cuerpo-tabla-pedido tr');
        filas.forEach(fila => {
            const cantidadInput = fila.querySelector('.input-cantidad');
            const cantidad = parseInt(cantidadInput.value, 10);
            if (cantidad > 0) {
                const nombre = fila.cells[0].textContent;
                texto += `- ${nombre}: ${cantidad} pz\n`;
                tieneItems = true;
            }
        });

        if (!tieneItems) {
            alert('El pedido está vacío. Agrega una cantidad mayor a 0 a al menos un producto.');
            return null;
        }
        
        texto += "\nGracias.";
        return texto;
    }

    // Botón Imprimir
    document.getElementById('btn-imprimir').addEventListener('click', () => {
        if (generarTextoPedido()) { // Solo para validar que no esté vacío
            window.print();
        }
    });

    // Botón Email
    document.getElementById('btn-email').addEventListener('click', () => {
        const textoPedido = generarTextoPedido();
        if (!textoPedido) return;

        const emailProveedor = prompt("Ingresa el email del proveedor:", "");
        if (emailProveedor) {
            const subject = "Solicitud de Pedido - Tu Super UMAEE";
            const mailtoLink = `mailto:${emailProveedor}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(textoPedido)}`;
            window.location.href = mailtoLink;
        }
    });

    // Botón WhatsApp
    document.getElementById('btn-whatsapp').addEventListener('click', () => {
        const textoPedido = generarTextoPedido();
        if (!textoPedido) return;

        const telProveedor = prompt("Ingresa el número de WhatsApp del proveedor (ej: 521XXXXXXXXXX):", "521");
        if (telProveedor) {
            const whatsappLink = `https://wa.me/${telProveedor}?text=${encodeURIComponent(textoPedido)}`;
            window.open(whatsappLink, '_blank');
        }
    });
});