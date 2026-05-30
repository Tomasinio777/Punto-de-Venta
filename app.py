# app.py
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from database import db_session, init_db
from models import Product, ProductMovement, Sale, SaleItem
from sqlalchemy import func
from datetime import datetime, timedelta
from sqlalchemy.orm import joinedload

app = Flask(__name__)
app.secret_key = 'tu_llave_secreta_aqui' # Necesario para los mensajes flash

# Asegurarse de que la sesión de la base de datos se cierre después de cada solicitud
@app.teardown_appcontext
def shutdown_session(exception=None):
    db_session.remove()

# Comando para inicializar la base de datos desde la línea de comandos
@app.cli.command('initdb')
def initdb_command():
    """Inicializa la base de datos."""
    init_db()
    print('Base de datos inicializada.')

# --- RUTAS PRINCIPALES DEL MENÚ ---

@app.route('/')
def index():
    return render_template('index.html')

# --- RUTAS DE PRODUCTOS ---

@app.route('/productos')
def productos():
    """Muestra el menú de opciones de productos."""
    return render_template('productos.html')

@app.route('/productos/gestionar')
def gestionar_productos():
    """Muestra la lista de productos para modificar o eliminar."""
    todos_los_productos = Product.query.order_by(Product.name).all()
    return render_template('gestionar_productos.html', products=todos_los_productos)

@app.route('/productos/agregar', methods=['GET', 'POST'])
def agregar_producto():
    """Muestra el formulario para agregar un nuevo producto."""
    if request.method == 'POST':
        barcode = request.form['barcode']
        name = request.form['name']
        cost_price = float(request.form['cost_price'])
        sell_price = float(request.form['sell_price'])
        # --- CAMBIO AQUÍ: Obtenemos la cantidad inicial ---
        initial_stock = int(request.form['cantidad'])

        nuevo_producto = Product(
            barcode=barcode,
            name=name,
            description=name,
            cost_price=cost_price,
            sell_price=sell_price,
            # --- CAMBIO AQUÍ: Asignamos la cantidad inicial ---
            stock=initial_stock
        )
        db_session.add(nuevo_producto)
        
        # --- CAMBIO AQUÍ: Registramos el movimiento si el stock inicial es mayor a cero ---
        if initial_stock > 0:
            movimiento = ProductMovement(
                product=nuevo_producto, 
                quantity_change=initial_stock, 
                reason='stock_inicial'
            )
            db_session.add(movimiento)

        db_session.commit()
        flash(f'Producto "{name}" agregado con {initial_stock} unidades en stock.', 'success')
        return redirect(url_for('gestionar_productos'))

    return render_template('agregar_producto.html')


@app.route('/productos/editar/<int:id>', methods=['GET', 'POST'])
def editar_producto(id):
    """Muestra el formulario para editar un producto existente."""
    producto = db_session.get(Product, id)
    if producto is None:
        abort(404) 

    if request.method == 'POST':
        # --- LÓGICA DE ACTUALIZACIÓN DE STOCK MEJORADA ---
        
        # Guardamos el stock anterior antes de cualquier cambio
        stock_anterior = producto.stock
        
        # Obtenemos el nuevo valor del formulario
        nuevo_stock = int(request.form['cantidad'])
        
        # Calculamos la diferencia
        cambio_en_stock = nuevo_stock - stock_anterior

        # Actualizamos todos los campos del producto
        producto.description = request.form['description']
        producto.cost_price = float(request.form['cost_price'])
        producto.sell_price = float(request.form['sell_price'])
        producto.stock = nuevo_stock # Asignamos el nuevo total de stock
        
        # Si hubo un cambio en la cantidad, lo registramos como un movimiento
        if cambio_en_stock != 0:
            movimiento = ProductMovement(
                product=producto,
                quantity_change=cambio_en_stock,
                reason='ajuste_manual'
            )
            db_session.add(movimiento)
        # --- FIN DE LA LÓGICA DE STOCK ---
        
        db_session.commit()
        flash(f'Producto "{producto.name}" actualizado exitosamente.', 'info')
        return redirect(url_for('gestionar_productos'))
        
    return render_template('editar_producto.html', product=producto)

@app.route('/productos/eliminar/<int:id>', methods=['POST'])
def eliminar_producto(id):
    """Elimina un producto de la base de datos."""
    # --- CAMBIO AQUÍ ---
    producto = db_session.get(Product, id)
    if producto is None:
        abort(404)
    # --- FIN DEL CAMBIO ---

    nombre_producto = producto.name

    db_session.delete(producto)
    db_session.commit()
    flash(f'Producto "{nombre_producto}" ha sido eliminado.', 'danger')
    return redirect(url_for('gestionar_productos'))


# --- RUTAS DE INFORMES ---

@app.route('/informes')
def informes():
    return render_template('informes.html')

@app.route('/informes/inventario')
def reporte_inventario():
    productos = Product.query.order_by(Product.name).all()
    return render_template('reporte_inventario.html', products=productos)

