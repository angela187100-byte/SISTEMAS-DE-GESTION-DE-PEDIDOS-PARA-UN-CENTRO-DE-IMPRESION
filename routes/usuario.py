from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from database import conectar
import hashlib

usu = Blueprint("usuario", __name__)


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


@usu.route("/api/usuarios", methods=["GET"])
@jwt_required()
def listar_usuarios():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre, correo, rol FROM usuario ORDER BY id DESC")
    usuarios = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(usuarios), 200


@usu.route("/api/usuarios", methods=["POST"])
@jwt_required()
def crear_usuario():
    data = request.get_json()
    nombre = data.get("nombre")
    correo = data.get("correo")
    password = data.get("password")
    rol = data.get("rol", "operador")

    if not nombre or not correo or not password:
        return jsonify({"msg": "nombre, correo y password son obligatorios"}), 400

    if rol not in ("admin", "operador", "cajero"):
        return jsonify({"msg": "Rol inválido"}), 400

    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO usuario (nombre, correo, password, rol) VALUES (%s, %s, %s, %s)",
            (nombre, correo, hash_password(password), rol)
        )
        conn.commit()
        nuevo_id = cursor.lastrowid
    except Exception as e:
        cursor.close()
        conn.close()
        return jsonify({"msg": "Error al crear usuario (¿correo duplicado?)", "error": str(e)}), 400
    cursor.close()
    conn.close()
    return jsonify({"msg": "Usuario creado", "id": nuevo_id}), 201


@usu.route("/api/usuarios/<int:id>", methods=["PUT"])
@jwt_required()
def actualizar_usuario(id):
    data = request.get_json()
    nombre = data.get("nombre")
    correo = data.get("correo")
    password = data.get("password")
    rol = data.get("rol")

    conn = conectar()
    cursor = conn.cursor()

    if password:
        cursor.execute(
            "UPDATE usuario SET nombre=%s, correo=%s, password=%s, rol=%s WHERE id=%s",
            (nombre, correo, hash_password(password), rol, id)
        )
    else:
        cursor.execute(
            "UPDATE usuario SET nombre=%s, correo=%s, rol=%s WHERE id=%s",
            (nombre, correo, rol, id)
        )

    conn.commit()
    afectadas = cursor.rowcount
    cursor.close()
    conn.close()
    if afectadas == 0:
        return jsonify({"msg": "Usuario no encontrado"}), 404
    return jsonify({"msg": "Usuario actualizado"}), 200


@usu.route("/api/usuarios/<int:id>", methods=["DELETE"])
@jwt_required()
def eliminar_usuario(id):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM usuario WHERE id=%s", (id,))
        conn.commit()
        afectadas = cursor.rowcount
    except Exception as e:
        cursor.close()
        conn.close()
        return jsonify({"msg": "No se puede eliminar: tiene pedidos asociados", "error": str(e)}), 400
    cursor.close()
    conn.close()
    if afectadas == 0:
        return jsonify({"msg": "Usuario no encontrado"}), 404
    return jsonify({"msg": "Usuario eliminado"}), 200