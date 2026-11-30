"""Pruebas de API en un servidor temporal aislado; sin navegador."""
import json, tempfile, threading, unittest
from pathlib import Path
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from backend import db
import server
class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();db.DB_PATH=Path(self.tmp.name)/'api.sqlite3';db.init()
        server.SESSIONS.clear();server.ATTEMPTS.clear()
        self.http=ThreadingHTTPServer(('127.0.0.1',0),server.Handler);self.port=self.http.server_address[1]
        self.worker=threading.Thread(target=self.http.serve_forever,daemon=True);self.worker.start();self.cookie='';self.csrf=''
    def tearDown(self):self.http.shutdown();self.http.server_close();self.worker.join();self.tmp.cleanup()
    def request(self,method,path,data=None,headers=None):
        h={'Content-Type':'application/json','Cookie':self.cookie,'X-CSRF-Token':self.csrf};h.update(headers or {})
        c=HTTPConnection('127.0.0.1',self.port);c.request(method,path,json.dumps(data) if data is not None else None,h);r=c.getresponse();body=r.read();cookie=r.getheader('Set-Cookie');status=r.status;c.close()
        return status,json.loads(body),cookie
    def login(self,user='flavio',password='Flavio2026!'):
        status,data,cookie=self.request('POST','/api/login',{'username':user,'password':password});self.assertEqual(status,200);self.cookie=cookie.split(';')[0];self.csrf=data['csrf']
    def test_session_required(self):self.assertEqual(self.request('GET','/api/state')[0],401)
    def test_login_sale_receipt_logout(self):
        self.login();status,state,_=self.request('GET','/api/state');self.assertEqual(status,200);self.assertEqual(len(state['products']),10)
        status,sale,_=self.request('POST','/api/sales',{'items':[{'product_id':1,'quantity':'0.250'}],'received':'10'});self.assertEqual(status,200);self.assertEqual(sale['total'],800)
        self.assertEqual(self.request('GET','/api/receipt?id='+str(sale['id']))[0],200)
        self.assertEqual(self.request('POST','/api/logout',{})[0],200);self.assertEqual(self.request('GET','/api/state')[0],401)
    def test_employee_cannot_modify_catalog(self):
        self.login('empleado','Empleado2026!');self.assertEqual(self.request('POST','/api/products',{})[0],403)
    def test_csrf_and_origin(self):
        self.login();self.assertEqual(self.request('POST','/api/movements',{}, {'X-CSRF-Token':'incorrecto'})[0],403)
        self.assertEqual(self.request('POST','/api/movements',{}, {'Origin':'http://otro-sitio.invalid'})[0],403)
if __name__=='__main__':unittest.main()
