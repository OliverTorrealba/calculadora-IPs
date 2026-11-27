# ==============================================================================
# UNIVERSIDAD ALEJANDRO DE HUMBOLDT - REDES I (EVALUACIÓN VI)
# Calculadora Unificada de Subredes IPv4 (FLSM y VLSM) - Arquitectura MVC
# Restricción: Implementación pura en Python estándar sin librería 'ipaddress'.
# ==============================================================================

import os  # Módulo nativo utilizado únicamente para limpiar la consola


# ==============================================================================
# CAPA 1: MODELO (El "cerebro": validaciones, conversiones binarias y cálculos)
# ==============================================================================
class ModeloSubredes:
    """Contiene toda la lógica matemática y de redes.

    No usa print() ni input(), solo recibe datos, los procesa y devuelve resultados.
    """

    def validar_direccion_ip(self, cadena_ip):
        """Comprueba que la IP tenga el formato correcto: 4 números entre 0 y 255

        separados por puntos (ejemplo: '192.168.10.0').
        """
        # Paso 1: Cortamos el texto cada vez que aparece un punto '.'
        partes_octetos = cadena_ip.strip().split(".")

        # Si no hay exactamente 4 partes (octetos), la IP es incorrecta
        if len(partes_octetos) != 4:
            return None

        lista_octetos = []
        for texto_octeto in partes_octetos:
            # Verificamos que cada parte tenga solo dígitos (nada de letras o símbolos)
            if not texto_octeto.isdigit():
                return None

            # Convertimos el texto a número entero y revisamos que quepa en 8 bits (0 a 255)
            valor_entero = int(texto_octeto)
            if valor_entero < 0 or valor_entero > 255:
                return None

            lista_octetos.append(valor_entero)

        # Devolvemos la lista con los 4 números validados, ej: [192, 168, 10, 0]
        return lista_octetos

    def clasificar_red_classful(self, primer_octeto):
        """Mira el primer número de la IP para saber si es Clase A, B o C

        y cuál es su máscara por defecto (/8, /16 o /24).
        """
        if 1 <= primer_octeto <= 126:
            return "Clase A", 8  # Máscara por defecto: 255.0.0.0
        elif 128 <= primer_octeto <= 191:
            return "Clase B", 16  # Máscara por defecto: 255.255.0.0
        elif 192 <= primer_octeto <= 223:
            return "Clase C", 24  # Máscara por defecto: 255.255.255.0

        # Si es 0, 127 (loopback), Clase D (224-239) o Clase E (240-255), se rechaza
        return None, None

    def validar_red_cidr(self, cadena_entrada):
        """Valida una red con prefijo CIDR para VLSM (ejemplo: '192.168.10.0/24')."""
        # Separamos la IP de la máscara usando la barra '/'
        partes_principales = cadena_entrada.strip().split("/")
        if len(partes_principales) != 2:
            return None, None

        texto_ip, texto_prefijo = partes_principales[0], partes_principales[1]

        # Validamos que el prefijo sea un número entre 1 y 30 (necesitamos al menos 2 bits de host)
        if not texto_prefijo.isdigit():
            return None, None
        prefijo_cidr = int(texto_prefijo)
        if prefijo_cidr < 1 or prefijo_cidr > 30:
            return None, None

        # Reutilizamos nuestro validador de IP para revisar los 4 octetos
        lista_octetos = self.validar_direccion_ip(texto_ip)
        if lista_octetos is None:
            return None, None

        return lista_octetos, prefijo_cidr

    def convertir_ip_a_entero(self, lista_octetos):
        """Truco clave del algoritmo: convierte una IP de 4 octetos en un solo número

        entero de 32 bits. Esto permite sumar o restar direcciones IP fácilmente.
        """
        cadena_binaria_32bits = ""
        for octeto in lista_octetos:
            # format(octeto, "08b") convierte el número a binario de 8 dígitos rellenando con ceros
            # Ejemplo: 192 -> "11000000"
            cadena_binaria_32bits += format(octeto, "08b")

        # Convertimos esa cadena de 32 unos y ceros a un número entero normal (base 10)
        return int(cadena_binaria_32bits, 2)

    def convertir_entero_a_ip(self, entero_32bits):
        """Hace el proceso inverso: toma un número entero de 32 bits y lo vuelve

        a convertir en formato IP legible con puntos (ej: '192.168.10.64').
        """
        # Lo pasamos a una cadena binaria exacta de 32 bits
        cadena_binaria = format(entero_32bits, "032b")
        lista_octetos_texto = []

        # Cortamos la cadena de 32 bits en 4 pedazos de 8 bits cada uno
        for indice_bit in range(0, 32, 8):
            bloque_8bits = cadena_binaria[indice_bit : indice_bit + 8]
            # Pasamos cada pedazo de 8 bits de binario a decimal
            lista_octetos_texto.append(str(int(bloque_8bits, 2)))

        # Unimos los 4 números con puntos
        return ".".join(lista_octetos_texto)

    def generar_mascara_decimal(self, prefijo_cidr):
        """Construye una máscara decimal (ej: 255.255.255.192) a partir del prefijo (ej: 26)."""
        # Ponemos tantos '1' como diga el prefijo y rellenamos con '0' hasta llegar a 32 bits
        cadena_binaria_mascara = ("1" * prefijo_cidr) + (
            "0" * (32 - prefijo_cidr)
        )
        # Convertimos ese binario a IP decimal punteada
        return self.convertir_entero_a_ip(int(cadena_binaria_mascara, 2))

    def calcular_flsm(
        self, octetos_ip, clase_red, prefijo_defecto, subredes_solicitadas
    ):
        """Lógica del método FLSM (todas las subredes tienen el mismo tamaño)."""
        # 1. Aplicar fórmula 2^n >= subredes_solicitadas para hallar bits prestados (n)
        bits_prestados = 0
        while (2**bits_prestados) < subredes_solicitadas:
            bits_prestados += 1

        # 2. Calcular nueva máscara, bits que quedan para hosts (h) y hosts útiles (2^h - 2)
        nuevo_prefijo_cidr = prefijo_defecto + bits_prestados
        bits_host = 32 - nuevo_prefijo_cidr
        hosts_utiles = (2**bits_host) - 2
        total_subredes_generadas = 2**bits_prestados

        # El tamaño de salto es cuántas IPs totales ocupa cada subred (incluyendo red y broadcast)
        tamano_bloque = 2**bits_host

        # 3. Limpiar la IP ingresada con una operación bit a bit AND (&) para asegurar
        # que empezamos en la dirección de red base (ej: si pusieron .10.5, lo lleva a .10.0)
        entero_ip = self.convertir_ip_a_entero(octetos_ip)
        entero_mascara_defecto = int(
            ("1" * prefijo_defecto) + ("0" * (32 - prefijo_defecto)), 2
        )
        direccion_red_base = entero_ip & entero_mascara_defecto

        # 4. Generar cada subred sumando el tamaño de salto en cada vuelta
        lista_subredes = []
        for numero_subred in range(1, total_subredes_generadas + 1):
            red_actual = direccion_red_base + (
                (numero_subred - 1) * tamano_bloque
            )
            primera_ip_util = (
                red_actual + 1
            )  # Siempre es 1 más que la dirección de red
            broadcast_actual = (
                red_actual + tamano_bloque - 1
            )  # Última dirección del bloque
            ultima_ip_util = (
                broadcast_actual - 1
            )  # Siempre es 1 menos que el broadcast

            lista_subredes.append(
                {
                    "numero": numero_subred,
                    "red": self.convertir_entero_a_ip(red_actual),
                    "inicio": self.convertir_entero_a_ip(primera_ip_util),
                    "fin": self.convertir_entero_a_ip(ultima_ip_util),
                    "broadcast": self.convertir_entero_a_ip(broadcast_actual),
                }
            )

        return {
            "clase_red": clase_red,
            "mascara_defecto": self.generar_mascara_decimal(prefijo_defecto),
            "prefijo_defecto": prefijo_defecto,
            "nueva_mascara": self.generar_mascara_decimal(nuevo_prefijo_cidr),
            "nuevo_prefijo": nuevo_prefijo_cidr,
            "bits_prestados": bits_prestados,
            "subredes_solicitadas": subredes_solicitadas,
            "subredes_generadas": total_subredes_generadas,
            "hosts_utiles": hosts_utiles,
            "subredes": lista_subredes,
        }

    def calcular_vlsm(self, octetos_base, prefijo_base, lista_requerimientos):
        """Lógica del método VLSM (subredes de tamaño variable según necesidad de hosts)."""
        # 1. REGLA DE ORO VLSM: Ordenar las subredes de MAYOR a MENOR cantidad de hosts
        subredes_ordenadas = sorted(
            lista_requerimientos,
            key=lambda item: item["hosts_solicitados"],
            reverse=True,
        )

        # 2. Calcular cuántas direcciones IP tiene en total nuestra red base inicial
        bits_host_base = 32 - prefijo_base
        capacidad_total_bloque = 2**bits_host_base

        # Limpiamos la IP base para garantizar que arrancamos desde el inicio exacto de la red
        entero_ip_ingresada = self.convertir_ip_a_entero(octetos_base)
        entero_mascara_base = int(
            ("1" * prefijo_base) + ("0" * bits_host_base), 2
        )
        direccion_red_actual = entero_ip_ingresada & entero_mascara_base
        ip_base_texto = self.convertir_entero_a_ip(direccion_red_actual)

        # 3. Calcular qué potencia de 2 necesita cada departamento
        total_direcciones_asignadas = 0
        bloques_preparados = []

        for subred in subredes_ordenadas:
            hosts_requeridos = subred["hosts_solicitados"]

            # Buscamos cuántos bits de host (n) cumplen que (2^n - 2) >= hosts_requeridos
            bits_host_necesarios = 1
            while ((2**bits_host_necesarios) - 2) < hosts_requeridos:
                bits_host_necesarios += 1

            tamano_bloque = 2**bits_host_necesarios  # Tamaño real del bloque
            hosts_disponibles = tamano_bloque - 2  # IPs útiles para equipos
            nuevo_prefijo = 32 - bits_host_necesarios  # Nueva máscara CIDR
            total_direcciones_asignadas += tamano_bloque

            bloques_preparados.append(
                {
                    "nombre": subred["nombre"],
                    "hosts_solicitados": hosts_requeridos,
                    "hosts_disponibles": hosts_disponibles,
                    "tamano_bloque": tamano_bloque,
                    "prefijo_cidr": nuevo_prefijo,
                }
            )

        # 4. Validar que la suma de todos los bloques quepa dentro de la red base
        if total_direcciones_asignadas > capacidad_total_bloque:
            mensaje_error = (
                f"Las subredes solicitadas requieren {total_direcciones_asignadas} direcciones "
                f"(incluyendo red y broadcast), pero el bloque /{prefijo_base} solo dispone de "
                f"{capacidad_total_bloque} direcciones."
            )
            return None, mensaje_error

        # 5. Asignar las direcciones una tras otra sin que se pisen entre sí
        lista_subredes_asignadas = []
        for datos in bloques_preparados:
            tamano = datos["tamano_bloque"]
            prefijo = datos["prefijo_cidr"]

            red_asignada = direccion_red_actual
            primera_ip_util = red_asignada + 1
            broadcast_asignado = red_asignada + tamano - 1
            ultima_ip_util = broadcast_asignado - 1

            lista_subredes_asignadas.append(
                {
                    "nombre": datos["nombre"],
                    "hosts_solicitados": datos["hosts_solicitados"],
                    "hosts_disponibles": datos["hosts_disponibles"],
                    "tamano_bloque": tamano,
                    "red": self.convertir_entero_a_ip(red_asignada),
                    "prefijo": prefijo,
                    "mascara": self.generar_mascara_decimal(prefijo),
                    "inicio": self.convertir_entero_a_ip(primera_ip_util),
                    "fin": self.convertir_entero_a_ip(ultima_ip_util),
                    "broadcast": self.convertir_entero_a_ip(broadcast_asignado),
                }
            )
            # Movemos el puntero al inicio exacto donde empezará la siguiente subred
            direccion_red_actual += tamano

        resultados = {
            "ip_base": ip_base_texto,
            "prefijo_base": prefijo_base,
            "capacidad_total": capacidad_total_bloque,
            "direcciones_asignadas": total_direcciones_asignadas,
            "direcciones_libres": capacidad_total_bloque
            - total_direcciones_asignadas,
            "subredes": lista_subredes_asignadas,
        }
        return resultados, None


