"""Persistencia compartida. Cantidades en milésimas y dinero en centavos."""
import os, sqlite3, hashlib, secrets
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.environ.get('INVENTARIO_DB', str(ROOT / 'data' / 'inventario.sqlite3')))
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db
def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + ':' + hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 200000).hex()
def verify_password(password, encoded):
    return secrets.compare_digest(password_hash(password, encoded.split(':')[0]), encoded)
def init():
    with connect() as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('owner','employee')));
        CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE, name TEXT NOT NULL, category TEXT NOT NULL, unit TEXT NOT NULL CHECK(unit IN ('pieza','kg')), cost INTEGER NOT NULL CHECK(cost>=0), price INTEGER NOT NULL CHECK(price>=0), stock INTEGER NOT NULL DEFAULT 0 CHECK(stock>=0), minimum INTEGER NOT NULL DEFAULT 0 CHECK(minimum>=0), supplier TEXT NOT NULL DEFAULT '', expiry TEXT NOT NULL DEFAULT '', active INTEGER NOT NULL DEFAULT 1);
        CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY, created TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')), user_id INTEGER NOT NULL REFERENCES users(id), total INTEGER NOT NULL CHECK(total>=0), received INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS sale_items(id INTEGER PRIMARY KEY, sale_id INTEGER NOT NULL REFERENCES sales(id), product_id INTEGER NOT NULL REFERENCES products(id), name TEXT NOT NULL, unit TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>0), price INTEGER NOT NULL, subtotal INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS movements(id INTEGER PRIMARY KEY, created TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')), product_id INTEGER NOT NULL REFERENCES products(id), user_id INTEGER NOT NULL REFERENCES users(id), kind TEXT NOT NULL, quantity INTEGER NOT NULL, balance INTEGER NOT NULL, note TEXT NOT NULL, sale_id INTEGER REFERENCES sales(id));
        ''')
        if not db.execute('SELECT 1 FROM users').fetchone():
            db.execute('INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)', ('Flavio Guzmán','flavio',password_hash('Flavio2026!'),'owner'))
            db.execute('INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)', ('Empleado de demostración','empleado',password_hash('Empleado2026!'),'employee'))
            samples = [
                ('AB001','Arroz a granel','Granos','kg',2300,3200,25000,5000,'Distribuidora del Centro',''),
                ('AB002','Frijol pinto','Granos','kg',3100,4400,18000,5000,'Distribuidora del Centro',''),
                ('AB003','Azúcar estándar','Granos','kg',2200,3000,3500,5000,'Mayoreo La Bodega',''),
                ('AB004','Leche entera 1 L','Lácteos','pieza',2400,2900,18000,6000,'Lácteos del Valle',''),
                ('AB005','Aceite vegetal 1 L','Despensa','pieza',3200,4200,20000,5000,'Mayoreo La Bodega',''),
                ('AB006','Atún en agua 140 g','Enlatados','pieza',1600,2200,24000,8000,'Mayoreo La Bodega',''),
                ('AB007','Agua natural 1 L','Bebidas','pieza',700,1200,36000,12000,'Bebidas Occidente',''),
                ('AB008','Jabón de lavandería','Limpieza','pieza',1400,2000,4000,6000,'Mayoreo La Bodega',''),
                ('AB009','Lenteja a granel','Granos','kg',2800,4000,12000,3000,'Distribuidora del Centro',''),
                ('AB010','Galletas de avena','Botanas','pieza',1600,2300,15000,5000,'Dulces y Más','')]
            for product in samples:
                c=db.execute('INSERT INTO products(code,name,category,unit,cost,price,stock,minimum,supplier,expiry) VALUES(?,?,?,?,?,?,?,?,?,?)', product)
                db.execute('INSERT INTO movements(product_id,user_id,kind,quantity,balance,note) VALUES(?,1,?,?,?,?)',(c.lastrowid,'inicial',product[6],product[6],'Inventario de demostración'))
