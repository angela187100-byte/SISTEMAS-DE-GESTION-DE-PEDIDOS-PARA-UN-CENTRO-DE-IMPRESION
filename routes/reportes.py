from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from database import conectar

rep = Blueprint("reportes", __name__)


@rep.route("/api/reportes/ingresos", methods=["GET"])
@jwt_required()
def ingresos():
    fecha_inicio = request.args.get("fecha_inicio")
    fecha_fin = request.args.get("fecha_fin")

    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    if fecha_inicio and fecha_fin:
        cursor.execute("""
            SELECT DATE(fecha_pedido) AS fecha, COUNT(*) AS pedidos, SUM(total) AS ingresos
            FROM pedido
            WHERE estado='entregado' AND DATE(fecha_pedido) BETWEEN %s AND %s
            GROUP BY DATE(fecha_pedido)
            ORDER BY fecha ASC
        """, (fecha_inicio, fecha_fin))
    else:
        cursor.execute("""
            SELECT DATE(fecha_pedido) AS fecha, COUNT(*) AS pedidos, SUM(total) AS ingresos
            FROM pedido
            WHERE estado='entregado'
            GROUP BY DATE(fecha_pedido)
            ORDER BY fecha ASC
        """)

    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(datos), 200


@rep.route("/api/reportes/servicios-mas-solicitados", methods=["GET"])
@jwt_required()
def servicios_mas_solicitados():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT s.id, s.nombre, s.tipo, SUM(d.cantidad) AS total_cantidad, SUM(d.subtotal) AS total_ingresos
        FROM detalle_pedido d
        JOIN servicio s ON d.servicio_id = s.id
        GROUP BY s.id, s.nombre, s.tipo
        ORDER BY total_cantidad DESC
    """)
    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(datos), 200


@rep.route("/api/reportes/pedidos-por-estado", methods=["GET"])
@jwt_required()
def pedidos_por_estado():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT estado, COUNT(*) AS cantidad, COALESCE(SUM(total),0) AS total_ingresos
        FROM pedido
        GROUP BY estado
    """)
    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(datos), 200


@rep.route("/api/reportes/clientes-top", methods=["GET"])
@jwt_required()
def clientes_top():
    conn = conectar()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT c.id, c.nombre, COUNT(p.id) AS total_pedidos, COALESCE(SUM(p.total),0) AS total_gastado
        FROM cliente c
        LEFT JOIN pedido p ON p.cliente_id = c.id
        GROUP BY c.id, c.nombre
        ORDER BY total_pedidos DESC, total_gastado DESC
        LIMIT 10
    """)
    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(datos), 200