# ==============================================================================
# CAPA 2: VISTA (La "pantalla": menús, lectura de datos e impresión de tablas)
# ==============================================================================
class VistaConsola:
    """Se encarga únicamente de mostrar mensajes en pantalla y leer lo que

    escribe el usuario. No realiza cálculos matemáticos.
    """

    def limpiar_pantalla(self):
        """Limpia la terminal ('cls' en Windows, 'clear' en Linux/Mac)."""
        os.system("cls" if os.name == "nt" else "clear")

    def mostrar_menu_principal(self):
        """Dibuja el menú principal y devuelve la opción elegida."""
        print("=" * 60)
        print("   SISTEMA DE CÁLCULO DE SUBREDES IPv4 (ARQUITECTURA MVC)")
        print("=" * 60)
        print("  1. Calcular Subredes por FLSM (Máscara de Longitud Fija)")
        print("  2. Calcular Subredes por VLSM (Máscara de Longitud Variable)")
        print("  3. Salir del programa")
        print("=" * 60)
        return input("Seleccione una opción (1-3): ").strip()

    def mostrar_error(self, mensaje):
        print(f"\n[Error] {mensaje}\n")

    def mostrar_mensaje(self, mensaje):
        print(mensaje)

    def pedir_cadena_ip(self):
        return input("\nIngrese la dirección IPv4 (ejemplo: 192.168.10.0): ")

    def pedir_cantidad_subredes_flsm(self):
        return input(
            "Ingrese la cantidad de subredes a crear (entero entre 4 y 8): "
        )

    def pedir_red_base_vlsm(self):
        return input(
            "\nIngrese la red base y prefijo CIDR (ejemplo: 192.168.10.0/24): "
        )

    def pedir_nombre_subred_vlsm(self, numero_subred):
        return input(
            f"Nombre de la subred #{numero_subred} (o escriba 'fin' para calcular): "
        ).strip()

    def pedir_hosts_subred_vlsm(self, nombre_subred):
        return input(
            f"Cantidad de hosts útiles requeridos para '{nombre_subred}': "
        ).strip()

    def mostrar_resultados_flsm(self, datos):
        """Imprime de forma ordenada los resultados calculados por FLSM."""
        print("\n" + "=" * 88)
        print("RESULTADOS DEL CÁLCULO DE SUBREDES (MÉTODO FLSM)")
        print("=" * 88)
        print(f"Clase detectada:        {datos['clase_red']}")
        print(
            f"Máscara por defecto:    {datos['mascara_defecto']} (/{datos['prefijo_defecto']})"
        )
        print(
            f"Nueva máscara subred:   {datos['nueva_mascara']} (/{datos['nuevo_prefijo']})"
        )
        print(f"Bits prestados (n):     {datos['bits_prestados']}")
        print(
            f"Subredes generadas:     {datos['subredes_generadas']} bloques "
            f"(solicitadas: {datos['subredes_solicitadas']})"
        )
        print(f"Hosts útiles/subred:    {datos['hosts_utiles']}")
        print("-" * 88)
        print("Detalle de Subredes:")

        for sub in datos["subredes"]:
            print(
                f"Subred {sub['numero']}: "
                f"Red: {sub['red']:<15} | "
                f"Inicio: {sub['inicio']:<15} | "
                f"Fin: {sub['fin']:<15} | "
                f"Broadcast: {sub['broadcast']:<15}"
            )
        print("=" * 88)

    def mostrar_resultados_vlsm(self, datos):
        """Imprime el desglose por departamento y el resumen final de VLSM."""
        print("\n" + "=" * 95)
        print(
            f"TABLA DE DIRECCIONAMIENTO VLSM - RED BASE: {datos['ip_base']}/{datos['prefijo_base']}"
        )
        print("=" * 95)

        for sub in datos["subredes"]:
            print(f"Subred / Departamento: {sub['nombre']}")
            print(
                f"  * Hosts solicitados vs. disponibles: {sub['hosts_solicitados']} solicitados / "
                f"{sub['hosts_disponibles']} útiles (Bloque total: {sub['tamano_bloque']} IPs)"
            )
            print(
                f"  * Dirección de Red:                  {sub['red']}/{sub['prefijo']}"
            )
            print(
                f"  * Máscara de Subred:                 {sub['mascara']} (/{sub['prefijo']})"
            )
            print(
                f"  * Rango de IPs utilizables:          {sub['inicio']} - {sub['fin']}"
            )
            print(
                f"  * Dirección de Broadcast:            {sub['broadcast']}"
            )
            print("-" * 95)

        print("RESUMEN FINAL DEL BLOQUE DE DIRECCIONES:")
        print(
            f"  * Cantidad total de IPs del bloque (/{datos['prefijo_base']}): {datos['capacidad_total']}"
        )
        print(
            f"  * Direcciones IP asignadas (en uso):        {datos['direcciones_asignadas']}"
        )
        print(
            f"  * Direcciones IP libres restantes:          {datos['direcciones_libres']}"
        )
        print("=" * 95)

    def pausar_continuar(self):
        input("\nPresione ENTER para volver al menú principal...")


