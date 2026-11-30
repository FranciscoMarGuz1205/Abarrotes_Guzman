import tempfile, unittest
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from backend import db, service
class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();db.DB_PATH=Path(self.tmp.name)/'test.sqlite3';db.init()
        self.owner={'id':1,'name':'Flavio','username':'flavio','role':'owner'}
        self.employee={'id':2,'name':'Empleado','username':'empleado','role':'employee'}
    def tearDown(self):self.tmp.cleanup()
    def product(self,code):return next(p for p in service.state(self.owner)['products'] if p['code']==code)
    def sell(self,p,q,cash='1000'):return service.sale(self.employee,{'items':[{'product_id':p['id'],'quantity':q}],'received':cash})
    def test_bulk_sale_money_and_stock(self):
        p=self.product('AB001');r=self.sell(p,'0.250','10');self.assertEqual(r['total'],800);self.assertEqual(r['received']-r['total'],200);self.assertEqual(self.product('AB001')['stock'],24750)
    def test_piece_rejects_fraction(self):
        with self.assertRaises(service.Problem):self.sell(self.product('AB004'),'0.5')
    def test_no_negative_stock(self):
        p=self.product('AB004')
        with self.assertRaises(service.Problem):self.sell(p,'19')
        self.assertEqual(self.product('AB004')['stock'],18000)
    def test_insufficient_cash_rolls_back(self):
        p=self.product('AB004')
        with self.assertRaises(service.Problem):self.sell(p,'1','1')
        self.assertEqual(self.product('AB004')['stock'],18000);self.assertEqual(len(service.state(self.owner)['sales']),0)
    def test_whole_sale_atomic(self):
        a=self.product('AB001');b=self.product('AB004')
        with self.assertRaises(service.Problem):service.sale(self.owner,{'items':[{'product_id':a['id'],'quantity':'1'},{'product_id':b['id'],'quantity':'99'}],'received':'10000'})
        self.assertEqual(self.product('AB001')['stock'],25000)
    def test_role_permissions(self):
        with self.assertRaises(service.Problem) as e:service.catalog(self.employee,{})
        self.assertEqual(e.exception.status,403)
        self.assertNotIn('cost',service.state(self.employee)['products'][0])
        with self.assertRaises(service.Problem):service.movement(self.employee,{'kind':'merma','product_id':1,'quantity':'1','note':'Daño'})
    def test_entry_and_history(self):
        p=self.product('AB001');service.movement(self.employee,{'kind':'entrada','product_id':p['id'],'quantity':'1.125','note':'Compra'})
        s=service.state(self.owner);self.assertEqual(self.product('AB001')['stock'],26125);self.assertEqual(s['movements'][0]['actor'],'Empleado de demostración')
    def test_concurrent_sale_last_stock(self):
        p=self.product('AB008')
        def attempt(_):
            try:self.sell(p,'4');return True
            except service.Problem:return False
        with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(attempt,range(2)))
        self.assertEqual(sum(results),1);self.assertEqual(self.product('AB008')['stock'],0)
    def test_duplicate_lines_rejected(self):
        with self.assertRaises(service.Problem):service.sale(self.owner,{'items':[{'product_id':1,'quantity':'1'},{'product_id':1,'quantity':'1'}],'received':'100'})
    def test_invalid_quantities(self):
        for q in ['NaN','Infinity','-1','0','0.0001']:
            with self.subTest(q=q),self.assertRaises(service.Problem):self.sell(self.product('AB001'),q)
    def test_receipt_preserves_price(self):
        p=self.product('AB001');r=self.sell(p,'1');
        with db.connect() as c:c.execute('UPDATE products SET price=9999 WHERE id=?',(p['id'],))
        self.assertEqual(service.receipt(self.owner,r['id'])['items'][0]['price'],3200)
    def test_password_hash(self):
        h=db.password_hash('NuevaClave123!');self.assertTrue(db.verify_password('NuevaClave123!',h));self.assertFalse(db.verify_password('error',h))
if __name__=='__main__':unittest.main()
