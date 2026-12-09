import hashlib

passwords = {
    "carlos.admin@centroimpresion.bo": "admin123",
    "lucia.op@centroimpresion.bo": "oper123",
    "diego.cajero@centroimpresion.bo": "caja123",
}

print("=" * 70)
print("Script SQL para actualizar contraseñas con SHA256 reales")
print("=" * 70)
print()
print("USE centro_impresion;")
print()

for correo, pwd in passwords.items():
    h = hashlib.sha256(pwd.encode()).hexdigest()
    print(f'-- SHA256("{pwd}")')
    print(f"UPDATE usuario SET password = '{h}' WHERE correo = '{correo}';")
    print()

print("=" * 70)
print("Credenciales para el login:")
print("=" * 70)
for correo, pwd in passwords.items():
    print(f"  {correo}  ->  {pwd}")