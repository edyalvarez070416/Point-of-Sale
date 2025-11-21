import csv
import os

def load_inventory_csv(archivo="Productos.csv"):
    inventario = {}
    archivo_abs = os.path.abspath(archivo)
    print(f"leyendo '{archivo_abs}'")
    if not os.path.exists(archivo_abs):
        print("el archivo no existe")
        return inventario

    # Intentar varias codificaciones si UTF-8 falla (común en CSV generados por Excel)
    encodings_to_try = ['utf-8', 'cp1252', 'latin-1']
    for enc in encodings_to_try:
        try:
            with open(archivo_abs, 'r', encoding=enc) as f:
                reader = csv.reader(f)
                try:
                    header = next(reader)
                except StopIteration:
                    print("Archivo vacío (solo cabecera?)")
                    return inventario

                row_count = 0
                for row in reader:
                    if not row or len(row) < 4:
                        continue
                    codigo = row[0].strip()
                    producto = row[1].strip()
                    try:
                        precio = float(row[2])
                    except Exception:
                        precio = 0.0
                    try:
                        cantidad = int(float(row[3]))
                    except Exception:
                        cantidad = 0
                    categoria = row[4].strip() if len(row) >= 5 else 'Sin Categoria'
                    if categoria == '':
                        categoria = 'Sin Categoria'

                    if categoria not in inventario:
                        inventario[categoria] = []

                    # Añadir siempre la fila al inventario (fuera del if)
                    inventario[categoria].append([producto, cantidad, precio, codigo])
                    row_count += 1

                print(f"filas añadidas: {row_count} (codificación: {enc})")
                return inventario
        except UnicodeDecodeError:
            print(f"Warning: fallo decodificando con {enc}, intentando próxima codificación...")
            continue
        except Exception:
            import traceback
            print("excepción leyendo CSV con codificación", enc)
            traceback.print_exc()
            return {}

    print("No se pudo leer el archivo con las codificaciones probadas.")
    return {}


