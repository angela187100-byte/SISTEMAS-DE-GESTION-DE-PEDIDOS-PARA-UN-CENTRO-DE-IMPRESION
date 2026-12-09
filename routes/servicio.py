from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from database import conectar

ser = Blueprint("servicio", __name__)


@ser.route("/api/servicios", methods=["GET"])
@jwt_required()
def listar_servicios():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM servicio ORDER BY id DESC")
    servicios = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(servicios), 200


@ser.route("/api/servicios/<int:id>", methods=["GET"])
@jwt_required()
def obtener_servicio(id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM servicio WHERE id = %s", (id,))
    servicio = cursor.fetchone()
    cursor.close()
    conn.close()
    if not servicio:
        return jsonify({"msg": "Servicio no encontrado"}), 404
    return jsonify(servicio), 200


@ser.route("/api/servicios", methods=["POST"])
@jwt_required()
def crear_servicio():
    data = request.get_json()
    nombre = data.get("nombre")
    tipo = data.get("tipo")
    precio_unitario = data.get("precio_unitario")
    activo = data.get("activo", True)

    if not nombre or not tipo or precio_unitario is None:
        return jsonify({"msg": "nombre, tipo y precio_unitario son obligatorios"}), 400

    if tipo not in ("impresion", "copia", "ploteo", "encuadernacion"):
        return jsonify({"msg": "Tipo inválido"}), 400

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO servicio (nombre, tipo, precio_unitario, activo) VALUES (%s, %s, %s, %s)",
        (nombre, tipo, precio_unitario, activo)
    )
    conn.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"msg": "Servicio creado", "id": nuevo_id}), 201


@ser.route("/api/servicios/<int:id>", methods=["PUT"])
@jwt_required()
def actualizar_servicio(id):
    data = request.get_json()
    nombre = data.get("nombre")
    tipo = data.get("tipo")
    precio_unitario = data.get("precio_unitario")
    activo = data.get("activo", True)

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE servicio SET nombre=%s, tipo=%s, precio_unitario=%s, activo=%s WHERE id=%s",
        (nombre, tipo, precio_unitario, activo, id)
    )
    conn.commit()
    afectadas = cursor.rowcount
    cursor.close()
    conn.close()
    if afectadas == 0:
        return jsonify({"msg": "Servicio no encontrado"}), 404
    return jsonify({"msg": "Servicio actualizado"}), 200


@ser.route("/api/servicios/<int:id>", methods=["DELETE"])
@jwt_required()
def eliminar_servicio(id):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM servicio WHERE id=%s", (id,))
        conn.commit()
        afectadas = cursor.rowcount
    except Exception as e:
        cursor.close()
        conn.close()
        return jsonify({"msg": "No se puede eliminar: tiene pedidos asociados", "error": str(e)}), 400
    cursor.close()
    conn.close()
    if afectadas == 0:
        return jsonify({"msg": "Servicio no encontrado"}), 404
    return jsonify({"msg": "Servicio eliminado"}), 200