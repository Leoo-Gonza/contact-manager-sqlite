"""
Gestor de Contactos (CRUD completo)
------------------------------------
Sistema de gestión de contactos por consola.
Permite crear, listar, buscar, actualizar y eliminar contactos.

Conceptos: SQLite CRUD completo, try/except/finally, funciones, input()
"""

import sqlite3

DB = "contactos.db"

# ── Conexión ────────────────────────────────────────────────────────────────

def conectar():
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS contactos (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre   TEXT NOT NULL,
            telefono TEXT,
            email    TEXT,
            empresa  TEXT
        )
    """)
    conn.commit()
    return conn

# ── Operaciones CRUD ────────────────────────────────────────────────────────

def crear_contacto(conn):
    nombre   = input("Nombre   : ").strip()
    telefono = input("Teléfono : ").strip()
    email    = input("Email    : ").strip()
    empresa  = input("Empresa  : ").strip()

    if not nombre:
        print("El nombre es obligatorio.")
        return

    conn.execute("""
        INSERT INTO contactos (nombre, telefono, email, empresa)
        VALUES (?, ?, ?, ?)
    """, (nombre, telefono, email, empresa))
    conn.commit()
    print(f"✔ Contacto '{nombre}' guardado.")

def listar_contactos(conn):
    cursor = conn.execute("SELECT id, nombre, telefono, email, empresa FROM contactos ORDER BY nombre")
    registros = cursor.fetchall()

    if not registros:
        print("No hay contactos guardados.")
        return

    print(f"\n{'ID':<5} {'Nombre':<20} {'Teléfono':<15} {'Email':<25} {'Empresa'}")
    print("-" * 80)
    for r in registros:
        print(f"{r[0]:<5} {r[1]:<20} {r[2]:<15} {r[3]:<25} {r[4]}")

def buscar_contacto(conn):
    termino = input("Buscar por nombre o empresa: ").strip()
    cursor = conn.execute("""
        SELECT id, nombre, telefono, email, empresa
        FROM contactos
        WHERE nombre LIKE ? OR empresa LIKE ?
    """, (f"%{termino}%", f"%{termino}%"))
    registros = cursor.fetchall()

    if not registros:
        print("No se encontraron resultados.")
        return

    for r in registros:
        print(f"[{r[0]}] {r[1]} | {r[2]} | {r[3]} | {r[4]}")

def actualizar_contacto(conn):
    listar_contactos(conn)
    try:
        id_contacto = int(input("\nID del contacto a actualizar: "))
    except ValueError:
        print("ID inválido.")
        return

    cursor = conn.execute("SELECT * FROM contactos WHERE id = ?", (id_contacto,))
    if not cursor.fetchone():
        print("Contacto no encontrado.")
        return

    print("Dejá en blanco los campos que no querés cambiar.")
    nombre   = input("Nuevo nombre   : ").strip()
    telefono = input("Nuevo teléfono : ").strip()
    email    = input("Nuevo email    : ").strip()
    empresa  = input("Nueva empresa  : ").strip()

    campos = []
    valores = []
    if nombre:   campos.append("nombre = ?");   valores.append(nombre)
    if telefono: campos.append("telefono = ?"); valores.append(telefono)
    if email:    campos.append("email = ?");    valores.append(email)
    if empresa:  campos.append("empresa = ?");  valores.append(empresa)

    if not campos:
        print("No se realizaron cambios.")
        return

    valores.append(id_contacto)
    conn.execute(f"UPDATE contactos SET {', '.join(campos)} WHERE id = ?", valores)
    conn.commit()
    print("✔ Contacto actualizado.")

def eliminar_contacto(conn):
    listar_contactos(conn)
    try:
        id_contacto = int(input("\nID del contacto a eliminar: "))
    except ValueError:
        print("ID inválido.")
        return

    cursor = conn.execute("SELECT nombre FROM contactos WHERE id = ?", (id_contacto,))
    fila = cursor.fetchone()
    if not fila:
        print("Contacto no encontrado.")
        return

    confirmar = input(f"¿Eliminar a '{fila[0]}'? (s/n): ").strip().lower()
    if confirmar == "s":
        conn.execute("DELETE FROM contactos WHERE id = ?", (id_contacto,))
        conn.commit()
        print("✔ Contacto eliminado.")
    else:
        print("Operación cancelada.")

# ── Menú principal ──────────────────────────────────────────────────────────

def menu():
    opciones = {
        "1": ("Agregar contacto",     crear_contacto),
        "2": ("Listar contactos",     listar_contactos),
        "3": ("Buscar contacto",      buscar_contacto),
        "4": ("Actualizar contacto",  actualizar_contacto),
        "5": ("Eliminar contacto",    eliminar_contacto),
        "6": ("Salir",                None),
    }

    conn = conectar()
    try:
        while True:
            print("\n=== Gestor de Contactos ===")
            for key, (label, _) in opciones.items():
                print(f"  {key}. {label}")

            opcion = input("\nElegí una opción: ").strip()

            if opcion == "6":
                print("Hasta luego.")
                break
            elif opcion in opciones:
                _, funcion = opciones[opcion]
                try:
                    funcion(conn)
                except sqlite3.Error as e:
                    print(f"Error en la base de datos: {e}")
            else:
                print("Opción inválida.")
    finally:
        conn.close()

if __name__ == "__main__":
    menu()
