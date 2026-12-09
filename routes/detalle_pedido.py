from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from database import conectar

det = Blueprint("detalle_pedido", __name__)


def recalcular_total(cursor, pedido_id):
    cursor.execute("SELECT COALESCE(SUM(subtotal),0) AS total FROM detalle_pedido WHERE pedido_id=%s", (pedido_id,))
    total = cursor.fetchone()[0]
    cursor.execute("UPDATE pedido SET total=%s WHERE id=%s", (total, pedido_id))
    return total


@det.route("/api/pedidos/<int:pedido_id>/detalles", methods=["GET"])
@jwt_required()
def listar_detalles(pedido_id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT d.*, s.nombre AS servicio_nombre, s.tipo
        FROM detalle_pedido d
        JOIN servicio s ON d.servicio_id = s.id
        WHERE d.pedido_id = %s
    """, (pedido_id,))
    detalles = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(detalles), 200


@det.route("/api/pedidos/<int:pedido_id>/detalles", methods=["POST"])
@jwt_required()
def agregar_detalle(pedido_id):
    data = request.get_json()
    servicio_id = data.get("servicio_id")
    cantidad = data.get("cantidad")
    caracteristicas = data.get("caracteristicas", "")

    if not servicio_id or not cantidad:
        return jsonify({"msg": "servicio_id y cantidad son obligatorios"}), 400

    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id FROM pedido WHERE id=%s", (pedido_id,))
    if not cursor.fetchone():
        cursor.close()
        conn.close()
        return jsonify({"msg": "Pedido no existe"}), 404

    cursor.execute("SELECT precio_unitario FROM servicio WHERE id=%s", (servicio_id,))
    servicio = cursor.fetchone()
    if not servicio:
        cursor.close()
        conn.close()
        return jsonify({"msg": "Servicio no existe"}), 400

    precio = float(servicio["precio_unitario"])
    subtotal = precio * int(cantidad)

    cursor.execute(
        "INSERT INTO detalle_pedido (pedido_id, servicio_id, cantidad, caracteristicas, precio_unitario, subtotal) VALUES (%s, %s, %s, %s, %s, %s)",
        (pedido_id, servicio_id, int(cantidad), caracteristicas, precio, subtotal)
    )
    conn.commit()
    nuevo_id = cursor.lastrowid
    total = recalcular_total(cursor, pedido_id)
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"msg": "Detalle agregado", "id": nuevo_id, "subtotal": subtotal, "total_pedido": total}), 201


@det.route("/api/detalles/<int:id>", methods=["DELETE"])
@jwt_required()
def eliminar_detalle(id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT pedido_id FROM detalle_pedido WHERE id=%s", (id,))
    row = cursor.fetchone()
    if not row:
        cursor.close()
        conn.close()
        return jsonify({"msg": "Detalle no encontrado"}), 404

    pedido_id = row["pedido_id"]
    cursor.execute("DELETE FROM detalle_pedido WHERE id=%s", (id,))
    conn.commit()
    total = recalcular_total(cursor, pedido_id)
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"msg": "Detalle eliminado", "total_pedido": total}), 200