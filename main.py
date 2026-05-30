# main.py
from app import app

if __name__ == '__main__':
    # debug=True permite ver los errores en el navegador y recarga automáticamente
    # En un entorno de producción, esto debería ser False
    app.run(host='0.0.0.0', port=5000, debug=True)