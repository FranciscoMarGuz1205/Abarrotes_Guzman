"""Reglas de inventario y ventas; toda modificación se valida en el servidor."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import date
import sqlite3
from .db import connect, password_hash
class Problem(Exception):
    def __init__(self, message, status=400): self.message, self.status = message, status
def integer(value):
    if isinstance(value,bool): raise Problem('Identificador inválido.')
    try: return int(str(value))
    except (ValueError,TypeError): raise Problem('Identificador inválido.')
def scaled(value, places, label, positive=False):
    try:
        n=Decimal(str(value)); factor=10**places
        if not n.is_finite() or n<0 or n>Decimal('10000000') or (positive and n<=0): raise ValueError()
        if n*factor != (n*factor).to_integral_value(): raise ValueError()
        return int(n*factor)
    except (InvalidOperation,ValueError,TypeError): raise Problem(f'{label}: introduce un valor válido con máximo {places} decimales.')
def quantity(value, unit, positive=True):
    n=scaled(value,3,'Cantidad',positive)
    if unit=='pieza' and n%1000: raise Problem('Los productos por pieza requieren cantidades enteras.')
    return n
def text(value,label,limit=120,required=True):
    if not isinstance(value,str): raise Problem(f'{label}: texto inválido.')
    value=value.strip()
    if (required and not value) or len(value)>limit: raise Problem(f'{label}: campo requerido, máximo {limit} caracteres.')
    return value
def owner(user):
    if user['role']!='owner': raise Problem('Esta acción corresponde al dueño.',403)
def product_data(data):
    unit=data.get('unit')
    if unit not in ('pieza','kg'): raise Problem('Unidad inválida.')
    expiry=text(data.get('expiry',''),'Caducidad',10,False)
    if expiry:
        try: date.fromisoformat(expiry)
        except ValueError: raise Problem('Fecha de caducidad inválida.')
    return (text(data.get('code'),'Código',30).upper(),text(data.get('name'),'Nombre'),text(data.get('category'),'Categoría',50),unit,scaled(data.get('cost'),2,'Costo'),scaled(data.get('price'),2,'Precio'),quantity(data.get('minimum',0),unit,False),text(data.get('supplier',''),'Proveedor',100,False),expiry)
def catalog(user,data):
    owner(user); values=product_data(data)
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        pid=data.get('id')
        if pid:
            pid=integer(pid);old=db.execute('SELECT * FROM products WHERE id=? AND active=1',(pid,)).fetchone()
            if not old: raise Problem('Producto no encontrado.',404)
            if old['unit']!=values[3]: raise Problem('La unidad no se puede cambiar. Crea un producto nuevo.')
            db.execute('UPDATE products SET code=?,name=?,category=?,unit=?,cost=?,price=?,minimum=?,supplier=?,expiry=? WHERE id=?',(*values,pid))
        else:
            pid=db.execute('INSERT INTO products(code,name,category,unit,cost,price,minimum,supplier,expiry) VALUES(?,?,?,?,?,?,?,?,?)',values).lastrowid
    return {'id':pid}
def archive(user,data):
    owner(user)
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        p=db.execute('SELECT * FROM products WHERE id=? AND active=1',(integer(data.get('id')),)).fetchone()
        if not p: raise Problem('Producto no encontrado.',404)
        if p['stock']: raise Problem('Solo puedes archivar productos con existencia cero.')
        db.execute('UPDATE products SET active=0 WHERE id=?',(p['id'],))
    return {'ok':True}
def movement(user,data):
    kind=data.get('kind')
    if kind not in ('entrada','merma','consumo'): raise Problem('Tipo de movimiento inválido.')
    if kind!='entrada': owner(user)
    note=text(data.get('note',''),'Referencia o motivo',240)
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        p=db.execute('SELECT * FROM products WHERE id=? AND active=1',(integer(data.get('product_id')),)).fetchone()
        if not p: raise Problem('Producto no encontrado.',404)
        q=quantity(data.get('quantity'),p['unit']);delta=q if kind=='entrada' else -q
        balance=p['stock']+delta
        if balance<0: raise Problem('La salida supera las existencias disponibles.')
        db.execute('UPDATE products SET stock=? WHERE id=?',(balance,p['id']))
        db.execute('INSERT INTO movements(product_id,user_id,kind,quantity,balance,note) VALUES(?,?,?,?,?,?)',(p['id'],user['id'],kind,delta,balance,note))
    return {'ok':True}
def sale(user,data):
    items=data.get('items')
    if not isinstance(items,list) or not 1<=len(items)<=100: raise Problem('Agrega de 1 a 100 productos a la venta.')
    with connect() as db:
        db.execute('BEGIN IMMEDIATE')
        lines=[];seen=set();total=0
        for item in items:
            if not isinstance(item,dict): raise Problem('Detalle de venta inválido.')
            pid=integer(item.get('product_id'))
            if pid in seen: raise Problem('Producto duplicado en la venta.')
            seen.add(pid)
            p=db.execute('SELECT * FROM products WHERE id=? AND active=1',(pid,)).fetchone()
            if not p: raise Problem('Un producto ya no está disponible.')
            q=quantity(item.get('quantity'),p['unit'])
            if q>p['stock']: raise Problem(f'Existencias insuficientes: {p["name"]}.')
            subtotal=int((Decimal(p['price'])*q/1000).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
            if subtotal<=0: raise Problem('El importe de cada artículo debe ser mayor que cero.')
            total+=subtotal;lines.append((p,q,subtotal))
        received=scaled(data.get('received'),2,'Efectivo recibido')
        if received<total: raise Problem('El efectivo recibido no cubre el total. Revisa los precios actualizados.')
        sid=db.execute('INSERT INTO sales(user_id,total,received) VALUES(?,?,?)',(user['id'],total,received)).lastrowid
        for p,q,subtotal in lines:
            balance=p['stock']-q
            db.execute('UPDATE products SET stock=? WHERE id=?',(balance,p['id']))
            db.execute('INSERT INTO sale_items(sale_id,product_id,name,unit,quantity,price,subtotal) VALUES(?,?,?,?,?,?,?)',(sid,p['id'],p['name'],p['unit'],q,p['price'],subtotal))
            db.execute('INSERT INTO movements(product_id,user_id,kind,quantity,balance,note,sale_id) VALUES(?,?,?,?,?,?,?)',(p['id'],user['id'],'venta',-q,balance,f'Venta V-{sid:05d}',sid))
        receipt=dict(db.execute('SELECT s.*,u.name as seller FROM sales s JOIN users u ON u.id=s.user_id WHERE s.id=?',(sid,)).fetchone())
        receipt['items']=[dict(r) for r in db.execute('SELECT * FROM sale_items WHERE sale_id=?',(sid,))]
    return receipt
def state(user):
    with connect() as db:
        products=[dict(r) for r in db.execute('SELECT * FROM products WHERE active=1 ORDER BY name')]
        if user['role']!='owner':
            for p in products:p.pop('cost',None)
        return {'products':products,'movements':[dict(r) for r in db.execute('SELECT m.*,p.name,p.unit,p.code,u.name as actor FROM movements m JOIN products p ON p.id=m.product_id JOIN users u ON u.id=m.user_id ORDER BY m.id DESC LIMIT 1000')], 'sales':[dict(r) for r in db.execute('SELECT s.*,u.name as seller FROM sales s JOIN users u ON u.id=s.user_id ORDER BY s.id DESC LIMIT 1000')], 'user':user}
def receipt(user, sid):
    with connect() as db:
        r=db.execute('SELECT s.*,u.name as seller FROM sales s JOIN users u ON u.id=s.user_id WHERE s.id=?',(integer(sid),)).fetchone()
        if not r:raise Problem('Venta no encontrada.',404)
        result=dict(r);result['items']=[dict(x) for x in db.execute('SELECT * FROM sale_items WHERE sale_id=?',(r['id'],))];return result
def create_user(user,data):
    owner(user);name=text(data.get('name'),'Nombre',80);username=text(data.get('username'),'Usuario',40).lower();password=text(data.get('password'),'Contraseña',128)
    if len(password)<10:raise Problem('La contraseña debe tener al menos 10 caracteres.')
    with connect() as db:db.execute('INSERT INTO users(name,username,password,role) VALUES(?,?,?,?)',(name,username,password_hash(password),'employee'))
    return {'ok':True}
def change_password(user,data):
    from .db import verify_password
    with connect() as db:
        old=db.execute('SELECT password FROM users WHERE id=?',(user['id'],)).fetchone()[0]
        if not verify_password(str(data.get('current','')),old):raise Problem('La contraseña actual no coincide.')
        new=text(data.get('password'),'Contraseña nueva',128)
        if len(new)<10:raise Problem('La contraseña debe tener al menos 10 caracteres.')
        db.execute('UPDATE users SET password=? WHERE id=?',(password_hash(new),user['id']))
    return {'ok':True}
