from flask import Flask, render_template, request, send_file, redirect, url_for
import csv
import os
from io import StringIO
from datetime import datetime

app = Flask(__name__)

# หน้าแรก
@app.route("/")
def home():
    return render_template("web.html")  # หน้าแรกของเว็บ

@app.route("/sign")
def sign():
    return render_template("sign.html")

@app.route("/index")
def index():
    # โหลดประเภท Order จาก services.csv
    order_types = []
    csv_services = os.path.join("data", "services.csv")
    if os.path.exists(csv_services):
        with open(csv_services, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                order_types.append({"id": row["service_id"], "name": row["service_name"]})

    return render_template("index.html", order_types=order_types, selected_type="")
# ฟอร์มสั่งพิมพ์
@app.route("/order", methods=["GET", "POST"])
def order():
    # โหลดประเภท Order จาก services.csv
    order_types = []
    csv_services = os.path.join("data", "services.csv")
    if os.path.exists(csv_services):
        with open(csv_services, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                order_types.append({"id": row["service_id"], "name": row["service_name"]})

    selected_type = request.args.get("type", "")  # ถ้ามีการเลือกจาก query string

    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]
        receive_method = request.form["receive_method"]
        address = request.form.get("address", "")
        datetime_val = request.form["datetime"]
        order_type_name = request.form["order_type"]
        payment = request.form["payment"]
        file = request.files.get("file")
        filename = ""

        if file and file.filename != "":
            os.makedirs("static/uploads", exist_ok=True)
            filename = file.filename
            file.save(os.path.join("static/uploads", filename))

        # เขียนข้อมูลเข้า CSV
        os.makedirs("data", exist_ok=True)
        csv_file_orders = os.path.join("data", "orders.csv")
        with open(csv_file_orders, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            # บันทึกข้อมูลตามฟิลด์ใน HTML
            writer.writerow([name, phone, receive_method, address, datetime_val, order_type_name, payment, filename])

        return redirect("/index")  # หรือเปลี่ยนเป็นหน้า success

    return render_template("order.html", order_types=order_types, selected_type=selected_type)

# หน้าสมัครสมาชิก
@app.route("/register")
def register():
    return "<h2>หน้าสมัครสมาชิก</h2>"

# หน้า success หลังส่ง order
@app.route("/success")
def success():
    return "<h3>ส่งข้อมูลสั่งพิมพ์เรียบร้อยแล้ว!</h3>"

# --- ฟังก์ชันสินค้า ---
products = [
    {"id": 1, "name": "งานพิมพ์ A4", "price": 10},
    {"id": 2, "name": "งานพิมพ์โปสเตอร์", "price": 50}
]

@app.route("/products")
def product_list():
    return render_template("products.html", products=products)

@app.route("/add_product", methods=["GET", "POST"])
def add_product():
    if request.method == "POST":
        new_product = {
            "id": len(products) + 1,
            "name": request.form["name"],
            "price": float(request.form["price"])
        }
        products.append(new_product)
        return redirect(url_for("product_list"))
    return render_template("add_product.html")

# --- ฟังก์ชันประวัติการสั่งซื้อ ---
orders = [
    {"id": 1, "customer": "Nopjira", "status": "จัดส่งแล้ว"},
    {"id": 2, "customer": "Somchai", "status": "รอดำเนินการ"}
]

@app.route("/orders")
def order_list():
    keyword = request.args.get("keyword", "")
    filtered_orders = [o for o in orders if keyword.lower() in o["customer"].lower()]
    return render_template("orders.html", orders=filtered_orders, keyword=keyword)

@app.route("/backup")
def backup():
    csv_file = os.path.join("data", "orders.csv")
    
    if not os.path.exists(csv_file):
        return "<h3>ยังไม่มีข้อมูลสั่งซื้อ</h3>"

    with open(csv_file, encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)

    if not rows:
        return "<h3>ไม่มีข้อมูลในไฟล์ CSV</h3>"

    output = StringIO()
    writer = csv.writer(output)
    writer.writerows(rows)
    output.seek(0)

    filename = f"backup_orders_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    return send_file(
        output,
        mimetype="text/csv",
        download_name=filename,
        as_attachment=True
    )

# หน้า admin แสดงข้อมูล CSV
@app.route("/admin")
def admin():
    data = []
    csv_file = os.path.join("data", "orders.csv")
    if os.path.exists(csv_file):
        with open(csv_file, encoding="utf-8") as f:
            reader = csv.reader(f)
            data = list(reader)
    return render_template("admin.html", data=data)

# รันแอป
if __name__ == "__main__":
    app.run(debug=True)

