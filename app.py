from flask import Flask, render_template
from flask_jwt_extended import JWTManager
from flask_cors import CORS

from routes.auth import auth
from routes.cliente import cli
from routes.servicio import ser
from routes.usuario import usu
from routes.pedido import ped
from routes.detalle_pedido import det
from routes.reportes import rep

app = Flask(__name__)
CORS(app)
app.config["JWT_SECRET_KEY"] = "umsa2026"
jwt = JWTManager(app)

app.register_blueprint(auth)
app.register_blueprint(cli)
app.register_blueprint(ser)
app.register_blueprint(usu)
app.register_blueprint(ped)
app.register_blueprint(det)
app.register_blueprint(rep)


@app.route("/")
@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/clientes-ver")
def clientes_view():
    return render_template("clientes.html")


@app.route("/servicios-ver")
def servicios_view():
    return render_template("servicios.html")


@app.route("/usuarios-ver")
def usuarios_view():
    return render_template("usuarios.html")


@app.route("/pedidos-ver")
def pedidos_view():
    return render_template("pedidos.html")


@app.route("/detalles-ver")
def detalles_view():
    return render_template("detalles.html")


@app.route("/reportes-ver")
def reportes_view():
    return render_template("reportes.html")


@app.route("/reportes-ver/reporte_1")
def reportes_1_view():
    return render_template("reporte1.html")


@app.route("/reportes-ver/reporte_2")
def reportes_2_view():
    return render_template("reporte2.html")


@app.route("/reportes-ver/reporte_3")
def reportes_3_view():
    return render_template("reporte3.html")


@app.route("/reportes-ver/reporte_4")
def reportes_4_view():
    return render_template("reporte4.html")


if __name__ == "__main__":
    app.run(debug=True)