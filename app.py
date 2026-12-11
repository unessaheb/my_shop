from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import json
import os
import uuid
import base64
import re

DB_FILE = "products.json"
CART_FILE = "cart.json"
ORDERS_FILE = "orders.json"
SETTINGS_FILE = "settings.json"
CHATS_FILE = "chats.json"
ADS_FILE = "ads.json"

ADMIN_PASSWORD = "unes123unes123##"

def load_data(file, default):
    if os.path.exists(file):
        try:
            with open(file, "r", encoding="utf-8") as f: return json.load(f)
        except: pass
    return default

def save_data(file, data):
    with open(file, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=4)

# مقادیر پیش‌فرض
if not os.path.exists(SETTINGS_FILE):
    save_data(SETTINGS_FILE, {"shop_name": "جورواجور", "phone": "09123456789", "address": "خیابان اصلی", "guide": "راهنمای خرید...", "post_price": "50000"})
if not os.path.exists(DB_FILE):
    save_data(DB_FILE, [])
if not os.path.exists(ORDERS_FILE):
    save_data(ORDERS_FILE, [])
if not os.path.exists(CHATS_FILE):
    save_data(CHATS_FILE, [])
if not os.path.exists(ADS_FILE):
    save_data(ADS_FILE, [])

SHOP_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{{SHOP_NAME}}</title>
<style>
:root { --wood: #8B5A2B; --pink: #FFB6C1; --cream: #FFFDD0; --dark: #4A3B32; }
body { font-family: Tahoma, sans-serif; background: var(--cream); margin: 0; color: var(--dark); }
.header { background: var(--wood); color: white; padding: 15px; display: flex; justify-content: space-between; align-items: center; }
.menu-btn { font-size: 26px; cursor: pointer; background: none; border: none; color: white; }
.menu-content { display: none; position: absolute; top: 60px; right: 10px; background: white; border-radius: 10px; padding: 10px; width: 200px; z-index: 10; box-shadow: 0 4px 10px rgba(0,0,0,0.2); }
.menu-content a { display: block; padding: 10px; text-decoration: none; color: var(--dark); border-bottom: 1px solid #eee; }
.container { max-width: 1000px; margin: 20px auto; padding: 0 15px; }
.categories { display: flex; gap: 10px; overflow-x: auto; margin-bottom: 20px; }
.categories a { padding: 10px 20px; background: white; color: var(--dark); text-decoration: none; border-radius: 20px; border: 1px solid var(--wood); font-weight: bold; }
.search-box { display: flex; gap: 10px; margin-bottom: 20px; }
.search-box input { flex: 1; padding: 12px; border-radius: 10px; border: 2px solid var(--wood); }
.search-box button { padding: 12px 20px; background: var(--wood); color: white; border: none; border-radius: 10px; cursor: pointer; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 20px; }
.card { background: white; padding: 15px; border-radius: 15px; text-align: center; }
.card img { width: 100%; height: 180px; object-fit: cover; border-radius: 10px; }
.btn { background: var(--wood); color: white; padding: 10px; text-decoration: none; border-radius: 8px; display: block; border: none; cursor: pointer; margin-top: 10px; }
</style>
<script>
function toggleMenu() { var x = document.getElementById("myMenu"); x.style.display = x.style.display === "block" ? "none" : "block"; }
function searchProducts() { var q = document.getElementById("searchInput").value.toLowerCase(); var c = document.getElementsByClassName("card"); for (var i = 0; i < c.length; i++) { c[i].style.display = c[i].innerText.toLowerCase().includes(q) ? "block" : "none"; } }
</script></head><body>
<div class="header"><h1>🛍️ {{SHOP_NAME}}</h1><button class="menu-btn" onclick="toggleMenu()">☰</button>
<div class="menu-content" id="myMenu"><a href="/">خانه</a><a href="/cart">🛒 سبد خرید</a><a href="/track">🔍 رهگیری</a><a href="/guide">📖 راهنما</a><a href="/contact">📞 ارتباط</a><a href="/chat">💬 چت</a><a href="/admin">⚙️ مدیر</a></div></div>
<div class="container">
<div class="search-box"><input type="text" id="searchInput" placeholder="جستجو..." onkeyup="searchProducts()"><button>جستجو</button></div>
<div class="categories"><a href="/">همه</a><a href="/?cat=مردانه">مردانه</a><a href="/?cat=زنانه">زنانه</a><a href="/?cat=بچه گانه">بچه گانه</a><a href="/?cat=اکسسوری">اکسسوری</a></div>
<div class="grid">{{PRODUCTS}}</div></div></body></html>
"""

CART_HTML = """
<html lang="fa" dir="rtl"><body style="font-family:Tahoma;background:#FFFDD0;padding:20px;color:#4A3B32;"><div style="max-width:600px;margin:auto;background:white;padding:20px;border-radius:15px;">
<h2>🛒 سبد خرید</h2>{{ITEMS}}<div style="font-size:20px;font-weight:bold;margin-top:20px;color:#8B5A2B;">جمع کل: {{TOTAL}} تومان</div>
<a href="/checkout" style="display:block;padding:15px;background:#8B5A2B;color:white;text-align:center;border-radius:8px;margin-top:20px;text-decoration:none;">ادامه و نهایی کردن</a></div></body></html>
"""

CHECKOUT_HTML = """
<html lang="fa" dir="rtl"><body style="font-family:Tahoma;background:#FFFDD0;padding:20px;color:#4A3B32;"><div style="max-width:600px;margin:auto;background:white;padding:20px;border-radius:15px;">
<h2>📝 تصفیه حساب</h2><p>هزینه پست: <b>{{POST_PRICE}} تومان</b></p>
<form method="POST" action="/checkout">
<input type="text" name="name" placeholder="نام" required style="width:100%;padding:10px;margin-bottom:10px;border-radius:5px;border:1px solid #ccc;">
<input type="text" name="phone" placeholder="تلفن" required style="width:100%;padding:10px;margin-bottom:10px;border-radius:5px;border:1px solid #ccc;">
<textarea name="address" placeholder="آدرس" required style="width:100%;padding:10px;margin-bottom:10px;border-radius:5px;border:1px solid #ccc;"></textarea>
<label><input type="radio" name="pay_method" value="پرداخت در محل" required> پرداخت در محل (فقط پست)</label><br>
<label><input type="radio" name="pay_method" value="پرداخت آنلاین" required> پرداخت آنلاین (پست + جنس)</label><br><br>
<button type="submit" style="width:100%;padding:15px;background:#8B5A2B;color:white;border:none;border-radius:8px;font-size:16px;cursor:pointer;">ثبت نهایی</button>
</form></div></body></html>
"""

LOGIN_HTML = """
<html lang="fa" dir="rtl"><body style="font-family:Tahoma;background:#4A3B32;text-align:center;padding:50px;"><div style="background:#FFFDD0;padding:30px;border-radius:15px;max-width:400px;margin:auto;"><h2>ورود مدیر</h2><form method="POST" action="/admin"><input type="password" name="password" placeholder="رمز" required style="width:100%;padding:12px;margin-bottom:10px;"><button type="submit" style="width:100%;padding:12px;background:#8B5A2B;color:white;border:none;border-radius:5px;">ورود</button></form></div></body></html>
"""

ADMIN_HTML = """
<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>پنل مدیریت</title>
<style>body{font-family:Tahoma;background:#4A3B32;color:white;margin:0;padding:20px;}.container{max-width:1000px;margin:auto;background:#FFFDD0;color:#4A3B32;padding:20px;border-radius:15px;}input,select,textarea{width:100%;padding:10px;margin-bottom:10px;border-radius:5px;border:1px solid #ccc;box-sizing:border-box;}.btn{background:#8B5A2B;color:white;padding:10px;border:none;border-radius:5px;cursor:pointer;width:100%;}.tab{display:none;}.tab.active{display:block;}.tab-btn{padding:10px;background:#ddd;border:none;border-radius:5px;cursor:pointer;margin-left:5px;}.tab-btn.active{background:#8B5A2B;color:white;}.order-box{background:#fff;padding:15px;margin-bottom:10px;border-radius:8px;border-right:5px solid #8B5A2B;}</style>
<script>function showTab(id){document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));document.querySelectorAll('.tab-btn').forEach(b=>b.classList.remove('active'));document.getElementById(id).classList.add('active');event.target.classList.add('active');}</script>
</head><body><div class="container"><h2>⚙️ پنل مدیریت</h2><a href="/" style="color:#8B5A2B;">مشاهده سایت</a><br><br>
<div><button class="tab-btn active" onclick="showTab('orders')">🧾 سفارش‌ها</button><button class="tab-btn" onclick="showTab('products')">📦 محصولات</button><button class="tab-btn" onclick="showTab('settings')">⚙️ تنظیمات</button><button class="tab-btn" onclick="showTab('chats')">💬 چت‌ها</button></div>

<div id="orders" class="tab active"><h3>سفارش‌ها و کدهای رهگیری</h3>{{ORDERS}}</div>

<div id="products" class="tab"><h3>افزودن محصول</h3>
<form method="POST" action="/add_product" enctype="multipart/form-data">
<input type="text" name="name" placeholder="نام" required>
<input type="number" name="price" placeholder="قیمت (عدد)" required>
<select name="category"><option>مردانه</option><option>زنانه</option><option>بچه گانه</option><option>اکسسوری</option></select>
<input type="text" name="desc" placeholder="توضیحات" required>
<input type="file" name="image" accept="image/*" required>
<button type="submit" class="btn">افزودن</button>
</form>
<h3>محصولات</h3><table border="1" style="width:100%;">{{ROWS}}</table></div>

<div id="settings" class="tab"><h3>تنظیمات</h3>
<form method="POST" action="/update_settings">
<input type="text" name="shop_name" value="{{SHOP_NAME}}" placeholder="نام شاپ">
<input type="text" name="phone" value="{{PHONE}}" placeholder="شماره تماس">
<input type="text" name="address" value="{{ADDRESS}}" placeholder="آدرس">
<input type="number" name="post_price" value="{{POST_PRICE}}" placeholder="هزینه پست">
<textarea name="guide" rows="5">{{GUIDE}}</textarea>
<button type="submit" class="btn">ذخیره</button>
</form></div>

<div id="chats" class="tab"><h3>چت مشتریان</h3>{{CHATS}}</div>

</div></body></html>
"""

TRACK_HTML = """
<html lang="fa" dir="rtl"><body style="font-family:Tahoma;background:#FFFDD0;text-align:center;padding:50px;color:#4A3B32;"><div style="max-width:500px;margin:auto;background:white;padding:20px;border-radius:15px;"><h2>🔍 رهگیری</h2><form method="GET" action="/track"><input type="text" name="code" placeholder="کد رهگیری" required style="width:100%;padding:12px;margin-bottom:10px;"><button type="submit" style="width:100%;padding:12px;background:#8B5A2B;color:white;border:none;border-radius:8px;">رهگیری</button></form><div style="background:#FFB6C1;padding:20px;border-radius:10px;margin-top:20px;">{{RESULT}}</div><br><a href="/">بازگشت</a></div></body></html>
"""

CHAT_HTML = """
<html lang="fa" dir="rtl"><body style="font-family:Tahoma;background:#FFFDD0;padding:20px;color:#4A3B32;"><div style="max-width:500px;margin:auto;background:white;padding:20px;border-radius:15px;"><h2>💬 چت با ادمین</h2>
<form method="POST" action="/send_chat"><input type="text" name="name" placeholder="نام" required style="width:100%;padding:10px;margin-bottom:10px;"><textarea name="message" placeholder="پیام..." required style="width:100%;padding:10px;margin-bottom:10px;"></textarea><button type="submit" style="width:100%;padding:12px;background:#8B5A2B;color:white;border:none;border-radius:8px;">ارسال</button></form></div></body></html>
"""

class Handler(BaseHTTPRequestHandler):
    def send(self, code, text, ctype="text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(text.encode('utf-8'))))
        self.end_headers()
        self.wfile.write(text.encode('utf-8'))

    def cookie(self, name):
        for c in self.headers.get('Cookie', '').split(';'):
            if name in c: return c.split('=')[1].strip()
        return None

    def do_GET(self):
        p = urlparse(self.path).path
        q = parse_qs(urlparse(self.path).query)

        if p == "/":
            st = load_data(SETTINGS_FILE, {})
            prods = load_data(DB_FILE, [])
            cat = q.get("cat", [""])[0]
            if cat: prods = [x for x in prods if x.get("category") == cat]
            
            cards = ""
            for x in prods:
                img = x.get("image_base64", "https://via.placeholder.com/300")
                cards += f'<div class="card"><img src="{img}"><h3>{x["name"]}</h3><div>کد: {x["p_code"]}</div><p>{x["desc"]}</p><span style="color:#ec4899;font-weight:bold;">{x["price"]:,} تومان</span><a href="/add_to_cart?id={x["id"]}" class="btn">افزودن به سبد</a></div>'
            self.send(200, SHOP_HTML.replace("{{SHOP_NAME}}", st.get("shop_name", "")).replace("{{PRODUCTS}}", cards))

        elif p == "/add_to_cart":
            p_id = q.get("id", [""])[0]
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            cart.append(p_id)
            self.send_response(302)
            self.send_header("Location", "/cart")
            self.send_header("Set-Cookie", f"cart={json.dumps(cart)}")
            self.end_headers()

        elif p == "/cart":
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            prods = load_data(DB_FILE, [])
            items_html, total = "", 0
            for cid in cart:
                item = next((x for x in prods if str(x["id"]) == cid), None)
                if item:
                    items_html += f'<div style="border-bottom:1px solid #eee;padding:10px 0;">{item["name"]} - {item["price"]:,} تومان</div>'
                    total += item["price"]
            if not items_html: items_html = "<p>سبد خالی است.</p>"
            self.send(200, CART_HTML.replace("{{ITEMS}}", items_html).replace("{{TOTAL}}", f"{total:,}"))

        elif p == "/checkout":
            st = load_data(SETTINGS_FILE, {})
            self.send(200, CHECKOUT_HTML.replace("{{POST_PRICE}}", f"{int(st.get('post_price', 0)):,}"))

        elif p == "/track":
            code = q.get("code", [""])[0]
            ords = load_data(ORDERS_FILE, [])
            f = next((o for o in ords if o["tracking_code"] == code), None)
            res = f"وضعیت: <b>{f['status']}</b><br><br><i>منتظر پاسخ ادمین باشید.</i>" if f else "کد نامعتبر!"
            self.send(200, TRACK_HTML.replace("{{RESULT}}", res))

        elif p == "/admin":
            if self.cookie("admin") == "yes":
                st = load_data(SETTINGS_FILE, {})
                prods = load_data(DB_FILE, [])
                ords = load_data(ORDERS_FILE, [])
                
                rows = "".join(f"<tr><td>{x['p_code']}</td><td>{x['name']}</td><td>{x['price']:,}</td><td>{x['category']}</td><td><a href='/delete/{x['id']}'>حذف</a></td></tr>" for x in prods)
                
                sts = ["در حال پردازش", "در حال ارسال", "تحویل شده", "لغو شده"]
                ohtml = ""
                for o in ords:
                    opts = "".join(f'<option value="{s}" {"selected" if s == o["status"] else ""}>{s}</option>' for s in sts)
                    ohtml += f'<div class="order-box"><b>کد: {o["tracking_code"]}</b><br>{o["name"]} - {o["phone"]}<br>{o["address"]}<br>روش: {o["pay_method"]}<br>جنس: {o["total_price"]:,} | پست: {o["post_price"]:,}<form method="GET" action="/update_order/{o["tracking_code"]}"><select name="status" onchange="this.form.submit()">{opts}</select></form></div>'
                if not ohtml: ohtml = "<p>سفارشی نیست.</p>"
                
                chats = load_data(CHATS_FILE, [])
                chtml = "".join(f"<div style='background:#FFB6C1;padding:10px;margin-bottom:5px;'><b>{c['name']}:</b> {c['msg']}<br>{f'<b>پاسخ:</b> {c['reply']}' if c.get('reply') else f'<form method=POST action=/reply_chat><input type=hidden name=idx value={i}><input name=reply placeholder=پاسخ...><button>ارسال</button></form>'}</div>" for i, c in enumerate(chats))
                if not chtml: chtml = "<p>چتی نیست.</p>"

                html = ADMIN_HTML.replace("{{ORDERS}}", ohtml).replace("{{ROWS}}", rows).replace("{{CHATS}}", chtml)
                for k, v in st.items(): html = html.replace(f"{{{{{k.upper()}}}}}", str(v))
                self.send(200, html)
            else: self.send(200, LOGIN_HTML)

        elif p.startswith("/delete/"):
            p_id = p.split("/")[-1]
            prods = [x for x in load_data(DB_FILE, []) if str(x["id"]) != p_id]
            save_data(DB_FILE, prods)
            self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()

        elif p.startswith("/update_order/"):
            code = p.split("/")[-1]
            ords = load_data(ORDERS_FILE, [])
            for o in ords:
                if o["tracking_code"] == code: o["status"] = q.get("status", [""])[0]
            save_data(ORDERS_FILE, ords)
            self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()
            
        elif p == "/guide":
            self.send(200, f"<html><body style='text-align:center;padding:50px;font-family:Tahoma;background:#FFFDD0;'><h2>راهنمای خرید</h2><p>{load_data(SETTINGS_FILE,{}).get('guide','')}</p><a href='/'>بازگشت</a></body></html>")
        elif p == "/contact":
            st = load_data(SETTINGS_FILE, {})
            self.send(200, f"<html><body style='text-align:center;padding:50px;font-family:Tahoma;background:#FFFDD0;'><h2>ارتباط با ما</h2><p>تلفن: {st.get('phone','')}</p><p>آدرس: {st.get('address','')}</p><a href='/'>بازگشت</a></body></html>")
        elif p == "/chat":
            self.send(200, CHAT_HTML)

    def do_POST(self):
        p = urlparse(self.path).path
        raw = self.rfile.read(int(self.headers.get('Content-Length', 0)))

        if p == "/admin":
            if parse_qs(raw.decode()).get("password", [""])[0] == ADMIN_PASSWORD:
                self.send_response(302); self.send_header("Location", "/admin"); self.send_header("Set-Cookie", "admin=yes"); self.end_headers()
            else: self.send(200, LOGIN_HTML.replace("</form>", "<p style='color:red'>رمز اشتباه!</p></form>"))

        elif p == "/add_product":
            b = self.headers.get('Content-Type').split("boundary=")[1].encode()
            parts = raw.split(b'--' + b)
            fd, img = {}, ""
            for x in parts:
                if b'filename="' in x:
                    h, _, body = x.partition(b'\r\n\r\n'); img = "data:image/jpeg;base64," + base64.b64encode(body.rstrip(b'\r\n')).decode()
                elif b'name="' in x:
                    h, _, body = x.partition(b'\r\n\r\n'); n = h.split(b'name="')[1].split(b'"')[0].decode(); fd[n] = body.rstrip(b'\r\n').decode('utf-8', errors='ignore')
            
            prods = load_data(DB_FILE, [])
            new_id = max([x["id"] for x in prods], default=0) + 1
            prods.append({"id": new_id, "p_code": f"J-{new_id+1000}", "name": fd.get("name"), "price": int(fd.get("price")), "desc": fd.get("desc"), "category": fd.get("category"), "image_base64": img})
            save_data(DB_FILE, prods)
            self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()

        elif p == "/update_settings":
            d = parse_qs(raw.decode())
            save_data(SETTINGS_FILE, {"shop_name": d.get("shop_name", [""])[0], "phone": d.get("phone", [""])[0], "address": d.get("address", [""])[0], "post_price": d.get("post_price", [""])[0], "guide": d.get("guide", [""])[0]})
            self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()

        elif p == "/checkout":
            d = parse_qs(raw.decode())
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            prods, total = load_data(DB_FILE, []), 0
            for cid in cart:
                item = next((x for x in prods if str(x["id"]) == cid), None)
                if item: total += item["price"]
            
            code = str(uuid.uuid4().hex)[:6].upper()
            ords = load_data(ORDERS_FILE, [])
            ords.append({"tracking_code": code, "name": d.get("name", [""])[0], "phone": d.get("phone", [""])[0], "address": d.get("address", [""])[0], "pay_method": d.get("pay_method", [""])[0], "total_price": total, "post_price": int(load_data(SETTINGS_FILE, {}).get("post_price", 0)), "status": "در حال پردازش"})
            save_data(ORDERS_FILE, ords)
            
            msg = f"<html><body style='text-align:center;padding:50px;font-family:Tahoma;background:#FFFDD0;'><h1>✅ سفارش ثبت شد!</h1><p>کد رهگیری شما:</p><h2 style='color:#8B5A2B;'>{code}</h2><p>مشخصات و نحوه پرداخت برای ادمین ارسال شد.</p><p>برای دیدن وضعیت، منتظر پاسخ ادمین باشید.</p><a href='/'>بازگشت</a></body></html>"
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Set-Cookie", "cart=; Max-Age=0"); self.end_headers()
            self.wfile.write(msg.encode('utf-8'))

        elif p == "/send_chat":
            d = parse_qs(raw.decode())
            chats = load_data(CHATS_FILE, [])
            chats.append({"name": d.get("name", [""])[0], "msg": d.get("message", [""])[0], "reply": ""})
            save_data(CHATS_FILE, chats)
            self.send(200, f"<html><body style='text-align:center;padding:50px;font-family:Tahoma;'><h2>پیام ارسال شد ✅</h2><a href='/'>بازگشت</a></body></html>")

        elif p == "/reply_chat":
            d = parse_qs(raw.decode())
            chats = load_data(CHATS_FILE, [])
            chats[int(d.get("idx", [""])[0])]["reply"] = d.get("reply", [""])[0]
            save_data(CHATS_FILE, chats)
            self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
