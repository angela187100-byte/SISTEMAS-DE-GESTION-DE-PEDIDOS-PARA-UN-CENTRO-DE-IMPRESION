from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import conectar

ped = Blueprint("pedido", __name__)


@ped.route("/api/pedidos", methods=["GET"])
@jwt_required()
def listar_pedidos():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.*, c.nombre AS cliente_nombre, u.nombre AS usuario_nombre
        FROM pedido p
        JOIN cliente c ON p.cliente_id = c.id
        JOIN usuario u ON p.usuario_id = u.id
        ORDER BY p.id DESC
    """)
    pedidos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(pedidos), 200


@ped.route("/api/pedidos/<int:id>", methods=["GET"])
@jwt_required()
def obtener_pedido(id):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.*, c.nombre AS cliente_nombre, u.nombre AS usuario_nombre
        FROM pedido p
        JOIN cliente c ON p.cliente_id = c.id
        JOIN usuario u ON p.usuario_id = u.id
        WHERE p.id = %s
    """, (id,))
    pedido = cursor.fetchone()
    if not pedido:
        cursor.close()
        conn.close()
        return jsonify({"msg": "Pedido no encontrado"}), 404

    cursor.execute("""
        SELECT d.*, s.nombre AS servicio_nombre, s.tipo
        FROM detalle_pedido d
        JOIN servicio s ON d.servicio_id = s.id
        WHERE d.pedido_id = %s
    """, (id,))
    pedido["detalles"] = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(pedido), 200


@ped.route("/api/pedidos", methods=["POST"])
@jwt_required()
def crear_pedido():
    data = request.get_json()
    cliente_id = data.get("cliente_id")
    usuario_id = data.get("usuario_id") or int(get_jwt_identity())
    detalles = data.get("detalles", [])

    if not cliente_id:
        return jsonify({"msg": "cliente_id es obligatorio"}), 400
    if not detalles or len(detalles) == 0:
        return jsonify({"msg": "Debe incluir al menos un detalle"}), 400

    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id FROM cliente WHERE id=%s", (cliente_id,))
    if not cursor.fetchone():
        cursor.close()
        conn.close()
        return jsonify({"msg": "Cliente no existe"}), 400

    total = 0
    detalles_calculados = []
    for d in detalles:
        servicio_id = d.get("servicio_id")
        cantidad = d.get("cantidad")
        caracteristicas = d.get("caracteristicas", "")

        if not servicio_id or not cantidad:
            cursor.close()
            conn.close()
            return jsonify({"msg": "Cada detalle requiere servicio_id y cantidad"}), 400

        cursor.execute("SELECT precio_unitario FROM servicio WHERE id=%s", (servicio_id,))
        servicio = cursor.fetchone()
        if not servicio:
            cursor.close()
            conn.close()
            return jsonify({"msg": f"Servicio {servicio_id} no existe"}), 400

        precio = float(servicio["precio_unitario"])
        subtotal = precio * int(cantidad)
        total += subtotal
        detalles_calculados.append((servicio_id, int(cantidad), caracteristicas, precio, subtotal))

    cursor.execute(
        "INSERT INTO pedido (estado, total, cliente_id, usuario_id) VALUES ('pendiente', %s, %s, %s)",
        (total, cliente_id, usuario_id)
    )
    conn.commit()
    pedido_id = cursor.lastrowid

    for (servicio_id, cantidad, caracteristicas, precio, subtotal) in detalles_calculados:
        cursor.execute(
            "INSERT INTO detalle_pedido (pedido_id, servicio_id, cantidad, caracteristicas, precio_unitario, subtotal) VALUES (%s, %s, %s, %s, %s, %s)",
            (pedido_id, servicio_id, cantidad, caracteristicas, precio, subtotal)
        )
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"msg": "Pedido creado", "id": pedido_id, "total": total}), 201


@ped.route("/api/pedidos/<int:id>/estado", methods=["PUT"])
@jwt_required()
def cambiar_estado(id):
    data = request.get_json()
    estado = data.get("estado")
    estados_validos = ("pendiente", "en proceso", "terminado", "entregado")
    if estado not in estados_validos:
        return jsonify({"msg": f"Estado inválido. Use: {estados_validos}"}), 400

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("UPDATE pedido SET estado=%s WHERE id=%s", (estado, id))
    conn.commit()
    afectadas = cursor.rowcount
    cursor.close()
    conn.close()
    if afectadas == 0:
        return jsonify({"msg": "Pedido no encontrado"}), 404
    return jsonify({"msg": "Estado actualizado", "estado": estado}), 200


@ped.route("/api/pedidos/<int:id>", methods=["DELETE"])
@jwt_required()
def eliminar_pedido(id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM pedido WHERE id=%s", (id,))
    conn.commit()
    afectadas = cursor.rowcount
    cursor.close()
    conn.close()
    if afectadas == 0:
        return jsonify({"msg": "Pedido no encontrado"}), 404
    return jsonify({"msg": "Pedido eliminado"}), 200