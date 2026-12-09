# Sistema de Gestión de Pedidos para un Centro de Impresión

Sistema web completo desarrollado con **Flask** y **MySQL** para administrar clientes, servicios de impresión y pedidos de un centro de fotocopias e impresiones. Permite registrar pedidos, calcular automáticamente su costo total, gestionar estados y generar reportes estadísticos.

Este proyecto resuelve los siguientes problemas:
1. Registrar clientes y servicios de impresión disponibles.
2. Registrar pedidos indicando tipo de servicio, cantidad y características.
3. Calcular automáticamente el costo total de cada pedido.
4. Gestionar los estados: pendiente, en proceso, terminado y entregado.
5. Obtener reportes de ingresos y servicios más solicitados.

---

## 🛠️ Herramientas Utilizadas

- **Backend:** Python 3, Flask, Flask-JWT-Extended, Flask-CORS
- **Base de Datos:** MySQL, mysql-connector-python
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla), Jinja2
- **Seguridad:** Hash SHA256 para contraseñas y autenticación con JSON Web Tokens (JWT)

---

## 📋 Requisitos Previos

Antes de comenzar, asegúrate de tener instalado:
1. **Python 3.8 o superior** (Asegúrate de marcar la casilla "Add Python to PATH" durante la instalación en Windows).
2. **MySQL** (Puedes usar XAMPP, WAMP o un servidor MySQL independiente).
3. **Git** (Opcional, para clonar el repositorio).
4. Un editor de código como **Visual Studio Code** (Recomendado).

---

## 🚀 Guía de Instalación Paso a Paso

### Paso 1: Clonar o descargar el repositorio 
Abre tu terminal (o Git Bash) y ejecuta:
```bash
git clone <url-del-repositorio>
cd Sistema
### Paso 2: Crear y activar el entorno virtual
En la terminal de VSCode, coloca:
py -m venv env
### Paso 3: Instalar las dependencias
Con el entorno virtual activado, ejecuta:
pip install -r requirements.txt
### Paso 4: Configurar la Base de Datos (XAMPP)
1. Abre el Panel de Control de XAMPP e inicia el módulo MySQL.
2. Entra a phpMyAdmin (http://localhost/phpmyadmin).
3. En la pestaña SQL, pega el siguiente código y dale a Ejecutar:
"CREATE DATABASE centro_impresion CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
4. Selecciona la base de datos centro_impresion en el menú izquierdo.
5. Ve a la pestaña Importar, selecciona el archivo centro_impresion.sql (incluido en la raíz de este proyecto) y haz clic en Continuar.
(Esto creará las tablas y añadirá los datos de prueba).
### Paso 5: Configurar credencialesde conexión (opcional)
Por defecto, el proyecto está configurado para XAMPP (usuario root sin contraseña). Si tu MySQL tiene contraseña, edita el archivo database.py:
import mysql.connector

def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="TU_CONTRASEÑA_AQUI",  # <-- Modifica esto si es necesario
        database="centro_impresion",
        use_pure=True
    )
### Paso 6: Encriptar las contraseñas (Seguridad)
El script SQL inicial trae las contraseñas en texto plano por motivos de prueba. Para aplicar seguridad real:
1. En la terminal, ejecuta:
python generar_hashes.py
2. El script imprimirá en la consola 3 comandos UPDATE de SQL.
3. Copia esos comandos y ejecútalos en la pestaña SQL de phpMyAdmin.
(Ahora las contraseñas están encriptadas con SHA256 en la base de datos).
### Paso 7: Ejecutar el servidor
Finalmente, enciende el servidor de Flask:
py app.py
Si todo sale bien, verás un mensaje indicando que el servidor está corriendo en el puerto 5000.
Abre tu navegador y dirígete a:
👉 http://localhost:5000

### Credenciales de Prueba
Una vez que hayas ejecutado el Paso 6, puedes iniciar sesión con los siguientes usuarios:
            Correo	             Contraseña	    Rol
carlos.admin@centroimpresion.bo	  admin123	   admin
lucia.op@centroimpresion.bo	      oper123	   operador
diego.cajero@centroimpresion.bo	  caja123	   cajero
