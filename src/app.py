from math import isfinite

from flask import Flask, redirect, render_template, request, url_for

from varasto import Varasto

app = Flask(__name__)
warehouses = []


def render_warehouses(error=None, status=200):
    return render_template(
        "index.html", warehouses=warehouses, error=error
    ), status


def parse_number(value):
    try:
        number = float(value)
    except ValueError:
        return None
    return number if isfinite(number) else None


@app.get("/")
def index():
    return render_warehouses()


@app.post("/warehouses")
def create_warehouse():
    name = request.form.get("name", "").strip()
    capacity = parse_number(request.form.get("capacity", ""))

    if not name or capacity is None or capacity <= 0:
        return render_warehouses(
            "Enter a name and a capacity greater than zero.", 400
        )

    warehouses.append({"name": name, "varasto": Varasto(capacity)})
    return redirect(url_for("index"))


@app.post("/warehouses/<int:warehouse_id>/<action>")
def update_warehouse(warehouse_id, action):
    if warehouse_id >= len(warehouses) or action not in ("add", "remove"):
        return render_warehouses("Warehouse or action not found.", 404)

    amount = parse_number(request.form.get("amount", ""))
    if amount is None:
        return render_warehouses("Enter a valid amount.", 400)

    if amount < 0:
        return render_warehouses(
            "Enter an amount greater than or equal to zero.", 400
        )

    varasto = warehouses[warehouse_id]["varasto"]
    if action == "add":
        varasto.lisaa_varastoon(amount)
    else:
        varasto.ota_varastosta(amount)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run()