# ==============================================================================
# CAPA 3: CONTROLADOR (El "director de orquesta": conecta la Vista con el Modelo)
# ==============================================================================
class ControladorSubredes:
    """Recibe las órdenes del usuario desde la Vista, le pide al Modelo que haga

    los cálculos y le entrega los resultados de vuelta a la Vista.
    """

    def __init__(self):
        # Inicializa internamente las instancias del Modelo y la Vista
        self.modelo = ModeloSubredes()
        self.vista = VistaConsola()

    def iniciar(self):
        """Mantiene activo el menú principal hasta que el usuario elija salir."""
        while True:
            self.vista.limpiar_pantalla()
            opcion = self.vista.mostrar_menu_principal()

            if opcion == "1":
                self.gestionar_flujo_flsm()
            elif opcion == "2":
                self.gestionar_flujo_vlsm()
            elif opcion == "3":
                self.vista.mostrar_mensaje(
                    "\nSaliendo de la calculadora de subredes. ¡Hasta luego!"
                )
                break
            else:
                self.vista.mostrar_error(
                    "Opción no válida. Por favor seleccione 1, 2 o 3."
                )
                self.vista.pausar_continuar()

    def gestionar_flujo_flsm(self):
        """Coordina paso a paso la captura de datos y ejecución de FLSM."""
        # Paso 1: Pedir IP hasta que sea válida y pertenezca a Clase A, B o C
        while True:
            entrada_ip = self.vista.pedir_cadena_ip()
            octetos_ip = self.modelo.validar_direccion_ip(entrada_ip)

            if octetos_ip is None:
                self.vista.mostrar_error(
                    "Formato inválido. Ingrese 4 octetos numéricos entre 0 y 255."
                )
                continue

            clase_red, prefijo_defecto = self.modelo.clasificar_red_classful(
                octetos_ip[0]
            )
            if clase_red is None:
                self.vista.mostrar_error(
                    "IP no válida para este ejercicio (Clase D, Clase E o reservada 0.x.x.x / 127.x.x.x). "
                    "Ingrese una dirección de Clase A, B o C."
                )
                continue
            break

        # Paso 2: Pedir cantidad de subredes (estrictamente entero del 4 al 8)
        while True:
            entrada_subredes = self.vista.pedir_cantidad_subredes_flsm()
            if entrada_subredes.strip().isdigit():
                cantidad_subredes = int(entrada_subredes)
                if 4 <= cantidad_subredes <= 8:
                    break
            self.vista.mostrar_error(
                "Valor no permitido. Debe ingresar un número entero entre 4 y 8."
            )

        # Paso 3: Enviar datos al Modelo, recibir resultados y mostrarlos en la Vista
        resultados_flsm = self.modelo.calcular_flsm(
            octetos_ip, clase_red, prefijo_defecto, cantidad_subredes
        )
        self.vista.mostrar_resultados_flsm(resultados_flsm)
        self.vista.pausar_continuar()

    def gestionar_flujo_vlsm(self):
        """Coordina paso a paso la captura de datos y ejecución de VLSM."""
        # Paso 1: Pedir red base con prefijo CIDR (ej: 192.168.10.0/24)
        while True:
            entrada_red = self.vista.pedir_red_base_vlsm()
            octetos_base, prefijo_base = self.modelo.validar_red_cidr(
                entrada_red
            )
            if octetos_base is not None:
                break
            self.vista.mostrar_error(
                "Formato inválido. Use el formato IPv4/CIDR (ejemplo: 192.168.10.0/24)."
            )

        # Paso 2: Pedir lista de subredes/departamentos hasta que escriban 'fin'
        self.vista.mostrar_mensaje("\n--- INGRESO DE SUBREDES REQUERIDAS ---")
        lista_requerimientos = []
        contador = 1

        while True:
            nombre_subred = self.vista.pedir_nombre_subred_vlsm(contador)
            if nombre_subred.lower() == "fin":
                if len(lista_requerimientos) == 0:
                    self.vista.mostrar_error(
                        "Debe ingresar al menos una subred antes de finalizar."
                    )
                    continue
                break

            if not nombre_subred:
                self.vista.mostrar_error(
                    "El nombre de la subred no puede estar vacío."
                )
                continue

            while True:
                entrada_hosts = self.vista.pedir_hosts_subred_vlsm(
                    nombre_subred
                )
                if entrada_hosts.isdigit() and int(entrada_hosts) >= 1:
                    hosts_pedidos = int(entrada_hosts)
                    break
                self.vista.mostrar_error(
                    "Debe ingresar un número entero positivo (mínimo 1 host)."
                )

            lista_requerimientos.append(
                {"nombre": nombre_subred, "hosts_solicitados": hosts_pedidos}
            )
            contador += 1

        # Paso 3: Calcular en el Modelo y mostrar resultados o error si no alcanza la red
        resultados_vlsm, error_capacidad = self.modelo.calcular_vlsm(
            octetos_base, prefijo_base, lista_requerimientos
        )

        if error_capacidad:
            self.vista.mostrar_error(error_capacidad)
        else:
            self.vista.mostrar_resultados_vlsm(resultados_vlsm)

        self.vista.pausar_continuar()


# ==============================================================================
# PUNTO DE ENTRADA PRINCIPAL DEL PROGRAMA
# ==============================================================================
def main() -> None:
    """Inicializa el controlador y arranca la aplicación."""
    try:
        app = ControladorSubredes()
        app.iniciar()
    except KeyboardInterrupt:
        print(
            "\n\n[INFO] Programa interrumpido por el usuario. Hasta luego."
        )


if __name__ == "__main__":
    main()