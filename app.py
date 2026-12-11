from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import json
import os
import uuid
import base64

DB_FILE = "products.json"
ORDERS_FILE = "orders.json"
SETTINGS_FILE = "settings.json"
ADMIN_PASSWORD = "unes123unes123##"

def load_data(file, default):
    if os.path.exists(file):
        try:
            with open(file, "r", encoding="utf-8") as f:
                return json.load(f)
        except: pass
    return default

def save_data(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

SHOP_HTML = """<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><title>فروشگاه</title>
<style>body{font-family:Tahoma;background:#f1f5f9;margin:0;}.header{background:#4f46e5;color:white;padding:15px;display:flex;justify-content:space-between;}.header a{color:white;text-decoration:none;margin-left:15px;}
.container{max-width:900px;margin:30px auto;}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:20px;}
.card{background:white;padding:20px;border-radius:15px;text-align:center;}.card img{width:100%;height:150px;object-fit:cover;border-radius:10px;}
.btn{background:#4f46e5;color:white;padding:10px;border-radius:8px;text-decoration:none;display:inline-block;}</style></head>
<body><div class="header"><h2>فروشگاه</h2><div><a href="/">خانه</a><a href="/track">رهگیری</a><a href="/admin">مدیر</a></div></div>
<div class="container"><div class="grid">{{PRODUCTS}}</div>
<div style="background:white;padding:20px;text-align:center;margin-top:20px;border-radius:15px;"><h3>ارتباط با ما</h3><h2 style="color:#4f46e5;">{{PHONE}}</h2></div></div></body></html>"""

LOGIN_HTML = """<html lang="fa" dir="rtl"><body style="font-family:Tahoma;text-align:center;padding:50px;background:#1e293b;color:white;"><h2>ورود مدیر</h2>
<form method="POST" action="/admin"><input type="password" name="password" placeholder="رمز" required style="padding:10px;border-radius:5px;border:none;"><br><br><button type="submit" style="padding:10px 20px;background:#38bdf8;border:none;border-radius:5px;cursor:pointer;">ورود</button></form></body></html>"""

ADMIN_HTML = """<html lang="fa" dir="rtl"><head><meta charset="UTF-8"></head><body style="font-family:Tahoma;background:#1e293b;color:white;padding:20px;">
<h2>پنل مدیریت</h2><a href="/" style="color:#38bdf8;">مشاهده سایت</a><br><br>
<h3>افزودن محصول</h3><form method="POST" action="/add_product" enctype="multipart/form-data">
<input type="text" name="name" placeholder="نام" required><br><br>
<input type="text" name="price" placeholder="قیمت" required><br><br>
<input type="text" name="desc" placeholder="توضیحات" required><br><br>
<input type="file" name="image" accept="image/*" required style="background:white;color:black;"><br><br>
<button type="submit" style="padding:10px 20px;background:#10b981;border:none;border-radius:5px;cursor:pointer;">افزودن</button></form>
<h3>تنظیمات</h3><form method="POST" action="/update_settings"><input type="text" name="phone" value="{{PHONE}}" required><br><br><button type="submit">ذخیره</button></form>
<h3>محصولات</h3><table border="1" style="width:100%;text-align:right;">{{ROWS}}</table>
<h3>سفارش‌ها</h3>{{ORDERS}}</body></html>"""

class Handler(BaseHTTPRequestHandler):
    def send(self, code, text, ctype="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(text.encode('utf-8'))))
        self.end_headers()
        self.wfile.write(text.encode('utf-8'))

    def cookie(self, name):
        c = self.headers.get('Cookie', '')
        for p in c.split(';'):
            if name in p: return p.split('=')[1].strip()
        return None

    def do_GET(self):
        p = urlparse(self.path).path
        q = parse_qs(urlparse(self.path).query)

        if p == "/":
            prods = load_data(DB_FILE, [])
            st = load_data(SETTINGS_FILE, {"phone": "0912"})
            cards = ""
            for x in prods:
                img = x.get("image_base64", "https://via.placeholder.com/150")
                cards += f'<div class="card"><img src="{img}"><h3>{x["name"]}</h3><p>{x["desc"]}</p><b style="color:red;">{x["price"]}</b><br><br><a href="/add_to_cart?id={x["id"]}" class="btn">خرید</a></div>'
            html = SHOP_HTML.replace("{{PRODUCTS}}", cards).replace("{{PHONE}}", st.get("phone", ""))
            self.send(200, html)
        
        elif p == "/add_to_cart":
            self.send_response(302)
            self.send_header("Location", "/cart")
            self.send_header("Set-Cookie", f"cart={q.get('id', [''])[0]}")
            self.end_headers()

        elif p == "/checkout":
            code = str(uuid.uuid4().hex)[:6].upper()
            ords = load_data(ORDERS_FILE, [])
            ords.append({"code": code, "status": "در حال پردازش", "total": 100000})
            save_data(ORDERS_FILE, ords)
            self.send(200, f"<h1>سفارش ثبت شد!</h1><h2>کد رهگیری: {code}</h2><a href='/'>بازگشت</a>")

        elif p == "/track":
            c = q.get("code", [""])[0]
            ords = load_data(ORDERS_FILE, [])
            f = next((o for o in ords if o["code"] == c), None)
            res = f"وضعیت: {f['status']}" if f else "نامعتبر"
            self.send(200, f"<html><body style='text-align:center;padding:50px;'><h2>رهگیری</h2><form method='GET'><input name='code'><button>بررسی</button></form><h3>{res}</h3><a href='/'>بازگشت</a></body></html>")

        elif p == "/admin":
            if self.cookie("admin") == "yes":
                prods = load_data(DB_FILE, [])
                ords = load_data(ORDERS_FILE, [])
                st = load_data(SETTINGS_FILE, {"phone": ""})
                rows = "".join(f"<tr><td>{x['name']}</td><td>{x['price']}</td><td><a href='/delete/{x['id']}'>حذف</a></td></tr>" for x in prods)
                ohtml = "".join(f"<div style='background:#334155;padding:10px;margin:5px;'>کد: {o['code']} | <a href='/update_order/{o['code']}?status=ارسال شد' style='color:yellow;'>ارسال شد</a> | {o['status']}</div>" for o in ords)
                html = ADMIN_HTML.replace("{{ROWS}}", rows).replace("{{ORDERS}}", ohtml).replace("{{PHONE}}", st.get("phone", ""))
                self.send(200, html)
            else:
                self.send(200, LOGIN_HTML)

        elif p.startswith("/delete/"):
            prods = [x for x in load_data(DB_FILE, []) if str(x["id"]) != p.split("/")[-1]]
            save_data(DB_FILE, prods)
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

        elif p.startswith("/update_order/"):
            code = p.split("/")[-1]
            ords = load_data(ORDERS_FILE, [])
            for o in ords:
                if o["code"] == code: o["status"] = q.get("status", ["نامشخص"])[0]
            save_data(ORDERS_FILE, ords)
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

    def do_POST(self):
        p = urlparse(self.path).path
        l = int(self.headers.get('Content-Length', 0))
        raw = self.rfile.read(l)
        
        if p == "/admin":
            d = parse_qs(raw.decode())
            if d.get("password", [""])[0] == ADMIN_PASSWORD:
                self.send_response(302)
                self.send_header("Location", "/admin")
                self.send_header("Set-Cookie", "admin=yes")
                self.end_headers()
            else:
                self.send(200, "<h3>رمز اشتباه!</h3><a href='/admin'>تلاش مجدد</a>")
        
        elif p == "/add_product":
            b = self.headers.get('Content-Type').split("boundary=")[1].encode()
            parts = raw.split(b'--' + b)
            fd, img = {}, ""
            for x in parts:
                if b'filename="' in x:
                    h, _, body = x.partition(b'\r\n\r\n')
                    img = "data:image/jpeg;base64," + base64.b64encode(body.rstrip(b'\r\n')).decode()
                elif b'name="' in x:
                    h, _, body = x.partition(b'\r\n\r\n')
                    n = h.split(b'name="')[1].split(b'"')[0].decode()
                    fd[n] = body.rstrip(b'\r\n').decode('utf-8', errors='ignore')
            prods = load_data(DB_FILE, [])
            prods.append({"id": len(prods)+1, "name": fd.get("name",""), "price": fd.get("price",""), "desc": fd.get("desc",""), "image_base64": img})
            save_data(DB_FILE, prods)
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()
        
        elif p == "/update_settings":
            save_data(SETTINGS_FILE, {"phone": parse_qs(raw.decode()).get("phone", [""])[0]})
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
