from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import json
import os
import uuid
import base64

# ================= تنظیمات =================
ADMIN_PASSWORD = "unes123unes123##"
DATA_FILE = "jorvajoor.json"

def load_db():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f: return json.load(f)
        except: pass
    return {
        "products": [], "orders": [], "chats": [],
        "settings": {"shop_name": "جورواجور", "phone": "09123456789", "card": "6037-XXXX-XXXX-XXXX", "owner": "نام صاحب کارت", "post_in": 50000, "post_out": 80000}
    }

def save_db(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=4)

# ================= استایل سایت (CSS) =================
CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;700&display=swap');
    :root { --bg: #f8fafc; --surface: #ffffff; --text: #0f172a; --muted: #64748b; --accent: #d97706; --accent-hover: #b45309; --danger: #ef4444; --success: #10b981; --border: #e2e8f0; }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Vazirmatn', Tahoma, sans-serif; }
    body { background: var(--bg); color: var(--text); line-height: 1.8; }
    
    /* هدر سایت */
    .header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 15px 5%; display: flex; justify-content: space-between; align-items: center; position: sticky; top: 0; z-index: 100; }
    .header h1 { font-size: 22px; font-weight: 700; color: var(--text); letter-spacing: -0.5px; }
    .nav { display: flex; gap: 25px; align-items: center; }
    .nav a { color: var(--muted); text-decoration: none; font-size: 15px; font-weight: 500; transition: 0.2s; }
    .nav a:hover { color: var(--accent); }
    
    /* کانتینر اصلی */
    .container { max-width: 1200px; margin: 40px auto; padding: 0 20px; }
    
    /* کارت‌ها و محصولات */
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 25px; }
    .card { background: var(--surface); border-radius: 12px; overflow: hidden; border: 1px solid var(--border); transition: transform 0.3s, box-shadow 0.3s; }
    .card:hover { transform: translateY(-5px); box-shadow: 0 10px 20px rgba(0,0,0,0.05); }
    .card img { width: 100%; height: 240px; object-fit: cover; border-bottom: 1px solid var(--border); }
    .card-body { padding: 20px; }
    .card h3 { font-size: 18px; margin-bottom: 10px; color: var(--text); }
    .card .price { font-size: 18px; font-weight: 700; color: var(--accent); display: block; margin-bottom: 15px; }
    
    /* دکمه‌ها و فرم‌ها */
    .btn { background: var(--text); color: #fff; padding: 12px 20px; border: none; border-radius: 8px; cursor: pointer; font-size: 15px; font-weight: 500; text-decoration: none; display: inline-block; transition: 0.2s; text-align: center; width: 100%; }
    .btn:hover { background: var(--accent); color: #fff; }
    .btn-outline { background: transparent; border: 1px solid var(--border); color: var(--text); }
    .btn-outline:hover { border-color: var(--text); background: var(--text); color: #fff; }
    input, select, textarea { width: 100%; padding: 14px; margin-bottom: 15px; border: 1px solid var(--border); border-radius: 8px; background: var(--surface); color: var(--text); font-family: inherit; font-size: 15px; }
    input:focus, select:focus, textarea:focus { outline: none; border-color: var(--accent); }
    
    /* دسته‌بندی‌ها */
    .categories { display: flex; gap: 10px; margin-bottom: 30px; overflow-x: auto; padding-bottom: 10px; }
    .categories a { background: var(--surface); color: var(--muted); padding: 10px 20px; border-radius: 30px; text-decoration: none; border: 1px solid var(--border); white-space: nowrap; font-size: 14px; transition: 0.2s; }
    .categories a:hover, .categories a.active { background: var(--text); color: #fff; border-color: var(--text); }

    .flex-between { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 15px; }
    .alert { padding: 15px; border-radius: 8px; margin-bottom: 20px; text-align: center; font-weight: bold; }
    .alert-danger { background: #fee2e2; color: #991b1b; }
    .alert-success { background: #d1fae5; color: #065f46; }
    
    /* چت و پنل ادمین */
    .chat-box { height: 400px; overflow-y: auto; background: var(--bg); padding: 20px; border-radius: 8px; display: flex; flex-direction: column; gap: 15px; margin-bottom: 20px; border: 1px solid var(--border); }
    .msg-user { background: var(--text); color: #fff; padding: 12px 18px; border-radius: 12px 12px 0 12px; align-self: flex-end; max-width: 80%; }
    .msg-admin { background: var(--surface); padding: 12px 18px; border-radius: 12px 12px 12px 0; align-self: flex-start; max-width: 80%; border: 1px solid var(--border); }
    
    .admin-box { background: var(--surface); padding: 30px; border-radius: 12px; border: 1px solid var(--border); margin-bottom: 30px; }
    .admin-title { font-size: 20px; margin-bottom: 20px; padding-bottom: 10px; border-bottom: 1px solid var(--border); }
    
    @media (max-width: 768px) {
        .header { flex-direction: column; gap: 15px; }
        .nav { flex-wrap: wrap; justify-content: center; gap: 15px; }
    }
</style>
"""

# ================= توابع ساخت صفحات =================
def render_header(shop_name):
    return f"""
    <div class="header">
        <h1>🛍️ {shop_name}</h1>
        <div class="nav">
            <a href="/">خانه</a>
            <a href="/cart">سبد خرید</a>
            <a href="/track">رهگیری</a>
            <a href="/chat">پشتیبانی</a>
            <a href="/admin" style="color:var(--accent);">ورود مدیر</a>
        </div>
    </div>
    """

class Handler(BaseHTTPRequestHandler):
    def send_html(self, html, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))

    def redirect(self, url):
        self.send_response(302)
        self.send_header("Location", url)
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        db = load_db()
        shop = db["settings"]["shop_name"]

        # --- صفحه اصلی و دسته‌بندی‌ها ---
        if path == "/":
            cat = query.get("cat", [""])[0]
            prods = db["products"] if not cat else [p for p in db["products"] if p.get("category") == cat]
            
            cards = ""
            for p in prods:
                if p["stock"] > 0:
                    img = p.get("img", "")
                    cards += f"""
                    <div class="card">
                        <img src="{img}" alt="{p['name']}">
                        <div class="card-body">
                            <h3>{p['name']}</h3>
                            <span class="price">{p['price']:,} تومان</span>
                            <a href="/add_to_cart?id={p['id']}" class="btn">افزودن به سبد</a>
                        </div>
                    </div>
                    """
            html = f"""<html><head><title>{shop}</title>{CSS}</head><body>
                {render_header(shop)}
                <div class="container">
                    <div class="categories">
                        <a href="/" class="{'active' if not cat else ''}">همه</a>
                        <a href="/?cat=مردانه" class="{'active' if cat=='مردانه' else ''}">مردانه</a>
                        <a href="/?cat=زنانه" class="{'active' if cat=='زنانه' else ''}">زنانه</a>
                        <a href="/?cat=بچه گانه" class="{'active' if cat=='بچه گانه' else ''}">بچه گانه</a>
                        <a href="/?cat=اکسسوری" class="{'active' if cat=='اکسسوری' else ''}">اکسسوری</a>
                    </div>
                    <div class="grid">{cards if cards else '<p>محصولی موجود نیست.</p>'}</div>
                </div>
            </body></html>"""
            self.send_html(html)

        # --- سبد خرید ---
        elif path in ["/add_to_cart", "/remove_from_cart"]:
            pid = query.get("id", [""])[0]
            cookie = self.headers.get("Cookie", "")
            cart = []
            if "cart=" in cookie:
                try: cart = json.loads(cookie.split("cart=")[1].split(";")[0])
                except: pass
            
            if path == "/add_to_cart": cart.append(pid)
            else: 
                if pid in cart: cart.remove(pid)
            
            self.send_response(302)
            self.send_header("Location", "/cart")
            self.send_header("Set-Cookie", f"cart={json.dumps(cart)}; Path=/")
            self.end_headers()

        elif path == "/cart":
            cookie = self.headers.get("Cookie", "")
            cart = []
            if "cart=" in cookie:
                try: cart = json.loads(cookie.split("cart=")[1].split(";")[0])
                except: pass
            
            items_html, total = "", 0
            for pid in cart:
                p = next((x for x in db["products"] if str(x["id"]) == pid), None)
                if p:
                    items_html += f"<div class='flex-between' style='border-bottom:1px solid var(--border); padding:15px 0;'><span>{p['name']}</span><span>{p['price']:,} تومان <a href='/remove_from_cart?id={p['id']}' style='color:var(--danger); margin-right:10px;'>حذف</a></span></div>"
                    total += p["price"]
            
            html = f"""<html><head><title>سبد خرید</title>{CSS}</head><body>{render_header(shop)}
                <div class="container"><div class="admin-box">
                    <h2 class="admin-title">سبد خرید شما</h2>
                    {items_html if items_html else '<p>سبد خرید خالی است.</p>'}
                    <div class="flex-between" style="margin-top:30px;">
                        <h3>جمع کل: {total:,} تومان</h3>
                        {f'<a href="/checkout" class="btn" style="width:auto;">ادامه و پرداخت</a>' if items_html else ''}
                    </div>
                </div></div></body></html>"""
            self.send_html(html)

        # --- تکمیل اطلاعات ---
        elif path == "/checkout":
            html = f"""<html><head><title>تکمیل سفارش</title>{CSS}</head><body>{render_header(shop)}
                <div class="container" style="max-width:600px;"><div class="admin-box">
                    <h2 class="admin-title">اطلاعات ارسال</h2>
                    <form method='POST' action='/pay'>
                        <input type='text' name='name' placeholder='نام و نام خانوادگی' required>
                        <input type='text' name='phone' placeholder='شماره تماس' required>
                        <textarea name='address' placeholder='آدرس کامل پستی' rows='3' required></textarea>
                        <select name='city' required>
                            <option value='in'>داخل استان ({db['settings']['post_in']:,} تومان)</option>
                            <option value='out'>خارج استان ({db['settings']['post_out']:,} تومان)</option>
                        </select>
                        <button type='submit' class='btn'>ثبت و رفتن به پرداخت</button>
                    </form>
                </div></div></body></html>"""
            self.send_html(html)

        # --- پرداخت و آپلود رسید ---
        elif path == "/pay_info":
            token = query.get("token", [""])[0]
            order = next((o for o in db["orders"] if o["token"] == token), None)
            if not order: return self.send_html("<h1>سفارش یافت نشد</h1>", 404)
            
            html = f"""<html><head><title>پرداخت</title>{CSS}</head><body>{render_header(shop)}
                <div class="container" style="max-width:600px;"><div class="admin-box" style="text-align:center;">
                    <h2 class="admin-title">پرداخت کارت به کارت</h2>
                    <p style="margin:20px 0;">مبلغ: <b style="color:var(--accent); font-size:24px;">{order['total']:,} تومان</b></p>
                    <div style="background:var(--bg); padding:20px; border-radius:8px; margin-bottom:20px; border:1px solid var(--border);">
                        <p>شماره کارت:</p><h3 style="direction:ltr; letter-spacing:2px;">{db['settings']['card']}</h3>
                        <p>به نام: {db['settings']['owner']}</p>
                    </div>
                    <form method='POST' action='/upload_receipt' enctype='multipart/form-data'>
                        <input type='hidden' name='token' value='{token}'>
                        <input type='file' name='receipt' accept='image/*' required style='background:#fff;'>
                        <button type='submit' class='btn'>ارسال رسید</button>
                    </form>
                </div></div></body></html>"""
            self.send_html(html)

        # --- رهگیری ---
        elif path == "/track":
            code = query.get("code", [""])[0]
            res = ""
            if code:
                order = next((o for o in db["orders"] if o.get("tracking_code") == code), None)
                if order: res = f"<div class='alert alert-success'>وضعیت سفارش: {order['status']}</div>"
                else: res = "<div class='alert alert-danger'>کد رهگیری نامعتبر است.</div>"
            
            html = f"""<html><head><title>رهگیری</title>{CSS}</head><body>{render_header(shop)}
                <div class="container" style="max-width:500px;"><div class="admin-box">
                    <h2 class="admin-title">رهگیری سفارش</h2>
                    <form method='GET' action='/track'><input type='text' name='code' placeholder='کد رهگیری' required><button type='submit' class='btn'>رهگیری</button></form>
                    {res}
                </div></div></body></html>"""
            self.send_html(html)

        # --- چت با ادمین ---
        elif path == "/chat":
            chats_html = ""
            for c in db["chats"]:
                chats_html += f"<div class='msg-user'>{c['msg']}</div>"
                if c.get("reply"): chats_html += f"<div class='msg-admin'>{c['reply']}</div>"
            
            html = f"""<html><head><title>پشتیبانی</title>{CSS}</head><body>{render_header(shop)}
                <div class="container" style="max-width:700px;"><div class="admin-box">
                    <h2 class="admin-title">پشتیبانی</h2>
                    <div class="chat-box" id='chat'>{chats_html if chats_html else '<p style="text-align:center;">پیامی وجود ندارد.</p>'}</div>
                    <form method='POST' action='/send_chat' class='flex-between'>
                        <input type='text' name='name' placeholder='نام شما' required style='width:30%;'>
                        <input type='text' name='msg' placeholder='پیام...' required style='flex:1;'>
                        <button type='submit' class='btn' style='width:auto;'>ارسال</button>
                    </form>
                    <script>document.getElementById('chat').scrollTop = document.getElementById('chat').scrollHeight;</script>
                </div></div></body></html>"""
            self.send_html(html)

        # --- پنل مدیریت ---
        elif path == "/admin":
            cookie = self.headers.get("Cookie", "")
            if "admin_auth=yes" not in cookie:
                html = f"""<html><head><title>ورود</title>{CSS}</head><body>
                    <div class="container" style="max-width:400px; margin-top:100px;"><div class="admin-box">
                        <h2 class="admin-title">ورود مدیر</h2>
                        <form method='POST' action='/login'>
                            <input type='password' name='password' placeholder='رمز عبور' required>
                            <button type='submit' class='btn'>ورود</button>
                        </form>
                    </div></div></body></html>"""
                return self.send_html(html)
            
            prods = "".join([f"<div class='flex-between' style='border-bottom:1px solid var(--border); padding:10px 0;'><span>{p['name']} (موجودی: {p['stock']})</span> <a href='/admin/del/{p['id']}' style='color:var(--danger);'>حذف</a></div>" for p in db["products"]])
            
            ords = ""
            for o in db["orders"]:
                img = f"<img src='{o['receipt']}' width='100' style='border-radius:5px; margin-top:10px;'>" if o.get("receipt") else ""
                btn = f"<a href='/admin/approve/{o['token']}' class='btn' style='margin-top:10px;'>✅ تایید و صدور کد رهگیری</a>" if o["status"] == "در انتظار تایید مدیر" else ""
                ords += f"<div style='background:var(--bg); padding:15px; border-radius:8px; margin-bottom:15px;'><b>کد: {o.get('tracking_code', '-')}</b> | {o['name']}<br>مبلغ: {o['total']:,} ({o['city']})<br>وضعیت: {o['status']}<br>{btn}{img}</div>"
            
            chats = ""
            for i, c in enumerate(db["chats"]):
                reply = f"<div style='color:var(--accent); margin-top:10px;'>پاسخ: {c['reply']}</div>" if c.get("reply") else f"<form method='POST' action='/admin/reply' style='display:flex; gap:10px; margin-top:10px;'><input type='hidden' name='idx' value='{i}'><input type='text' name='reply' placeholder='پاسخ...' required style='margin:0;'><button type='submit' class='btn' style='width:auto;'>ارسال</button></form>"
                chats += f"<div style='border:1px solid var(--border); padding:15px; border-radius:8px; margin-bottom:15px;'><b>{c['name']}:</b> {c['msg']} {reply}</div>"

            html = f"""<html><head><title>مدیریت</title>{CSS}</head><body>{render_header(shop)}
                <div class="container">
                    <div class="admin-box"><h2 class="admin-title">افزودن محصول</h2>
                        <form method='POST' action='/admin/add' enctype='multipart/form-data'>
                            <input type='text' name='name' placeholder='نام' required>
                            <input type='number' name='price' placeholder='قیمت' required>
                            <input type='number' name='stock' placeholder='موجودی' required>
                            <select name='category'><option>مردانه</option><option>زنانه</option><option>بچه گانه</option><option>اکسسوری</option></select>
                            <input type='file' name='img' accept='image/*' required>
                            <button type='submit' class='btn'>افزودن</button>
                        </form>
                        <div style='margin-top:20px;'>{prods}</div>
                    </div>
                    <div class="admin-box"><h2 class="admin-title">سفارش‌ها</h2>{ords if ords else '<p>سفارشی نیست.</p>'}</div>
                    <div class="admin-box"><h2 class="admin-title">چت‌ها</h2>{chats if chats else '<p>پیامی نیست.</p>'}</div>
                    <div class="admin-box"><h2 class="admin-title">تنظیمات</h2>
                        <form method='POST' action='/admin/settings'>
                            <input type='text' name='name' value='{db['settings']['shop_name']}' placeholder='نام شاپ'>
                            <input type='text' name='phone' value='{db['settings']['phone']}' placeholder='تلفن'>
                            <input type='text' name='card' value='{db['settings']['card']}' placeholder='شماره کارت'>
                            <input type='text' name='owner' value='{db['settings']['owner']}' placeholder='نام صاحب کارت'>
                            <input type='number' name='pin' value='{db['settings']['post_in']}' placeholder='پست داخل استان'>
                            <input type='number' name='pout' value='{db['settings']['post_out']}' placeholder='پست خارج استان'>
                            <button type='submit' class='btn'>ذخیره</button>
                        </form>
                    </div>
                </div></body></html>"""
            self.send_html(html)
        
        elif path.startswith("/admin/del/"):
            pid = path.split("/")[-1]
            db["products"] = [p for p in db["products"] if str(p["id"]) != pid]
            save_db(db)
            self.redirect("/admin")

        elif path.startswith("/admin/approve/"):
            token = path.split("/")[-1]
            for o in db["orders"]:
                if o["token"] == token:
                    o["status"] = "در حال پردازش"
                    o["tracking_code"] = str(uuid.uuid4().hex)[:6].upper()
            save_db(db)
            self.redirect("/admin")

    def do_POST(self):
        path = urlparse(self.path).path
        length = int(self.headers.get('Content-Length', 0))
        raw = self.rfile.read(length)
        db = load_db()

        if path == "/login":
            if parse_qs(raw.decode()).get("password", [""])[0] == ADMIN_PASSWORD:
                self.send_response(302)
                self.send_header("Location", "/admin")
                self.send_header("Set-Cookie", "admin_auth=yes; Path=/")
                self.end_headers()
            else:
                self.send_html("<div class='alert alert-danger'>رمز اشتباه است! <a href='/admin'>تلاش مجدد</a></div>")

        elif path == "/pay":
            data = parse_qs(raw.decode())
            cookie = self.headers.get("Cookie", "")
            cart = []
            if "cart=" in cookie:
                try: cart = json.loads(cookie.split("cart=")[1].split(";")[0])
                except: pass

            total = 0
            for pid in cart:
                p = next((x for x in db["products"] if str(x["id"]) == pid), None)
                if p: 
                    total += p["price"]
                    p["stock"] -= 1

            city = data.get("city", ["in"])[0]
            post = db["settings"]["post_in"] if city == "in" else db["settings"]["post_out"]
            
            token = uuid.uuid4().hex[:8]
            db["orders"].append({
                "token": token, "name": data["name"][0], "phone": data["phone"][0], 
                "address": data["address"][0], "total": total + post, 
                "city": "داخل استان" if city=="in" else "خارج استان", 
                "status": "در انتظار تایید مدیر", "tracking_code": "", "receipt": ""
            })
            save_db(db)
            self.redirect(f"/pay_info?token={token}")

        elif path == "/upload_receipt":
            boundary = self.headers.get('Content-Type').split("boundary=")[1].encode()
            parts = raw.split(b'--' + boundary)
            token, img = "", ""
            for x in parts:
                if b'filename="' in x:
                    h, _, body = x.partition(b'\r\n\r\n'); img = "data:image/jpeg;base64," + base64.b64encode(body.rstrip(b'\r\n')).decode()
                elif b'name="token"' in x:
                    h, _, body = x.partition(b'\r\n\r\n'); token = body.rstrip(b'\r\n').decode()
            
            for o in db["orders"]:
                if o["token"] == token: o["receipt"] = img
            save_db(db)
            
            self.send_response(302)
            self.send_header("Location", "/")
            self.send_header("Set-Cookie", "cart=; Max-Age=0; Path=/")
            self.end_headers()

        elif path == "/send_chat":
            data = parse_qs(raw.decode())
            db["chats"].append({"name": data["name"][0], "msg": data["msg"][0], "reply": ""})
            save_db(db)
            self.redirect("/chat")

        elif path == "/admin/add":
            boundary = self.headers.get('Content-Type').split("boundary=")[1].encode()
            parts = raw.split(b'--' + boundary)
            fd, img = {}, ""
            for x in parts:
                if b'filename="' in x:
                    h, _, body = x.partition(b'\r\n\r\n'); img = "data:image/jpeg;base64," + base64.b64encode(body.rstrip(b'\r\n')).decode()
                elif b'name="' in x:
                    h, _, body = x.partition(b'\r\n\r\n'); fd[h.split(b'name="')[1].split(b'"')[0].decode()] = body.rstrip(b'\r\n').decode('utf-8', errors='ignore')
            
            nid = max([p["id"] for p in db["products"]], default=0) + 1
            db["products"].append({
                "id": nid, "name": fd.get("name"), "price": int(fd.get("price")), 
                "stock": int(fd.get("stock")), "category": fd.get("category"), "img": img
            })
            save_db(db)
            self.redirect("/admin")

        elif path == "/admin/settings":
            data = parse_qs(raw.decode())
            db["settings"]["shop_name"] = data.get("name", [""])[0]
            db["settings"]["phone"] = data.get("phone", [""])[0]
            db["settings"]["card"] = data.get("card", [""])[0]
            db["settings"]["owner"] = data.get("owner", [""])[0]
            db["settings"]["post_in"] = int(data.get("pin", ["0"])[0])
            db["settings"]["post_out"] = int(data.get("pout", ["0"])[0])
            save_db(db)
            self.redirect("/admin")

        elif path == "/admin/reply":
            data = parse_qs(raw.decode())
            idx = int(data.get("idx", ["0"])[0])
            db["chats"][idx]["reply"] = data.get("reply", [""])[0]
            save_db(db)
            self.redirect("/admin")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Server running on port {port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
