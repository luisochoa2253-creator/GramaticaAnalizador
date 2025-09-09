# 📘 Analizador LR en Python

Este proyecto implementa un **analizador sintáctico LR** en Python.  
El analizador recibe:

- Un archivo **`.lr`** con las reglas de la gramática y la tabla LR.
- Un archivo **`.csv`** con los símbolos (terminales y no terminales).
- Una **cadena de entrada** a analizar.

El programa muestra paso a paso el proceso de análisis, incluyendo la pila, la entrada restante y la acción aplicada.

---

## 🚀 Requisitos

- Python 3.10 o superior  
- Librerías necesarias:
  ```bash
  pip install pandas