def save_inventory_csv(inventario, archivo="Productos.csv"):
    """Guarda el inventario (categoria -> lista) en CSV de forma segura (tmp + replace)."""
    tmp = archivo + '.tmp'
    tmp_abs = os.path.abspath(tmp)
    archivo_abs = os.path.abspath(archivo)
    try:
        with open(tmp_abs, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Codigo de barras", "Producto", "Precio", "Cantidad", "Categoria"])
            for categoria, productos in inventario.items():
                for p in productos:
                    codigo = p[3] if len(p) > 3 else ''
                    producto = p[0]
                    precio = p[2]
                    cantidad = p[1]
                    writer.writerow([codigo, producto, precio, cantidad, categoria])
        try:
            os.replace(tmp_abs, archivo_abs)
        except PermissionError:
            print(f"Error: no se puede sobrescribir '{archivo_abs}'. Cierra el archivo si está abierto y presiona Enter para reintentar.")
            try:
                input()
                os.replace(tmp_abs, archivo_abs)
            except Exception as e:
                print(f"No se pudo guardar el archivo: {e}")
                if os.path.exists(tmp_abs):
                    try:
                        os.remove(tmp_abs)
                    except Exception:
                        pass
    except Exception as e:
        print(f"Error guardando inventario: {e}")


def registro(ventas):
    if len(ventas) == 0:
        print('No se han realizado ventas')
    else:
        print('======== VENTAS ========')
        for i, venta in enumerate(ventas):
            print(f'--- Venta #{i+1} ---')
            for producto in venta:
                subtotal = producto[1] * producto[2]
                print(f'{producto[0]} --- {producto[1]} --- ${producto[2]} --- Subtotal: ${subtotal}')
            print('======== ------ ========')

def seg():
    while True:
        seguimiento = str(input('¿DESEA AGREGAR OTRO PRODUCTO? (s/n): ')).strip().lower()
        if seguimiento in ['s', 'sí', 'si', 'n', 'no']:
            return seguimiento
        else:
            print('Error: Ingresa una entrada valida.')

def Inventario():
    """Función para agregar registros al CSV de inventario (append)."""
    archivo = "Productos.csv"
    try:
        n = int(input("Cantidad de datos: "))
    except ValueError:
        print("Cantidad inválida. Cancelando operación.")
        return

    escribir_cabecera = (not os.path.exists(archivo)) or os.path.getsize(archivo) == 0

    with open(archivo, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if escribir_cabecera:
            writer.writerow(["Codigo de barras", "Producto", "Precio", "Cantidad", "Categoria"])

        for i in range(n):
            print(f"\nRegistro {i+1}:")
            datos = input("Ingrese codigo de barras, Nombre del producto, Precio, Cantidad, Categoria (separados por comas): ")
            # parsear usando split por comas (limpiar espacios)
            partes = [p.strip() for p in datos.split(',')]
            if len(partes) < 4:
                print("Entrada inválida (faltan campos). Se omite registro.")
                continue

            codigo = partes[0].strip()
            producto = partes[1].strip()
            try:
                precio = float(partes[2])
            except Exception:
                print("Precio inválido; se omite registro.")
                continue
            try:
                cantidad = float(partes[3])
            except Exception:
                print("Cantidad inválida; se omite registro.")
                continue
            categoria = partes[4].strip() if len(partes) >= 5 else 'Sin Categoria'

            writer.writerow([codigo, producto, precio, cantidad, categoria])

    print(f"\nSe agregaron registros al archivo {archivo}")

def tiendita(inventario, seguimiento, ventas):
    suma = 0
    venta_actual = []

    while seguimiento in ['s', 'sí', 'si']:
        try:
            printInventario(inventario)
            productocompra = input("Ingrese que producto desea comprar: ").upper()
            cantidad = float(input("Ingrese la cantidad de productos que comprara: "))

            noencontro = True
            for categoria, productos in inventario.items():
                for i in productos:
                    if productocompra == i[0] and cantidad <= i[1]:
                        indice = productos.index(i)
                        noencontro = False
                        i[1] -= cantidad
                        if i[1] <= 0:
                            productos.pop(indice)
                        suma += cantidad * i[2]

                        encontro = False
                        for j in venta_actual:
                            if j[0] == productocompra:
                                j[1] += cantidad
                                encontro = True
                                break
                        if not encontro:
                            venta_actual.append([productocompra, cantidad, i[2]])
                        break

            if noencontro:
                print("Compra invalida, ingrese una cantidad valida o producto existente.")
            seguimiento = seg()
        except ValueError:
            print('Error: Ingrese una entrada valida para el apartado.')

    print("\n\n========= RECIBO =========")
    for producto in venta_actual:
        subtotal = producto[1] * producto[2]
        print(f'{producto[0]} --- {producto[1]} --- ${producto[2]} --- Subtotal: ${subtotal}')
    print('========== TOTAL =========')
    print('----------------- $', suma)
    print('Cargando...')
    ventas.append(venta_actual)
    # guardar cambios en CSV
    save_inventory_csv(inventario)
    return inventario, ventas

def printInventario(inventario):
    print("\n=== INVENTARIO ACTUAL ===")
    for categoria, productos in inventario.items():
        print(f"\n{categoria}:")
        for p in productos:
            print(f" - {p[0]} --- {p[1]} --- ${p[2]}")
    print("==========================\n")


def almacen(inventario, seguimiento):  # Funcion que agrega productos al inventario
    while seguimiento in ['s', 'sí', 'si']:
        try:
            codigo = input('Ingrese el codigo de barras del producto: ').strip()
            categoria = input('Ingrese la categoria del producto: ').upper()
            producto = input('Ingrese el nombre del producto que entrara: ').upper()
            cantidad = int(input('¿Cuanto de ese producto se ingresara al inventario?: '))
            precio = float(input('Ingrese el precio individual del producto: $'))

            if categoria not in inventario:
                inventario[categoria] = []

            encontro = False
            for i in inventario[categoria]:
                if i[0] == producto:
                    
                    i[1] += cantidad
                    i[2] = precio
                    if codigo:
                        if len(i) > 3:
                            i[3] = codigo
                        else:
                            i.append(codigo)
                    encontro = True
                    break
            if not encontro:
                # mantener estructura [nombre, cantidad, precio, codigo]
                inventario[categoria].append([producto, cantidad, precio, codigo])

            seguimiento = seg()
        except ValueError:
            print('Error: Ingrese una entrada valida para el apartado.')
    return inventario

def menu(inventario, seguimiento, ventas):
    while True:
        print("\n======== INTERFAZ ========")
        print("      |--Opciones--|      ")
        print("|(1) Tiendita            |")
        print("|(2) Almacen             |")
        print("|(3) Registro de ventas  |")
        print("|(4) Consultar inventario|")
        print("|(5) Salir del programa  |")
        print("===========================")
        
        try:
            opcion = int(input('¿A que opcion desea entrar?: '))
            if opcion == 1:
                tiendita(inventario, seguimiento, ventas)
            elif opcion == 2:
                almacen(inventario, seguimiento)
                save_inventory_csv(inventario)
            elif opcion == 3:
                registro(ventas)
            elif opcion == 4:
                # recargar y mostrar desde archivo
                inv = load_inventory_csv()
                printInventario(inv)
            elif opcion == 5:
                print("Saliendo del programa...")
                save_inventory_csv(inventario)
                return True
            else:
                print("Opción no válida, intenta de nuevo.")
        except ValueError:
            print("Error: Ingresa un número de opción válido.")


def main():
    ventas = []
    # cargar inventario desde CSV
    inventario = load_inventory_csv()
    if not inventario:
        inventario = {}

    seguimiento = 's'
    salir = False
    while not salir:
        salir = menu(inventario, seguimiento, ventas)

main()