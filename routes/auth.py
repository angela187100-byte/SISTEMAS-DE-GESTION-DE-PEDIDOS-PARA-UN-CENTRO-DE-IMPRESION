from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from database import conectar
import hashlib

auth = Blueprint("auth", __name__)


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


@auth.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    correo = data.get("correo")
    password = data.get("password")

    if not correo or not password:
        return jsonify({"msg": "Correo y contraseña son obligatorios"}), 400

    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuario WHERE correo = %s", (correo,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if not user:
        return jsonify({"msg": "Credenciales inválidas"}), 401

    if user["password"] != hash_password(password):
        return jsonify({"msg": "Credenciales inválidas"}), 401

    token = create_access_token(
        identity=str(user["id"]),
        additional_claims={"rol": user["rol"]}
    )
    return jsonify({
        "access_token": token,
        "usuario": {
            "id": user["id"],
            "nombre": user["nombre"],
            "correo": user["correo"],
            "rol": user["rol"]
        }
    }), 200


@auth.route("/api/me", methods=["GET"])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre, correo, rol FROM usuario WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    if not user:
        return jsonify({"msg": "Usuario no encontrado"}), 404
    return jsonify(user), 200