# models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
import datetime

class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    barcode = Column(String(100), unique=True, nullable=True)
    name = Column(String(120), nullable=False)
    description = Column(String(255))
    cost_price = Column(Float, nullable=False)
    sell_price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)

    movements = relationship('ProductMovement', back_populates='product')

    def __repr__(self):
        return f'<Producto {self.name}>'

class ProductMovement(Base):
    __tablename__ = 'product_movements'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity_change = Column(Integer, nullable=False)
    reason = Column(String(50)) # 'venta', 'compra', 'ajuste'
    timestamp = Column(DateTime, default=datetime.datetime.now)

    product = relationship('Product', back_populates='movements')

    def __repr__(self):
        return f'<Movimiento: {self.product.name} ({self.quantity_change})>'

class Sale(Base):
    __tablename__ = 'sales'
    id = Column(Integer, primary_key=True)
    total_amount = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.now)
    # --- AÑADE ESTA RELACIÓN ---
    items = relationship('SaleItem', back_populates='sale')

# --- AÑADE ESTA NUEVA CLASE COMPLETA ---
class SaleItem(Base):
    __tablename__ = 'sale_items'
    id = Column(Integer, primary_key=True)
    sale_id = Column(Integer, ForeignKey('sales.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    price_at_sale = Column(Float, nullable=False) # Precio al momento de la venta

    sale = relationship('Sale', back_populates='items')
    product = relationship('Product')

    # Aquí se podrían añadir más detalles como el cliente, etc.
# Puedes añadir más modelos aquí para Gastos, Clientes, etc.
# class Gasto(Base): ...
class Expense(Base):
    __tablename__ = 'expenses'
    id = Column(Integer, primary_key=True)
    concept = Column(String(255), nullable=False)
    expense_type = Column(String(50), nullable=False) # 'mercancia' o 'servicio'
    source = Column(String(50), nullable=False) # 'venta_dia' o 'caja_chica'
    amount = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.now)

    def __repr__(self):
        return f'<Gasto: {self.concept} - ${self.amount}>'
# class Cliente(Base): ...