@app.route('/informes/movimientos')
def historial_movimientos():
    movimientos = ProductMovement.query.order_by(ProductMovement.timestamp.desc()).all()
    return render_template('historial_movimientos.html', movements=movimientos)

@app.route('/informes/ventas')
def reporte_ventas():
    # Obtenemos los parámetros de la URL
    report_type = request.args.get('report_type', 'mensual')
    
    # Preparamos la consulta base
    query = db_session.query(Sale).options(joinedload(Sale.items).joinedload(SaleItem.product))
    
    titulo_reporte = "Ventas"
    now = datetime.now()

    # --- CORRECCIÓN AQUÍ: Definimos y convertimos los valores a integers de forma segura ---
    # Obtenemos los valores como texto, con los valores actuales como defecto
    year_str = request.args.get('year', str(now.year))
    month_str = request.args.get('month', str(now.month))
    week_str = request.args.get('week', f"{now.year}-W{now.isocalendar()[1]:02d}")

    # Convertimos a integer para usarlos en la lógica
    year = int(year_str)
    
    # Filtramos la consulta según el tipo de reporte seleccionado
    if report_type == 'anual':
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31, 23, 59, 59)
        query = query.filter(Sale.timestamp.between(start_date, end_date))
        titulo_reporte = f"Ventas del Año {year}"
        # Para el template
        current_month = None
        current_week = None

    elif report_type == 'semanal':
        try:
            start_date = datetime.strptime(week_str + '-1', "%Y-W%W-%w")
            end_date = start_date + timedelta(days=6, hours=23, minutes=59, seconds=59)
            query = query.filter(Sale.timestamp.between(start_date, end_date))
            titulo_reporte = f"Ventas de la Semana {week_str.split('-W')[-1]} del {start_date.year}"
        except ValueError:
            # En caso de que el formato de semana sea inválido
            query = query.filter(Sale.id == -1) # No mostrar nada
            titulo_reporte = "Formato de semana inválido"
        # Para el template
        current_month = None
        current_week = week_str

    else: # Por defecto, el reporte es 'mensual'
        month = int(month_str)
        start_date = datetime(year, month, 1)
        next_month_start = (start_date.replace(day=28) + timedelta(days=4))
        end_date = next_month_start - timedelta(days=next_month_start.day)
        end_date = end_date.replace(hour=23, minute=59, second=59)
        
        query = query.filter(Sale.timestamp.between(start_date, end_date))
        titulo_reporte = f"Ventas de {start_date.strftime('%B')} del {year}"
        # Para el template
        current_month = month
        current_week = None

    # Ejecutamos la consulta
    ventas_periodo = query.order_by(Sale.timestamp.desc()).all()
    
    # Calculamos el total
    total_periodo = sum(venta.total_amount for venta in ventas_periodo)
    
    return render_template(
        'reporte_ventas.html',
        sales=ventas_periodo,
        total=total_periodo,
        titulo=titulo_reporte,
        # Pasamos los valores actuales para rellenar el formulario
        current_report_type=report_type,
        current_year=year,
        current_month=current_month,
        current_week=current_week if current_week else f"{now.year}-W{now.isocalendar()[1]:02d}"
    )

# --- OTRAS RUTAS (plantillas para expandir) ---
@app.route('/nueva_venta')
def nueva_venta():
    """Renderiza la página principal de ventas con su interfaz de pestañas."""
    return render_template('nueva_venta.html')

@app.route('/ticket/<int:sale_id>')
def ver_ticket(sale_id):
    """Muestra el ticket virtual de una venta completada."""
    venta = db_session.get(Sale, sale_id)
    if not venta:
        abort(404)
    return render_template('ticket.html', sale=venta)

# --- API ENDPOINTS (para ser llamados por JavaScript) ---

@app.route('/api/buscar_producto', methods=['GET'])
def api_buscar_producto():
    query = request.args.get('query', '')
    if not query:
        return {'success': False, 'message': 'Query vacío'}

    # Busca por código de barras primero
    producto = Product.query.filter_by(barcode=query).first()
    # Si no encuentra, busca por nombre
    if not producto:
        producto = Product.query.filter(Product.name.ilike(f'%{query}%')).first()

    if producto:
        return {
            'success': True,
            'product': {
                'id': producto.id,
                'name': producto.name,
                'sell_price': producto.sell_price,
                'stock': producto.stock
            }
        }
    else:
        return {'success': False, 'message': 'Producto no encontrado'}

