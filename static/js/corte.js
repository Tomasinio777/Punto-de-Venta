// static/js/corte.js
document.addEventListener('DOMContentLoaded', () => {

    function generarTextoReporte() {
        // Extraemos los datos directamente del HTML del reporte
        const totalArticulos = document.querySelector('.summary-item:nth-child(1) strong').textContent.trim();
        const totalVentas = document.querySelector('.summary-item:nth-child(2) strong').textContent.trim();
        const fecha = document.querySelector('.ticket-header p').textContent.trim();

        let texto = "Resumen de Corte de Caja - Tu Super UMAEE\n";
        texto += "========================================\n\n";
        texto += `${fecha}\n\n`;
        texto += `Total de Artículos Vendidos: ${totalArticulos}\n`;
        texto += `Importe Total de Venta: ${totalVentas}\n\n`;
        texto += "Este es un resumen automático del sistema.";

        return texto;
    }

    // Botón Imprimir
    const btnImprimir = document.getElementById('btn-imprimir-corte');
    if (btnImprimir) {
        btnImprimir.addEventListener('click', () => {
            window.print();
        });
    }

    // Botón Email
    const btnEmail = document.getElementById('btn-email-corte');
    if (btnEmail) {
        btnEmail.addEventListener('click', () => {
            const textoReporte = generarTextoReporte();
            const emailDestino = prompt("Ingresa el email para enviar el reporte:", "");
            if (emailDestino) {
                const subject = `Corte de Caja - Tu Super UMAEE - ${new Date().toLocaleDateString()}`;
                const mailtoLink = `mailto:${emailDestino}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(textoReporte)}`;
                window.location.href = mailtoLink;
            }
        });
    }
});