from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import json
import os
import uuid
import base64
import urllib.parse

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

if not os.path.exists(SETTINGS_FILE):
    save_data(SETTINGS_FILE, {"shop_name": "جورواجور", "phone": "09123456789", "address": "خیابان اصلی", "guide": "راهنمای خرید...", "post_price": "50000"})
if not os.path.exists(DB_FILE): save_data(DB_FILE, [])
if not os.path.exists(ORDERS_FILE): save_data(ORDERS_FILE, [])
if not os.path.exists(CHATS_FILE): save_data(CHATS_FILE, [])

# CSS مشترک برای زیبایی
BASE_CSS = """
<style>
:root { --wood: #A67B5B; --pink: #F8BBD0; --cream: #FFF9F0; --dark: #5D4037; }
body { font-family: 'Vazirmatn', Tahoma, sans-serif; background: var(--cream); margin: 0; color: var(--dark); line-height: 1.6; }
.header { background: var(--wood); color: white; padding: 15px 20px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
.header h1 { margin: 0; font-size: 24px; font-weight: bold; }
.menu-btn { font-size: 28px; cursor: pointer; background: none; border: none; color: white; }
.menu-content { display: none; position: absolute; top: 65px; right: 20px; background: white; border-radius: 12px; padding: 15px; width: 220px; z-index: 100; box-shadow: 0 8px 20px rgba(0,0,0,0.15); }
.menu-content a { display: block; padding: 12px; text-decoration: none; color: var(--dark); border-bottom: 1px solid #f0f0f0; transition: 0.2s; border-radius: 8px; }
.menu-content a:hover { background: var(--pink); color: white; }
.container { max-width: 1000px; margin: 30px auto; padding: 0 20px; }
.btn { background: var(--wood); color: white; padding: 12px 20px; text-decoration: none; border-radius: 8px; display: inline-block; border: none; cursor: pointer; font-size: 16px; transition: 0.2s; }
.btn:hover { background: var(--dark); }
.card { background: white; padding: 20px; border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); text-align: center; transition: 0.3s; }
.card:hover { transform: translateY(-5px); box-shadow: 0 8px 25px rgba(0,0,0,0.1); }
.card img { width: 100%; height: 200px; object-fit: cover; border-radius: 12px; margin-bottom: 15px; }
input, select, textarea { width: 100%; padding: 14px; margin-bottom: 15px; border-radius: 8px; border: 1px solid #ddd; box-sizing: border-box; font-family: inherit; font-size: 15px; }
</style>
"""

SHOP_HTML = f"""<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>{{{{SHOP_NAME}}}}</title>{BASE_CSS}
<style>
.categories {{ display: flex; gap: 12px; overflow-x: auto; margin-bottom: 25px; padding-bottom: 10px; }}
.categories a {{ padding: 10px 20px; background: white; color: var(--dark); text-decoration: none; border-radius: 25px; border: 1px solid var(--wood); font-weight: bold; white-space: nowrap; }}
.categories a:hover {{ background: var(--wood); color: white; }}
.search-box {{ display: flex; gap: 10px; margin-bottom: 25px; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 25px; }}
.price {{ color: #ec4899; font-weight: bold; font-size: 20px; display: block; margin: 10px 0; }}
</style>
<script>
function toggleMenu() {{ var x = document.getElementById("myMenu"); x.style.display = x.style.display === "block" ? "none" : "block"; }}
function searchProducts() {{ var q = document.getElementById("searchInput").value.toLowerCase(); var c = document.getElementsByClassName("card"); for (var i = 0; i < c.length; i++) {{ c[i].style.display = c[i].innerText.toLowerCase().includes(q) ? "block" : "none"; }} }}
</script></head><body>
<div class="header"><h1>🛍️ {{{{SHOP_NAME}}}}</h1><button class="menu-btn" onclick="toggleMenu()">☰</button>
<div class="menu-content" id="myMenu"><a href="/">خانه</a><a href="/cart">🛒 سبد خرید</a><a href="/track">🔍 رهگیری</a><a href="/guide">📖 راهنما</a><a href="/contact">📞 ارتباط</a><a href="/chat">💬 چت با پشتیبانی</a><a href="/admin">⚙️ مدیر</a></div></div>
<div class="container">
<div class="search-box"><input type="text" id="searchInput" placeholder="جستجو..." onkeyup="searchProducts()"><button class="btn" style="width:100px;">جستجو</button></div>
<div class="categories"><a href="/">همه</a><a href="/?cat=مردانه">مردانه</a><a href="/?cat=زنانه">زنانه</a><a href="/?cat=بچه گانه">بچه گانه</a><a href="/?cat=اکسسوری">اکسسوری</a></div>
<div class="grid">{{{{PRODUCTS}}}}</div></div></body></html>"""