@app.route('/api/finalizar_venta', methods=['POST'])
def api_finalizar_venta():
    data = request.get_json()
    items_en_ticket = data.get('items')

    if not items_en_ticket:
        return {'success': False, 'message': 'El ticket está vacío'}, 400

    # --- PASO 1: VERIFICAR STOCK (Sin cambios) ---
    try:
        for item in items_en_ticket:
            producto = db_session.get(Product, item['id'])
            if not producto:
                return {'success': False, 'message': f"Producto con ID {item['id']} no encontrado."}, 404
            
            if item['quantity'] > 0 and producto.stock < item['quantity']:
                return {'success': False, 'message': f"Stock insuficiente para {producto.name}. Se requieren {item['quantity']}, disponibles: {producto.stock}"}, 400
    except Exception as e:
        return {'success': False, 'message': f"Error en la validación: {str(e)}"}, 500

    # --- PASO 2: PROCESAR LA VENTA (Con la corrección) ---
    try:
        total_venta = 0
        for item in items_en_ticket:
             producto = db_session.get(Product, item['id'])
             total_venta += producto.sell_price * item['quantity']

        # Crear la venta
        nueva_venta = Sale(total_amount=total_venta)
        db_session.add(nueva_venta)
        
        # --- LÍNEA DE CORRECCIÓN AÑADIDA ---
        # Forzamos a la sesión a enviar los datos a la DB para obtener el ID de nueva_venta
        db_session.flush() 
        
        # Ahora, nueva_venta.id ya tiene un valor y podemos usarlo de forma segura
        for item in items_en_ticket:
            producto = db_session.get(Product, item['id'])
            
            producto.stock -= item['quantity']
            
            movimiento = ProductMovement(
                product=producto, 
                quantity_change=-item['quantity'],
                # Ahora esto funciona porque nueva_venta.id no es nulo
                reason=f'Venta #{nueva_venta.id}' 
            )
            db_session.add(movimiento)
            
            item_de_venta = SaleItem(
                # Y esto también funciona
                sale=nueva_venta, 
                product=producto, 
                quantity=item['quantity'],
                price_at_sale=producto.sell_price
            )
            db_session.add(item_de_venta)

        db_session.commit()
        return {'success': True, 'sale_id': nueva_venta.id}

    except Exception as e:
        db_session.rollback()
        # Esto imprimirá el error real en tu consola de terminal para futura depuración
        print(f"ERROR DETALLADO al finalizar venta: {e}") 
        return {'success': False, 'message': 'Ocurrió un error interno al procesar la venta.'}, 500

@app.route('/nuevo_pedido')
def nuevo_pedido():
    """
    Genera un pedido sugerido basado en stock bajo y ventas recientes.
    """
    limite_stock = 2
    dias_a_revisar = 30
    fecha_limite = datetime.now() - timedelta(days=dias_a_revisar)

    # 1. Encontrar productos con stock bajo o nulo
    productos_stock_bajo = Product.query.filter(Product.stock <= limite_stock).all()
    
    pedido_sugerido = []
    ids_sugeridos = set()

    for producto in productos_stock_bajo:
        # 2. Calcular las ventas del producto en los últimos 30 días
        ventas_recientes = db_session.query(
            func.sum(SaleItem.quantity)
        ).filter(
            SaleItem.product_id == producto.id,
            SaleItem.sale.has(Sale.timestamp >= fecha_limite)
        ).scalar() or 0

        # 3. Lógica para sugerir cantidad
        # Sugerimos pedir lo vendido en el último mes + un extra de seguridad (el límite de stock)
        # menos lo que ya hay. Si el resultado es negativo, no sugerimos nada.
        cantidad_sugerida = (ventas_recientes + limite_stock) - producto.stock
        if cantidad_sugerida < 0:
            cantidad_sugerida = 0

        pedido_sugerido.append({
            'producto': producto,
            'ventas_30d': ventas_recientes,
            'cantidad_sugerida': cantidad_sugerida
        })
        ids_sugeridos.add(producto.id)
    
    # 4. Obtener todos los demás productos para poder añadirlos manualmente
    todos_los_productos = Product.query.order_by(Product.name).all()

    return render_template(
        'nuevo_pedido.html', 
        sugerencias=pedido_sugerido,
        todos_los_productos=todos_los_productos,
        ids_sugeridos=ids_sugeridos # Para no mostrarlos en el dropdown
    )

@app.route('/gastos')
def gastos():
    return "Página de Gastos (en construcción)"

@app.route('/clientes')
def clientes():
    return "Página de Clientes (en construcción)"

@app.route('/corte_caja')
def corte_caja():
    # Definir el rango del día de hoy (sin cambios)
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999)

    # --- NUEVA LÓGICA PARA OBTENER PRODUCTOS DETALLADOS ---
    # Se agrupan todos los items vendidos por producto y se suma la cantidad
    productos_vendidos = db_session.query(
        Product.name,
        func.sum(SaleItem.quantity).label('total_quantity'),
        func.sum(SaleItem.price_at_sale * SaleItem.quantity).label('subtotal')
    ).join(SaleItem.product).join(SaleItem.sale).filter(
        Sale.timestamp.between(today_start, today_end)
    ).group_by(Product.name).order_by(Product.name).all()

    # Los cálculos de totales ahora se pueden hacer desde la consulta anterior para más eficiencia
    total_articulos_dia = sum(p.total_quantity for p in productos_vendidos)
    total_ventas_dia = sum(p.subtotal for p in productos_vendidos)

    return render_template(
        'corte_caja.html',
        productos_vendidos=productos_vendidos, # La nueva lista detallada
        total_ventas=total_ventas_dia,
        total_articulos=total_articulos_dia,
        fecha=datetime.now()
    )

