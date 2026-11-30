"""Servidor local de demostración; Python 3.10+ sin dependencias externas."""
import argparse, json, mimetypes, secrets, time, threading, sqlite3
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from http.cookies import SimpleCookie
from urllib.parse import urlsplit, parse_qs
from backend import db, service
STATIC=Path(__file__).resolve().parent/'static'
SESSIONS={};ATTEMPTS={};LOCK=threading.Lock()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,fmt,*args):pass
    def respond(self,status,payload,cookie=None):
        raw=json.dumps(payload,ensure_ascii=False).encode();self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        if cookie:self.send_header('Set-Cookie',cookie)
        self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def session(self):
        cookie=SimpleCookie()
        try:cookie.load(self.headers.get('Cookie',''));token=cookie['session'].value
        except Exception:raise service.Problem('Inicia sesión para continuar.',401)
        with LOCK:
            entry=SESSIONS.get(token)
            if not entry or entry['expires']<time.time():
                SESSIONS.pop(token,None);raise service.Problem('Tu sesión terminó. Inicia sesión de nuevo.',401)
        return token,entry
    def do_GET(self):
        path=urlsplit(self.path).path
        if path.startswith('/api/'):
            try:
                _,entry=self.session();user=entry['user']
                if path=='/api/state':result=service.state(user);result['csrf']=entry['csrf']
                elif path=='/api/receipt':result=service.receipt(user,parse_qs(urlsplit(self.path).query).get('id',[''])[0])
                else:raise service.Problem('Recurso no encontrado.',404)
                self.respond(200,result)
            except service.Problem as e:self.respond(e.status,{'error':e.message})
            return
        files={'/':'index.html','/app.js':'app.js','/style.css':'style.css'}
        if path not in files:self.send_error(404);return
        target=STATIC/files[path];raw=target.read_bytes();self.send_response(200)
        self.send_header('Content-Type',mimetypes.guess_type(target)[0]+'; charset=utf-8')
        self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-cache')
        self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")
        self.end_headers();self.wfile.write(raw)
    def do_POST(self):
        try:
            # Se rechazan peticiones de otros sitios y cuerpos no JSON.
            if self.headers.get('Sec-Fetch-Site')=='cross-site':raise service.Problem('Origen no permitido.',403)
            origin=self.headers.get('Origin')
            if origin and urlsplit(origin).netloc!=self.headers.get('Host'):raise service.Problem('Origen no permitido.',403)
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':raise service.Problem('Se requiere JSON.',415)
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=65536:raise service.Problem('Solicitud demasiado grande o vacía.',413)
            data=json.loads(self.rfile.read(size))
            if not isinstance(data,dict):raise service.Problem('Solicitud inválida.')
            path=urlsplit(self.path).path
            if path=='/api/login':
                ip=self.client_address[0];now=time.time()
                with LOCK:
                    attempts=[t for t in ATTEMPTS.get(ip,[]) if now-t<60]
                    if len(attempts)>=12:raise service.Problem('Espera un minuto antes de volver a intentar.',429)
                    ATTEMPTS[ip]=attempts+[now]
                with db.connect() as conn:r=conn.execute('SELECT * FROM users WHERE username=?',(str(data.get('username','')).strip().lower(),)).fetchone()
                if not r or not db.verify_password(str(data.get('password','')),r['password']):raise service.Problem('Usuario o contraseña incorrectos.',401)
                user={k:r[k] for k in ('id','name','username','role')};token=secrets.token_urlsafe(32);csrf=secrets.token_urlsafe(32)
                with LOCK:
                    for key in list(SESSIONS):
                        if SESSIONS[key]['expires']<now:del SESSIONS[key]
                    SESSIONS[token]={'user':user,'csrf':csrf,'expires':now+28800}
                self.respond(200,{'user':user,'csrf':csrf},f'session={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=28800');return
            token,entry=self.session()
            if not secrets.compare_digest(self.headers.get('X-CSRF-Token',''),entry['csrf']):raise service.Problem('Sesión inválida. Recarga la página.',403)
            if path=='/api/logout':
                with LOCK:SESSIONS.pop(token,None)
                self.respond(200,{'ok':True},'session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0');return
            actions={'/api/products':service.catalog,'/api/archive':service.archive,'/api/movements':service.movement,'/api/sales':service.sale,'/api/users':service.create_user,'/api/password':service.change_password}
            if path not in actions:raise service.Problem('Acción no encontrada.',404)
            result=actions[path](entry['user'],data)
            if path=='/api/password':
                with LOCK:
                    for k in list(SESSIONS):
                        if k!=token and SESSIONS[k]['user']['id']==entry['user']['id']:del SESSIONS[k]
            self.respond(200,result)
        except service.Problem as e:self.respond(e.status,{'error':e.message})
        except sqlite3.IntegrityError:self.respond(409,{'error':'El código de producto o nombre de usuario ya existe. Revisa los datos.'})
        except (ValueError,TypeError,json.JSONDecodeError):self.respond(400,{'error':'Datos inválidos.'})
        except Exception as e:
            print('Error interno:',type(e).__name__);self.respond(500,{'error':'No se pudo completar la operación. Intenta nuevamente.'})
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--host',default='127.0.0.1');parser.add_argument('--port',type=int,default=8000);parser.add_argument('--strictPort',action='store_true',help=argparse.SUPPRESS);args=parser.parse_args()
    db.init();server=ThreadingHTTPServer((args.host,args.port),Handler)
    print(f'Abarrotes Guzmán: http://localhost:{args.port}\nCtrl+C para detener. Usa --host 0.0.0.0 para conectar un celular en tu red local.')
    try:server.serve_forever()
    except KeyboardInterrupt:print('\nServidor detenido.')
    finally:server.server_close()
if __name__=='__main__':main()