CART_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}</head><body><div class="container" style="max-width:700px;"><h2>🛒 سبد خرید</h2>
<div style="background:white;padding:20px;border-radius:16px;">{{{{ITEMS}}}}</div>
<div style="font-size:24px;font-weight:bold;margin-top:20px;color:var(--wood);text-align:left;">جمع کل: {{{{TOTAL}}}} تومان</div>
<div style="display:flex;gap:10px;margin-top:20px;"><a href="/" class="btn" style="background:#ccc;color:#333;">بازگشت</a><a href="/checkout" class="btn" style="flex:1;text-align:center;">ادامه و نهایی کردن</a></div></div></body></html>"""

CHECKOUT_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}</head><body><div class="container" style="max-width:600px;"><h2>📝 تصفیه حساب</h2>
<form method="POST" action="/pay" style="background:white;padding:25px;border-radius:16px;">
<input type="text" name="name" placeholder="نام و نام خانوادگی" required>
<input type="text" name="phone" placeholder="شماره تماس" required>
<input type="text" name="address" placeholder="آدرس کامل پستی" required>
<select name="city" required><option value="">استان/شهر را انتخاب کنید</option><option value="50000">تهران (۵۰,۰۰۰ تومان)</option><option value="70000">شیراز (۷۰,۰۰۰ تومان)</option><option value="80000">سایر شهرها (۸۰,۰۰۰ تومان)</option></select>
<button type="submit" class="btn" style="width:100%;font-size:18px;">پرداخت و ثبت سفارش</button>
</form></div></body></html>"""

PAY_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}</head><body style="text-align:center;padding-top:50px;">
<div style="background:white;padding:40px;border-radius:20px;max-width:400px;margin:auto;box-shadow:0 10px 30px rgba(0,0,0,0.1);">
<h2 style="color:var(--wood);">🔒 درگاه پرداخت امن</h2><p>مبلغ قابل پرداخت: <b style="font-size:24px;">{{{{AMOUNT}}}} تومان</b></p>
<div style="border:2px dashed #ccc;padding:20px;border-radius:10px;margin:20px 0;"><p>شبیه‌ساز درگاه بانکی</p><input type="text" placeholder="شماره کارت" style="text-align:center;"></div>
<form method="POST" action="/verify_payment"><input type="hidden" name="token" value="{{{{TOKEN}}}}"><button type="submit" class="btn" style="width:100%;font-size:18px;">پرداخت موفق</button></form>
<a href="/cart" style="color:red;display:block;margin-top:15px;text-decoration:none;">انصراف از خرید</a></div></body></html>"""

LOGIN_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}</head><body style="text-align:center;padding-top:100px;"><div style="background:white;padding:40px;border-radius:20px;max-width:400px;margin:auto;"><h2>ورود مدیر</h2><form method="POST" action="/admin"><input type="password" name="password" placeholder="رمز" required><button type="submit" class="btn" style="width:100%;">ورود</button></form></div></body></html>"""

