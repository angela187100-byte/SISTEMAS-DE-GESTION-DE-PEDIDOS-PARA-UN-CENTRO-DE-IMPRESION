from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from database import conectar

cli = Blueprint("cliente", __name__)


@cli.route("/api/clientes", methods=["GET"])
@jwt_required()
def listar_clientes():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM cliente ORDER BY id DESC")
    clientes = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(clientes), 200


@cli.route("/api/clientes/<int:id>", methods=["GET"])
@jwt_required()
def obtener_cliente(id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM cliente WHERE id = %s", (id,))
    cliente = cursor.fetchone()
    cursor.close()
    conn.close()
    if not cliente:
        return jsonify({"msg": "Cliente no encontrado"}), 404
    return jsonify(cliente), 200


@cli.route("/api/clientes", methods=["POST"])
@jwt_required()
def crear_cliente():
    data = request.get_json()
    nombre = data.get("nombre")
    telefono = data.get("telefono")
    correo = data.get("correo")

    if not nombre:
        return jsonify({"msg": "El nombre es obligatorio"}), 400

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO cliente (nombre, telefono, correo) VALUES (%s, %s, %s)",
        (nombre, telefono, correo)
    )
    conn.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"msg": "Cliente creado", "id": nuevo_id}), 201


@cli.route("/api/clientes/<int:id>", methods=["PUT"])
@jwt_required()
def actualizar_cliente(id):
    data = request.get_json()
    nombre = data.get("nombre")
    telefono = data.get("telefono")
    correo = data.get("correo")

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE cliente SET nombre=%s, telefono=%s, correo=%s WHERE id=%s",
        (nombre, telefono, correo, id)
    )
    conn.commit()
    afectadas = cursor.rowcount
    cursor.close()
    conn.close()
    if afectadas == 0:
        return jsonify({"msg": "Cliente no encontrado"}), 404
    return jsonify({"msg": "Cliente actualizado"}), 200


@cli.route("/api/clientes/<int:id>", methods=["DELETE"])
@jwt_required()
def eliminar_cliente(id):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM cliente WHERE id=%s", (id,))
        conn.commit()
        afectadas = cursor.rowcount
    except Exception as e:
        cursor.close()
        conn.close()
        return jsonify({"msg": "No se puede eliminar: tiene pedidos asociados", "error": str(e)}), 400
    cursor.close()
    conn.close()
    if afectadas == 0:
        return jsonify({"msg": "Cliente no encontrado"}), 404
    return jsonify({"msg": "Cliente eliminado"}), 200