import re
import pandas as pd

class AnalizadorLR:
    def __init__(self, archivo_lr, archivo_csv):
        # Cargar nombres de símbolos desde el CSV (columnas)
        df = pd.read_csv(archivo_csv)
        self.simbolos = list(df.columns)
        
        self.reglas = {}
        self.tabla_accion = {}
        self.tabla_goto = {}
        self._cargar_tabla(archivo_lr)

    def _cargar_tabla(self, archivo_lr):
        with open(archivo_lr, "r", encoding="utf-8", errors="ignore") as f:
            lineas = f.read().splitlines()

        # -------- PRODUCCIONES --------
        n_reglas = int(lineas[0].strip())
        reglas = {}
        i = 1
        for r in range(1, n_reglas + 1):
            partes = lineas[i].split()
            nt = partes[2]                # no terminal
            n_rhs = int(partes[1])        # longitud lado derecho
            rhs = []
            if n_rhs > 0:
                rhs_line = lineas[i + 1].split()
                rhs = rhs_line
                i += 1
            reglas[r] = (nt, rhs)
            i += 1
        self.reglas = reglas

        # -------- TABLA --------
        # 🔹 Solo tomamos los dos primeros valores de la línea
        n_estados, n_simbolos = map(int, lineas[i].split()[:2])
        i += 1

        matriz = []
        for _ in range(n_estados):
            fila = list(map(int, lineas[i].split()))
            matriz.append(fila)
            i += 1

        # Construir tablas accion/goto
        for estado in range(n_estados):
            for simbolo in range(n_simbolos):
                valor = matriz[estado][simbolo]
                if valor == 0:
                    continue
                nombre = self.simbolos[simbolo]
                # Acciones sobre terminales
                if nombre in self.simbolos_terminales:
                    if valor > 0:
                        self.tabla_accion[(estado, nombre)] = f"d{valor}"
                    else:
                        self.tabla_accion[(estado, nombre)] = f"r{-valor}"
                else:  # GOTO sobre no terminales
                    self.tabla_goto[(estado, nombre)] = valor

    @property
    def simbolos_terminales(self):
        """
        Consideramos terminales todos los símbolos hasta encontrar '$'
        (ajústalo según tu gramática).
        """
        if "$" in self.simbolos:
            return self.simbolos[:self.simbolos.index("$")+1]
        return self.simbolos

    def _tokenize(self, expr):
        tokens = []
        for m in re.finditer(r'[A-Za-z_]\w*|\d+|\+|\*|\(|\)|\$',
                             expr.replace(" ", "")):
            lex = m.group(0)
            if lex == '+': tokens.append(('opSuma', '+'))
            elif lex == '*': tokens.append(('opMul', '*'))
            elif lex == '$': tokens.append(('$', '$'))
            elif lex.isdigit(): tokens.append(('entero', lex))
            else: tokens.append(('identificador', lex))
        return tokens

    def analizar(self, expr):
        tokens = self._tokenize(expr) + [('$', '$')]
        pila = [0]
        i = 0

        print(f"{'PILA':<40}{'ENTRADA':<40}{'ACCION'}")
        print("-"*110)

        while True:
            estado = pila[-1]
            simbolo, lexema = tokens[i]

            accion = self.tabla_accion.get((estado, simbolo))
            if not accion:
                print(f"❌ Error de sintaxis en '{lexema}' con estado {estado}")
                break

            entrada_str = ''.join(lx for _, lx in tokens[i:])
            pila_str = ' '.join(map(str, pila))

            if accion.startswith("d"):  # SHIFT
                nuevo_estado = int(accion[1:])
                pila.append(simbolo)
                pila.append(nuevo_estado)
                i += 1
                print(f"{pila_str:<40}{entrada_str:<40}{accion}")

            elif accion.startswith("r"):  # REDUCE
                num_regla = int(accion[1:])
                izq, der = self.reglas[num_regla]
                for _ in range(2 * len(der)):
                    pila.pop()
                estado = pila[-1]
                goto = self.tabla_goto.get((estado, izq))
                pila.append(izq)
                pila.append(goto)
                print(f"{pila_str:<40}{entrada_str:<40}r{num_regla} {izq} -> {' '.join(der)}")

            elif accion == "r0":  # ACEPTAR
                print("✅ Cadena aceptada")
                break


# ================== USO ==================
if __name__ == "__main__":
    analizador = AnalizadorLR("compilador.lr", "compilador.csv")
    # Ejemplo: analizar una cadena
    analizador.analizar("a+b*c$")