ADMIN_HTML = f"""<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}
<style>
.tab{{display:none;}}.tab.active{{display:block;}}.tab-btn{{padding:10px 15px;background:#f0f0f0;border:none;border-radius:8px;cursor:pointer;margin-left:5px;font-weight:bold;color:var(--dark);}}.tab-btn.active{{background:var(--wood);color:white;}}.order-box{{background:#fff;padding:15px;margin-bottom:15px;border-radius:12px;border-right:5px solid var(--wood);}}
</style>
<script>function showTab(id){{document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));document.querySelectorAll('.tab-btn').forEach(b=>b.classList.remove('active'));document.getElementById(id).classList.add('active');event.target.classList.add('active');}}</script>
</head><body><div class="container"><div style="display:flex;justify-content:space-between;"><h2>⚙️ مدیریت</h2><a href="/" class="btn" style="padding:8px;">مشاهده سایت</a></div>
<div style="margin-bottom:20px;margin-top:20px;"><button class="tab-btn active" onclick="showTab('orders')">🧾 سفارش‌ها</button><button class="tab-btn" onclick="showTab('products')">📦 محصولات</button><button class="tab-btn" onclick="showTab('settings')">⚙️ تنظیمات</button><button class="tab-btn" onclick="showTab('chats')">💬 چت‌ها</button></div>

<div id="orders" class="tab active"><h3>سفارش‌ها</h3>{{{{ORDERS}}}}</div>

<div id="products" class="tab"><h3>افزودن محصول</h3>
<form method="POST" action="/add_product" enctype="multipart/form-data">
<input type="text" name="name" placeholder="نام" required><input type="number" name="price" placeholder="قیمت" required><input type="number" name="stock" placeholder="موجودی" required>
<select name="category"><option>مردانه</option><option>زنانه</option><option>بچه گانه</option><option>اکسسوری</option></select>
<input type="text" name="desc" placeholder="توضیحات" required><input type="file" name="image" accept="image/*" required><button type="submit" class="btn">افزودن</button>
</form>
<h3>محصولات</h3><table style="width:100%;background:white;border-radius:10px;border-collapse:collapse;"><tr style="background:#eee;"><th>کد</th><th>نام</th><th>قیمت</th><th>موجودی</th><th>عملیات</th></tr>{{{{ROWS}}}}</table></div>

<div id="settings" class="tab"><h3>تنظیمات</h3><form method="POST" action="/update_settings" style="background:white;padding:20px;border-radius:10px;">
<input type="text" name="shop_name" value="{{{{SHOP_NAME}}}}"><input type="text" name="phone" value="{{{{PHONE}}}}"><input type="text" name="address" value="{{{{ADDRESS}}}}">
<textarea name="guide" rows="5">{{{{GUIDE}}}}</textarea><button type="submit" class="btn" style="width:100%;">ذخیره</button></form></div>

<div id="chats" class="tab"><h3>چت‌ها</h3>{{{{CHATS}}}}</div></div></body></html>"""

