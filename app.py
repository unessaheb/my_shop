from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import json
import os
import uuid
import base64

ADMIN_PASSWORD = "unes123unes123##"
DATA_FILE = "data_v2.json"

def load():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f: 
                return json.load(f)
        except: 
            pass
    return {"products": [], "orders": [], "settings": {"shop_name": "جورواجور", "phone": "0912...", "card": "6037...", "owner": "یونس", "post_in": 50000, "post_out": 80000}}

def save(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f: 
        json.dump(data, f, ensure_ascii=False, indent=4)

CSS = """
<style>
body{font-family:Tahoma;background:#f4f4f4;margin:0;padding:20px;color:#333;}
.box{background:white;padding:20px;border-radius:8px;max-width:800px;margin:auto;box-shadow:0 2px 10px rgba(0,0,0,0.1);}
input,select,textarea{width:100%;padding:10px;margin-bottom:10px;border:1px solid #ccc;border-radius:4px;box-sizing:border-box;}
button,.btn{background:#333;color:white;padding:10px 20px;border:none;border-radius:4px;cursor:pointer;text-decoration:none;display:inline-block;}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:15px;}
.card{border:1px solid #eee;padding:10px;border-radius:8px;text-align:center;}
.card img{width:100%;height:150px;object-fit:cover;border-radius:4px;}
.order-box{border:1px solid #ccc; padding:10px; margin:10px 0; border-radius: 5px;}
</style>
"""

class Handler(BaseHTTPRequestHandler):
    def send(self, code, text):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(text.encode('utf-8'))

    def do_GET(self):
        p = urlparse(self.path).path
        data = load()

        if p == "/":
            cards = ""
            for x in data["products"]:
                cards += f'<div class="card"><img src="{x.get("img","")}"><h3>{x["name"]}</h3><p>{x["price"]:,} تومان</p><a href="/buy?id={x["id"]}" class="btn">خرید</a></div>'
            html = f"<html><head>{CSS}</head><body><div class='box'><h1>{data['settings']['shop_name']}</h1><div class='grid'>{cards}</div><br><a href='/admin' class='btn'>ورود مدیر</a></div></body></html>"
            self.send(200, html)

        elif p == "/buy":
            pid = parse_qs(urlparse(self.path).query).get("id", [""])[0]
            prod = next((x for x in data["products"] if str(x["id"]) == pid), None)
            if not prod: 
                return self.send(404, "محصول یافت نشد")
            
            html = f"""
            <html><head>{CSS}</head><body><div class='box'><h2>ثبت سفارش: {prod['name']}</h2>
            <form method="POST" action="/checkout">
            <input type="hidden" name="pid" value="{pid}">
            <input type="text" name="name" placeholder="نام شما" required>
            <input type="text" name="phone" placeholder="شماره تماس" required>
            <textarea name="address" placeholder="آدرس" required></textarea>
            <select name="city"><option value="in">داخل استان</option><option value="out">خارج استان</option></select>
            <button type="submit">ثبت سفارش</button></form></div></body></html>
            """
            self.send(200, html)

        elif p == "/admin":
            st = data["settings"]
            prods = ""
            for x in data["products"]:
                prods += f"<div><b>{x['name']}</b> - {x['price']:,} <a href='/del_prod/{x['id']}'>حذف</a></div>"
            
            ords = ""
            for o in data["orders"]:
                img_tag = f"<img src='{o['receipt']}' width='100'>" if o.get('receipt') else ""
                approve_link = f"<a href='/approve/{o['token']}'>تایید و صدور کد رهگیری</a>"
                ords += f"<div class='order-box'><b>سفارش: {o['name']}</b> | {o['phone']}<br>{o['address']}<br>مبلغ: {o['total']:,} | وضعیت: {o['status']}<br>{img_tag}<br>{approve_link}</div>"
            
            html = f"""
            <html><head>{CSS}</head><body><div class='box'>
            <h2>پنل مدیریت</h2>
            <h3>محصولات</h3>{prods}
            <form method="POST" action="/add_prod" enctype="multipart/form-data">
                <input type="text" name="name" placeholder="نام" required>
                <input type="number" name="price" placeholder="قیمت" required>
                <input type="file" name="img" required><button type="submit">افزودن محصول</button>
            </form>
            <h3>سفارش‌ها</h3>{ords}
            </div></body></html>
            """
            self.send(200, html)

        elif p.startswith("/approve/"):
            token = p.split("/")[-1]
            for o in data["orders"]:
                if o["token"] == token:
                    o["status"] = "در حال ارسال"
                    o["tracking_code"] = str(uuid.uuid4().hex)[:6].upper()
            save(data)
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

        elif p.startswith("/del_prod/"):
            pid = p.split("/")[-1]
            data["products"] = [x for x in data["products"] if str(x["id"]) != pid]
            save(data)
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

    def do_POST(self):
        p = urlparse(self.path).path
        raw = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        data = load()

        if p == "/checkout":
            d = parse_qs(raw.decode())
            pid = d.get("pid", [""])[0]
            prod = next((x for x in data["products"] if str(x["id"]) == pid), None)
            post = data["settings"]["post_in"] if d.get("city", [""])[0] == "in" else data["settings"]["post_out"]
            
            token = uuid.uuid4().hex[:8]
            data["orders"].append({
                "token": token, 
                "name": d["name"][0], 
                "phone": d["phone"][0], 
                "address": d["address"][0],
                "total": (prod["price"] if prod else 0) + post, 
                "status": "در انتظار تایید رسید", 
                "tracking_code": "", 
                "receipt": ""
            })
            save(data)
            self.send(200, f"<html><head>{CSS}</head><body><div class='box'><h2>سفارش ثبت شد</h2><p>منتظر تایید مدیر باشید.</p><a href='/'>بازگشت</a></div></body></html>")

        elif p == "/add_prod":
            b = self.headers.get('Content-Type').split("boundary=")[1].encode()
            parts = raw.split(b'--' + b)
            fd, img = {}, ""
            for x in parts:
                if b'filename="' in x:
                    h, _, body = x.partition(b'\r\n\r\n')
                    img = "data:image/jpeg;base64," + base64.b64encode(body.rstrip(b'\r\n')).decode()
                elif b'name="' in x:
                    h, _, body = x.partition(b'\r\n\r\n')
                    fd[h.split(b'name="')[1].split(b'"')[0].decode()] = body.rstrip(b'\r\n').decode('utf-8', errors='ignore')
            
            nid = max([x["id"] for x in data["products"]], default=0) + 1
            data["products"].append({"id": nid, "name": fd.get("name"), "price": int(fd.get("price")), "img": img})
            save(data)
            self.send_response(302)
            self.send_header("Location", "/admin")
            self.end_headers()

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8000))), Handler).serve_forever()
