# 🌐 Calculadora de Subredes IPv4 — FLSM & VLSM

Herramienta de consola en **Python 3 puro** para calcular subredes IPv4 con los métodos FLSM (Máscara de Longitud Fija) y VLSM (Máscara de Longitud Variable). Desarrollada sin la librería `ipaddress` de la biblioteca estándar, implementando todas las conversiones binarias desde cero con aritmética de bits.

---

## ✨ Características

| Funcionalidad | Detalle |
|---|---|
| **FLSM** | División uniforme de redes Clase A, B o C en 4–8 subredes iguales |
| **VLSM** | Asignación eficiente de bloques de tamaño variable por número de hosts |
| **Validación completa** | Formato IP, rangos de octetos, prefijos CIDR, clases válidas |
| **Sin dependencias externas** | Solo usa el módulo nativo `os` para limpiar la terminal |
| **Arquitectura MVC** | Código organizado en Modelo, Vista y Controlador |
| **Multiplataforma** | Funciona en Windows, Linux y macOS |

---

## 🚀 Requisitos

- **Python 3.6+** (sin dependencias de terceros)

Verifica tu versión con:
```bash
python --version
# o
python3 --version
```

---

## ▶️ Uso

```bash
python main.py
```

Al iniciar, aparece el menú principal:

```
============================================================
   SISTEMA DE CÁLCULO DE SUBREDES IPv4 (ARQUITECTURA MVC)
============================================================
  1. Calcular Subredes por FLSM (Máscara de Longitud Fija)
  2. Calcular Subredes por VLSM (Máscara de Longitud Variable)
  3. Salir del programa
============================================================
Seleccione una opción (1-3):
```

---

## 📡 Método FLSM

> **Fixed-Length Subnet Mask** — divide una red classful en subredes de igual tamaño.

**Pasos:**
1. Ingresa una dirección IPv4 (Clase A, B o C).
2. Ingresa la cantidad de subredes deseadas (**entre 4 y 8**).
3. El programa calcula automáticamente:
   - Bits prestados necesarios (fórmula `2ⁿ ≥ subredes`)
   - Nueva máscara de subred
   - Hosts útiles por subred (`2ʰ − 2`)
   - Tabla con dirección de red, primera IP, última IP y broadcast de cada subred

**Ejemplo de entrada:**
```
IP: 192.168.10.0
Subredes: 6
```

**Salida esperada (fragmento):**
```
========================================================================================
RESULTADOS DEL CÁLCULO DE SUBREDES (MÉTODO FLSM)
========================================================================================
Clase detectada:        Clase C
Máscara por defecto:    255.255.255.0 (/24)
Nueva máscara subred:   255.255.255.224 (/27)
Bits prestados (n):     3
Subredes generadas:     8 bloques (solicitadas: 6)
Hosts útiles/subred:    30
----------------------------------------------------------------------------------------
Subred 1: Red: 192.168.10.0   | Inicio: 192.168.10.1   | Fin: 192.168.10.30  | Broadcast: 192.168.10.31
Subred 2: Red: 192.168.10.32  | Inicio: 192.168.10.33  | Fin: 192.168.10.62  | Broadcast: 192.168.10.63
...
```

---

## 🔀 Método VLSM

> **Variable-Length Subnet Mask** — asigna bloques de tamaño óptimo según los hosts requeridos por cada departamento o segmento de red.

**Pasos:**
1. Ingresa la red base en formato CIDR (ej: `192.168.10.0/24`).
2. Ingresa el nombre y la cantidad de hosts para cada subred.
3. Escribe `fin` cuando termines de ingresar subredes.
4. El programa ordena automáticamente de mayor a menor (regla de oro VLSM) y asigna bloques consecutivos sin solapamiento.

**Ejemplo de entrada:**
```
Red base: 192.168.1.0/24

Subred #1: Ventas       → 50 hosts
Subred #2: TI           → 25 hosts
Subred #3: RRHH         → 10 hosts
Subred #4: Gerencia     → 5 hosts
fin
```

**Salida esperada (fragmento):**
```
===============================================================================================
TABLA DE DIRECCIONAMIENTO VLSM - RED BASE: 192.168.1.0/24
===============================================================================================
Subred / Departamento: Ventas
  * Hosts solicitados vs. disponibles: 50 solicitados / 62 útiles (Bloque total: 64 IPs)
  * Dirección de Red:                  192.168.1.0/26
  * Máscara de Subred:                 255.255.255.192 (/26)
  * Rango de IPs utilizables:          192.168.1.1 - 192.168.1.62
  * Dirección de Broadcast:            192.168.1.63
...
RESUMEN FINAL DEL BLOQUE DE DIRECCIONES:
  * Cantidad total de IPs del bloque (/24): 256
  * Direcciones IP asignadas (en uso):       112
  * Direcciones IP libres restantes:         144
```

---

## 🏗️ Arquitectura del Proyecto

El proyecto aplica el patrón **MVC (Modelo-Vista-Controlador)** dentro de un único archivo:

```
main.py
├── ModeloSubredes       ← Lógica matemática y conversiones binarias
│   ├── validar_direccion_ip()
│   ├── clasificar_red_classful()
│   ├── validar_red_cidr()
│   ├── convertir_ip_a_entero()   ← aritmética de 32 bits sin ipaddress
│   ├── convertir_entero_a_ip()
│   ├── generar_mascara_decimal()
│   ├── calcular_flsm()
│   └── calcular_vlsm()
│
├── VistaConsola         ← Entrada/salida de consola (sin cálculos)
│   ├── mostrar_menu_principal()
│   ├── mostrar_resultados_flsm()
│   └── mostrar_resultados_vlsm()
│
└── ControladorSubredes  ← Orquesta el flujo entre Modelo y Vista
    ├── gestionar_flujo_flsm()
    └── gestionar_flujo_vlsm()
```

---

## ⚙️ Implementación técnica destacada

- **Conversión IP ↔ entero de 32 bits:** cada octeto se convierte a binario de 8 dígitos y se concatenan; el resultado se pasa a `int(..., 2)`. Esto permite sumar/restar direcciones con aritmética entera simple.
- **Máscara de subred:** se construye concatenando `prefijo` unos seguidos de `32 − prefijo` ceros y se convierte al mismo método decimal punteado.
- **Alineación de red base (AND bit a bit):** la IP ingresada se limpia con `ip & mascara` para garantizar que el cálculo comience en el origen real de la red, independientemente del host que el usuario escriba.
- **Ordenamiento VLSM:** se usa `sorted(..., key=lambda x: x["hosts_solicitados"], reverse=True)` para garantizar la asignación sin desperdicio de espacio de direccionamiento.

---

## 📋 Restricciones del modo FLSM

| Restricción | Valor |
|---|---|
| Clases de red válidas | A (1–126), B (128–191), C (192–223) |
| Rango de subredes solicitadas | 4 a 8 |
| Redes no admitidas | 0.x.x.x, 127.x.x.x, Clase D (224–239), Clase E (240–255) |

---

## 🎓 Contexto académico

Proyecto desarrollado para la **Evaluación VI** de la asignatura **Redes I** en la *Universidad Alejandro de Humboldt*. El requisito principal era no utilizar la librería `ipaddress` de Python, implementando toda la lógica de subredes mediante operaciones binarias y aritmética de enteros.

---

## 📄 Licencia

Este proyecto es de uso académico y libre distribución con fines educativos.
