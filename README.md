# ¿De qué raza es? Clasificación cuántica de 37 razas de perros y gatos

Proyecto Final de **Computación Cuántica**.
Profesora: Naomi Itzel Reyes Granados · Ayudante: Sebastián González Juárez.

Equipo: Karla Beatriz Rojas Chimal y Victor Emiliano Calderón Gutiérrez.

Fechas: pre-entrega el 23 de noviembre de 2026 y entrega final el 7 de diciembre de 2026.

Se identifica la raza de una mascota a partir de una foto del conjunto
[Oxford-IIIT Pet](https://www.robots.ox.ac.uk/~vgg/data/pets/) (7 349 fotos, 37 razas). Una ResNet-50 congelada
extrae características, LDA las reduce a 12 variables y un **circuito variacional de 6 qubits con *data re-uploading***
clasifica la raza. El circuito se construye y se entrena con las herramientas del Lab 7 (QNode de PennyLane con
interfaz de PyTorch y Adam) y se verifica con Qiskit. También se prueba una versión **jerárquica** (especie → raza).

Después de la pre-entrega revisamos el circuito pieza por pieza (Anexo C). El modelo final decide la especie
con **un solo qubit** (capas de Pérez-Salinas y medición binaria), clasifica las razas **sin re-subir el dato** (los
mismos parámetros, gastados en capas entrenables) y se entrena también con las fotos volteadas.

| Modelo | Parámetros | F1 macro (prueba) |
|---|---:|:---:|
| **QNN jerárquico final** (1 + 4 + 5 qubits, con fotos volteadas) | 234 | **0.820 ± 0.005** |
| QNN jerárquico final, sin fotos volteadas | 234 | 0.793 ± 0.006 |
| QNN jerárquico de la pre-entrega | 231 | 0.738 ± 0.009 |
| QNN plano (L = 10) | 241 | 0.702 ± 0.007 |
| QNN plano (L = 5) | 121 | 0.615 ± 0.008 |
| MLP-Adam, 4 neuronas | 237 | 0.640 ± 0.047 |
| Regresión logística (mismas 12 variables; con fotos volteadas) | 481 | 0.822 (0.825) |
| Regresión logística jerárquica (con fotos volteadas) | 392 | 0.849 (0.862) |
| SVM con kernel cuántico de 6 qubits (Anexo D) | – | 0.822 – 0.824 |
| SVM con kernel RBF clásico (Anexo D) | – | 0.829 |

El circuito resuelve el problema mucho mejor que el azar (0.027), supera a un MLP del mismo tamaño entrenado igual
y queda a la altura de la regresión logística plana con la mitad de parámetros. No hay ventaja cuántica: la regresión
logística jerárquica, que es su par clásico, sigue 4 puntos arriba (5.5 si elige su propia reducción, Anexo F). En el Anexo D la buscamos por las dos rutas que propone la literatura: un kernel
cuántico empata con los clásicos simples (y sin entrelazamiento da lo mismo), y con pocas fotos por raza el circuito
no generaliza mejor, sino peor.

Por último, ejecutamos el modelo final en una **computadora cuántica real de IBM** (`ibm_marrakesh`, Anexo E):
acertó la raza de 111 de 148 fotos de prueba (75.0 %), contra 79.1 % del simulador exacto en esas mismas fotos. La
mitigación de errores no ayudó (71.6 %). En el Anexo F comprobamos cuatro conclusiones con los experimentos que les
faltaban: la más importante es que el entrelazamiento solo es indispensable para la lectura por estados base.

## Contenido del repositorio

| Carpeta | Qué contiene |
|---|---|
| [`Proyecto_Razas/`](Proyecto_Razas/) | **Proyecto principal**: cuaderno ejecutado con todo el código y los resultados, seis anexos (por qué 2 048 características, por qué 12 variables, las mejoras al circuito después de la pre-entrega, la búsqueda de una ventaja cuántica, la ejecución en una computadora cuántica real de IBM y la comprobación de cuatro conclusiones) y su [README](Proyecto_Razas/README.md) detallado. |
| [`Presentacion/`](Presentacion/) | Diapositivas de la entrega final y de la pre-entrega (`.pptx` y `.pdf`). |
| [`Propuestas/`](Propuestas/) | Propuesta A (razas, la elegida), propuesta B (desenlaces en un refugio) y la propuesta anterior de perros contra gatos. |
| [`Documentos_Curso/`](Documentos_Curso/) | Lineamientos del proyecto y de las presentaciones. |
| [`Otros/`](Otros/) | Proyecto anterior con el conjunto Dry Bean (semillas), que quedó de lado. |

## Cómo reproducir

1. Crear un entorno con Python 3.11, PennyLane 0.45.1, Qiskit, PyTorch, torchvision, scikit-learn, pandas y matplotlib
   (detalles en el [README del proyecto](Proyecto_Razas/README.md#reproducibilidad)).
2. Ejecutar `Proyecto_Razas/Proyecto_Final_Razas_QML.ipynb`. La primera vez descarga el conjunto y extrae las
   características de la ResNet-50 en `Proyecto_Razas/data/` (no se versiona).
3. Opcional: ejecutar `Proyecto_Razas/Anexo_A_dimension_ResNet50.ipynb` (unos 100 minutos en nuestra ejecución) y
   `Proyecto_Razas/Anexo_B_numero_de_variables.ipynb` (unos 17 minutos con 6 procesos).
4. Opcional: ejecutar `Proyecto_Razas/Anexo_C_mejoras_al_circuito.ipynb` (unos 15 minutos en CPU con 6 procesos) y
   `Proyecto_Razas/Anexo_D_kernel_y_pocos_datos.ipynb` (unos 25 minutos).
5. Opcional: ejecutar `Proyecto_Razas/Anexo_E_hardware_real_IBM.ipynb` (unos 3 minutos; necesita `qiskit-ibm-runtime` y
   `qiskit-aer`). No hace falta cuenta de IBM: usa las cuentas de la máquina guardadas en `Proyecto_Razas/ibm/`.
6. Opcional: ejecutar `Proyecto_Razas/Anexo_F_comprobaciones.ipynb` (unos 3 minutos con los resultados guardados).

Fotos: Oxford-IIIT Pet (Parkhi et al., 2012), licencia CC BY-SA 4.0.