TRACK_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}</head><body><div class="container" style="max-width:500px;text-align:center;"><h2>🔍 رهگیری سفارش</h2><form method="GET" action="/track" style="background:white;padding:20px;border-radius:16px;"><input type="text" name="code" placeholder="کد رهگیری" required><button type="submit" class="btn" style="width:100%;">رهگیری</button></form><div style="background:var(--pink);padding:20px;border-radius:12px;margin-top:20px;">{{{{RESULT}}}}</div><a href="/" style="display:block;margin-top:20px;color:var(--dark);">بازگشت</a></div></body></html>"""

CHAT_HTML = f"""<html lang="fa" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">{BASE_CSS}
<style>.msg-box{{background:white;border-radius:16px;padding:20px;height:400px;overflow-y:auto;display:flex;flex-direction:column;gap:10px;}}.msg-user{{background:var(--pink);padding:12px 18px;border-radius:15px 15px 0 15px;align-self:flex-end;max-width:80%;}}.msg-admin{{background:#f1f1f1;padding:12px 18px;border-radius:15px 15px 15px 0;align-self:flex-start;max-width:80%;}}</style>
</head><body><div class="container" style="max-width:600px;"><h2>💬 پشتیبانی</h2>
<div class="msg-box" id="chat-box">{{{{MESSAGES}}}}</div>
<form method="POST" action="/send_chat" style="display:flex;gap:10px;margin-top:15px;"><input type="text" name="name" placeholder="نام شما" required style="width:30%;"><input type="text" name="message" placeholder="پیام..." required style="flex:1;"><button type="submit" class="btn">ارسال</button></form>
<a href="/" style="display:block;margin-top:20px;color:var(--dark);text-align:center;">بازگشت</a></div><script>document.getElementById('chat-box').scrollTop = document.getElementById('chat-box').scrollHeight;</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def send(self, code, text, ctype="text/html; charset=utf-8"):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(text.encode('utf-8')))); self.end_headers(); self.wfile.write(text.encode('utf-8'))

    def cookie(self, name):
        for c in self.headers.get('Cookie', '').split(';'):
            if name in c: return c.split('=')[1].strip()
        return None

    def do_GET(self):
        p = urlparse(self.path).path
        q = parse_qs(urlparse(self.path).query)

        if p == "/":
            st = load_data(SETTINGS_FILE, {}); prods = load_data(DB_FILE, [])
            cat = q.get("cat", [""])[0]
            if cat: prods = [x for x in prods if x.get("category") == cat]
            cards = "".join(f'<div class="card"><img src="{x.get("image_base64","")}"><h3>{x["name"]}</h3><p style="color:#888;font-size:12px;">کد: {x["p_code"]}</p><span class="price">{x["price"]:,}</span><a href="/add_to_cart?id={x["id"]}" class="btn" style="width:100%;">افزودن به سبد</a></div>' for x in prods if x.get("stock", 1) > 0)
            self.send(200, SHOP_HTML.replace("{{SHOP_NAME}}", st.get("shop_name","")).replace("{{PRODUCTS}}", cards))

        elif p == "/add_to_cart":
            p_id = q.get("id", [""])[0]
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            cart.append(p_id)
            self.send_response(302); self.send_header("Location", "/cart"); self.send_header("Set-Cookie", f"cart={json.dumps(cart)}"); self.end_headers()

        elif p == "/remove_from_cart":
            p_id = q.get("id", [""])[0]
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            if p_id in cart: cart.remove(p_id)
            self.send_response(302); self.send_header("Location", "/cart"); self.send_header("Set-Cookie", f"cart={json.dumps(cart)}"); self.end_headers()

        elif p == "/cart":
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            prods = load_data(DB_FILE, [])
            items, total = "", 0
            for cid in cart:
                item = next((x for x in prods if str(x["id"]) == cid), None)
                if item:
                    items += f'<div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #eee;padding:15px 0;"><div><b>{item["name"]}</b><br><span style="color:var(--wood);">{item["price"]:,} تومان</span></div><a href="/remove_from_cart?id={item["id"]}" style="color:red;text-decoration:none;font-size:14px;">حذف 🗑️</a></div>'
                    total += item["price"]
            self.send(200, CART_HTML.replace("{{ITEMS}}", items if items else "<p>سبد خالی است.</p>").replace("{{TOTAL}}", f"{total:,}"))

        elif p == "/checkout":
            self.send(200, CHECKOUT_HTML)
            
        elif p == "/track":
            code = q.get("code", [""])[0]
            ords = load_data(ORDERS_FILE, [])
            f = next((o for o in ords if o["tracking_code"] == code), None)
            res = f"وضعیت: <b>{f['status']}</b><br><br><i>منتظر پاسخ ادمین باشید.</i>" if f else "کد نامعتبر!"
            self.send(200, TRACK_HTML.replace("{{RESULT}}", res))

        elif p == "/admin":
            if self.cookie("admin") == "yes":
                st = load_data(SETTINGS_FILE, {}); prods = load_data(DB_FILE, []); ords = load_data(ORDERS_FILE, []); chats = load_data(CHATS_FILE, [])
                rows = "".join(f"<tr><td>{x['p_code']}</td><td>{x['name']}</td><td>{x['price']:,}</td><td>{x.get('stock',0)}</td><td><a href='/edit_stock/{x['id']}' style='color:blue;'>ویرایش موجودی</a> | <a href='/delete/{x['id']}' style='color:red;'>حذف</a></td></tr>" for x in prods)
                sts = ["در حال پردازش", "در حال ارسال", "تحویل شده", "لغو شده"]
                ohtml = "".join(f'<div class="order-box"><b>کد: {o["tracking_code"]}</b><br>{o["name"]} - {o["phone"]}<br>{o["address"]}<br>جنس: {o["total_price"]:,} | پست: {o["post_price"]:,}<form method="GET" action="/update_order/{o["tracking_code"]}"><select name="status" onchange="this.form.submit()">{"".join(f"<option value={repr(s)} {repr('selected' if s==o['status'] else '')}>{s}</option>" for s in sts)}</select></form></div>' for o in ords)
                chtml = "".join(f"<div style='background:#fff;padding:10px;margin-bottom:5px;border-radius:5px;'><b>{c['name']}:</b> {c['msg']}<br>{f'<b>پاسخ:</b> {c['reply']}' if c.get('reply') else f'<form method=POST action=/reply_chat><input type=hidden name=idx value={i}><input name=reply placeholder=پاسخ...><button>ارسال</button></form>'}</div>" for i, c in enumerate(chats))
                html = ADMIN_HTML.replace("{{ORDERS}}", ohtml or "<p>سفارشی نیست.</p>").replace("{{ROWS}}", rows).replace("{{CHATS}}", chtml or "<p>چتی نیست.</p>")
                for k, v in st.items(): html = html.replace(f"{{{{{k.upper()}}}}}", str(v))
                self.send(200, html)
            else: self.send(200, LOGIN_HTML)
        
        elif p == "/chat":
            chats = load_data(CHATS_FILE, [])
            msgs = "".join(f'<div class="msg-user">{c["msg"]}</div>' + (f'<div class="msg-admin">{c["reply"]}</div>' if c.get("reply") else "") for c in chats)
            self.send(200, CHAT_HTML.replace("{{MESSAGES}}", msgs or "<p style='text-align:center;color:#888;'>پیامی وجود ندارد. اولین پیام را بفرستید!</p>"))

        elif p.startswith("/edit_stock/"):
            p_id = p.split("/")[-1]
            self.send(200, f"<html><body style='text-align:center;padding:50px;font-family:Tahoma;'><h2>ویرایش موجودی</h2><form method='POST' action='/update_stock/{p_id}'><input type='number' name='stock' placeholder='موجودی جدید' required><button type='submit' style='padding:10px;'>ذخیره</button></form></body></html>")
            
        elif p.startswith("/delete/"):
            p_id = p.split("/")[-1]
            save_data(DB_FILE, [x for x in load_data(DB_FILE, []) if str(x["id"]) != p_id])
            self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()
            
        elif p.startswith("/update_order/"):
            code = p.split("/")[-1]
            ords = load_data(ORDERS_FILE, [])
            for o in ords:
                if o["tracking_code"] == code: o["status"] = q.get("status", [""])[0]
            save_data(ORDERS_FILE, ords)
            self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()

    def do_POST(self):
        p = urlparse(self.path).path
        raw = self.rfile.read(int(self.headers.get('Content-Length', 0)))

        if p == "/admin":
            if parse_qs(raw.decode()).get("password", [""])[0] == ADMIN_PASSWORD:
                self.send_response(302); self.send_header("Location", "/admin"); self.send_header("Set-Cookie", "admin=yes"); self.end_headers()
            else: self.send(200, LOGIN_HTML.replace("</form>", "<p style='color:red'>رمز اشتباه!</p></form>"))

        elif p == "/add_product":
            b = self.headers.get('Content-Type').split("boundary=")[1].encode(); parts = raw.split(b'--' + b); fd, img = {}, ""
            for x in parts:
                if b'filename="' in x: h, _, body = x.partition(b'\r\n\r\n'); img = "data:image/jpeg;base64," + base64.b64encode(body.rstrip(b'\r\n')).decode()
                elif b'name="' in x: h, _, body = x.partition(b'\r\n\r\n'); fd[h.split(b'name="')[1].split(b'"')[0].decode()] = body.rstrip(b'\r\n').decode('utf-8', errors='ignore')
            prods = load_data(DB_FILE, []); new_id = max([x["id"] for x in prods], default=0) + 1
            prods.append({"id": new_id, "p_code": f"J-{new_id+1000}", "name": fd.get("name"), "price": int(fd.get("price")), "desc": fd.get("desc"), "category": fd.get("category"), "stock": int(fd.get("stock")), "image_base64": img})
            save_data(DB_FILE, prods); self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()

        elif p == "/update_settings":
            d = parse_qs(raw.decode()); save_data(SETTINGS_FILE, {k: d.get(k, [""])[0] for k in ["shop_name", "phone", "address", "guide"]})
            self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()

        elif p == "/pay":
            d = parse_qs(raw.decode())
            try: cart = json.loads(self.cookie("cart") or "[]")
            except: cart = []
            prods = load_data(DB_FILE, []); total = 0; new_prods = []
            for x in prods:
                qty = cart.count(str(x["id"]))
                if qty > 0: total += x["price"] * qty; x["stock"] -= qty
                new_prods.append(x)
            save_data(DB_FILE, new_prods)
            
            post_price = int(d.get("city", ["0"])[0])
            token = str(uuid.uuid4().hex)[:10]
            ords = load_data(ORDERS_FILE, [])
            ords.append({"token": token, "name": d.get("name")[0], "phone": d.get("phone")[0], "address": d.get("address")[0], "total_price": total, "post_price": post_price, "status": "در حال پردازش", "tracking_code": ""})
            save_data(ORDERS_FILE, ords)
            self.send(200, PAY_HTML.replace("{{AMOUNT}}", f"{total+post_price:,}").replace("{{TOKEN}}", token))

        elif p == "/verify_payment":
            token = parse_qs(raw.decode()).get("token", [""])[0]
            ords = load_data(ORDERS_FILE, [])
            for o in ords:
                if o["token"] == token: o["tracking_code"] = str(uuid.uuid4().hex)[:6].upper(); code = o["tracking_code"]
            save_data(ORDERS_FILE, ords)
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Set-Cookie", "cart=; Max-Age=0"); self.end_headers()
            self.wfile.write(f"<html><body style='text-align:center;padding:50px;font-family:Tahoma;background:#FFF9F0;'><h1>✅ پرداخت موفق!</h1><p>کد رهگیری شما:</p><h2 style='color:#A67B5B;'>{code}</h2><a href='/'>بازگشت</a></body></html>".encode())

        elif p == "/send_chat":
            d = parse_qs(raw.decode()); chats = load_data(CHATS_FILE, [])
            chats.append({"name": d.get("name")[0], "msg": d.get("message")[0], "reply": ""}); save_data(CHATS_FILE, chats)
            self.send_response(302); self.send_header("Location", "/chat"); self.end_headers()

        elif p.startswith("/update_stock/"):
            p_id = p.split("/")[-1]; d = parse_qs(raw.decode()); prods = load_data(DB_FILE, [])
            for x in prods:
                if str(x["id"]) == p_id: x["stock"] = int(d.get("stock")[0])
            save_data(DB_FILE, prods); self.send_response(302); self.send_header("Location", "/admin"); self.end_headers()

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8000))), Handler).serve_forever()
