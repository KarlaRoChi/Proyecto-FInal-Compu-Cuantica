# ¿De qué raza es? Clasificación de 37 razas de perros y gatos con una red neuronal cuántica de *data re-uploading*

Proyecto Final de **Computación Cuántica** (Propuesta A: Razas de mascotas).
Profesora: Naomi Itzel Reyes Granados · Ayudante: Sebastián González Juárez.

Autores: Karla Beatriz Rojas Chimal (320048025) y Victor Emiliano Calderón Gutiérrez (423097331).

## Descripción

Se identifica la raza de una mascota a partir de una foto, usando el conjunto
[Oxford-IIIT Pet](https://www.robots.ox.ac.uk/~vgg/data/pets/) (7 349 fotos, 37 razas: 25 de perro y 12 de gato).
Las fotos no entran directamente al circuito: una ResNet-50 preentrenada y congelada las convierte en un vector
de 2 048 números, y de ahí se reduce a 12 características que sí caben en 6 qubits.

**El modelo final** es un clasificador cuántico variacional **jerárquico** de 234 parámetros, construido y entrenado
con las mismas herramientas del Lab 7 (PennyLane con interfaz de PyTorch) y verificado de forma independiente con
Qiskit:

- **Especie (gato o perro):** un solo qubit con capas de Pérez-Salinas (el dato y el peso en la misma compuerta) y
  medición binaria. No usa ninguna CNOT.
- **Raza:** un circuito de 4 qubits para las 12 razas de gato y uno de 5 qubits para las 25 de perro. El dato entra
  una vez y los parámetros se gastan en capas entrenables (sin re-subida de datos).
- Se entrena también con las fotos volteadas horizontalmente.

Llega a **0.820 ± 0.005** de F1 macro en prueba (el azar da 0.027): queda a la altura de la regresión logística
plana (0.825 con las mismas fotos volteadas), que usa el doble de parámetros, pero 4 puntos debajo de la regresión
logística jerárquica (0.862), que es su par clásico. Si cada modelo clásico elige su propia reducción, suben a
0.854 y 0.875 (Anexo F).

**También lo ejecutamos en una computadora cuántica real** (Anexo E). En `ibm_marrakesh`, un procesador de IBM de
156 qubits, el modelo acertó la raza de 111 de 148 fotos de prueba (75.0 %), contra 79.1 % del simulador exacto en
esas mismas fotos, sin mitigación de errores. Con desacoplamiento dinámico y *twirling* acertó 106 (71.6 %): la
mitigación no ayudó.

**Cómo llegamos ahí.** El cuaderno principal construye primero el modelo de la **pre-entrega**: un circuito de 6
qubits con *data re-uploading* (121 parámetros con `L = 5` capas) en dos arquitecturas, plana (37 razas en un
circuito) y jerárquica (especie → raza, 231 parámetros), comparadas contra modelos clásicos, y estudia el efecto de
la profundidad, de la re-subida de datos, de la lectura del circuito y del número de *shots*. Después de la
pre-entrega revisamos el circuito pieza por pieza (sección 13 y **Anexo C**) y buscamos una ventaja cuántica por
las dos rutas que propone la literatura, un kernel cuántico y el régimen de pocos datos (**Anexo D**). Al final
mandamos el modelo a una máquina real de IBM (**Anexo E**) y comprobamos cuatro conclusiones con los experimentos
que les faltaban (**Anexo F**). Los anexos A y B justifican el tamaño de los vectores de
la ResNet y el número de variables.

## Pipeline

1. Extracción de características con ResNet-50 (pesos de ImageNet, sin reentrenar). Se calcula una sola vez.
2. Partición estratificada entrenamiento / validación / prueba. La prueba es la partición oficial `test` del conjunto y no se toca hasta el final.
3. Estandarización y reducción a 12 dimensiones con **LDA**, ajustadas solo con el conjunto de entrenamiento (sin fuga de información). En validación, LDA superó con claridad a PCA (F1 del QNN 0.627 contra 0.385 con `d = 12`). También se probó LDA con *shrinkage*: mejora a los modelos clásicos, pero empeora al QNN (0.552), así que la validación eligió LDA sin regularizar.
4. Circuito. En la pre-entrega: 6 qubits, `L` capas de codificación de los datos (`RY`/`RZ` escaladas por pesos entrenables) + el *ansatz* del Lab 7 (`RY` y `RZ` entrenables y CNOT entre vecinos), con re-subida de los datos en cada capa. En el modelo final: la jerarquía descrita arriba (1 + 4 + 5 qubits).
5. Entrenamiento como en el Lab 7: QNode de PennyLane sobre `default.qubit` con `interface="torch"` y `diff_method="backprop"`, entropía cruzada y `torch.optim.Adam` (30 épocas, 3 semillas). Los hiperparámetros se eligieron solo con validación.

La única diferencia práctica con el Lab 7 es que al QNode se le pasa el minibatch completo (*parameter broadcasting*)
en lugar de una foto a la vez. Da exactamente el mismo resultado (comprobado en la sección 5.2) y es unas 100 veces
más rápido: unos 2 s por época y menos de un minuto por modelo. Los tiempos de cada cuaderno están en
[Reproducibilidad](#reproducibilidad).

## Resultados principales (conjunto de prueba, 3 semillas)

| Modelo | Parámetros | Accuracy | F1 macro |
|---|---:|:---:|:---:|
| **QNN jerárquico final + fotos volteadas** (sección 13) | 234 | 0.820 ± 0.004 | **0.820 ± 0.005** |
| **QNN jerárquico final** (sección 13) | 234 | 0.793 ± 0.005 | 0.793 ± 0.006 |
| **QNN jerárquico** (pre-entrega) | 231 | 0.739 ± 0.010 | 0.738 ± 0.009 |
| **QNN plano (LDA 12, L=10)** | 241 | 0.704 ± 0.008 | 0.702 ± 0.007 |
| **QNN plano (LDA 12, L=5)** | 121 | 0.616 ± 0.007 | 0.615 ± 0.008 |
| MLP-Adam 4 neuronas (entrenado como el QNN) | 237 | 0.651 | 0.640 ± 0.047 |
| MLP-Adam 2 neuronas (entrenado como el QNN) | 137 | 0.290 | 0.261 ± 0.184 |
| Centroides | – | 0.818 | 0.816 |
| Regresión logística (LDA 12) | 481 | 0.823 | 0.822 |
| Regresión logística jerárquica | 392 | 0.851 | 0.849 |
| Regresión logística plana / jerárquica + fotos volteadas | 481 / 392 | 0.826 / 0.862 | 0.825 / 0.862 |
| SVM RBF (LDA 12) | – | 0.829 | 0.826 |
| SVM con kernel cuántico de 6 qubits, $r = 1, 2, 3$ (Anexo D) | – | 0.823 – 0.825 | 0.822 – 0.824 |
| SVM con kernel RBF, hiperparámetros por validación (Anexo D) | – | 0.830 | 0.829 |
| MLP 64-32 | 4 133 | 0.813 | 0.811 |
| Regresión logística (2 048 características) | 75 813 | 0.911 | 0.911 |

Otros datos: top-5 de 0.908 (plano) y 0.947 (jerárquico) en la pre-entrega, y 0.980 en el jerárquico final. En el
jerárquico de la pre-entrega, el 25.4 % de error total se reparte en 1.7 % por especie equivocada y 23.7 % por raza
equivocada dentro de la especie correcta; en el final, el 18.4 % se reparte en 1.1 % y 17.3 %.

Ablaciones (una semilla, F1 en prueba): `L = 1` 0.088, `L = 2` 0.254, `L = 3` 0.433, `L = 5` 0.622, `L = 10` 0.706 (0.702 ± 0.007 con tres semillas);
sin re-subida de datos con `L = 5`: 0.433; lectura con ⟨Z⟩ y matriz aprendida (Método B del Lab 7): 0.739.
Con *shots* finitos (*accuracy*): exacto 0.624, `S = 100` 0.427, `S = 500` 0.574, `S = 2000` 0.611, `S = 10 000` 0.623.

### Lectura honesta de los resultados

- **No hay ventaja cuántica.** En la pre-entrega los modelos clásicos de entrada comparable (regresión logística, SVM, centroides) superaban al QNN; el jerárquico final empata con ellos, pero no con la regresión logística jerárquica. La mayor parte del trabajo ya la hace la ResNet.
- **La jerarquía ayuda por sí misma.** Con un poco más de parámetros, el plano con `L = 10` (241) logra 0.702 ± 0.007 de F1 y el jerárquico (231), 0.738 ± 0.009.
- **En la pre-entrega ayudaba más al circuito que al modelo clásico.** La regresión logística jerárquica sube de 0.822 a 0.849 frente a la plana; el QNN, 3.6 puntos frente al plano de tamaño parecido y 12 frente al plano de `L = 5`. Nuestra lectura: además de dar a cada etapa variables propias, la jerarquía alivia la lectura del circuito (37 clases en 64 estados base), igual que la lectura con ⟨Z⟩.
- **A igual tamaño, el QNN supera a un MLP entrenado igual:** el jerárquico frente al de 4 neuronas (0.738 contra 0.640) y el plano frente al de 2 neuronas (0.615 contra 0.261, aunque ese MLP es muy inestable).
- Sin re-subida de datos el F1 baja de 0.622 a 0.433, pero el circuito con re-subida y `L = 3`, con los mismos 73 parámetros, da lo mismo. En el Anexo C lo separamos a igual número de parámetros: **sin re-subida y con más capas entrenables el circuito rinde más** (0.675 contra 0.620 con 121 parámetros en validación), y eso es lo que usa el modelo final.
- **Después de la pre-entrega** el jerárquico llega a 0.820 de F1 con 234 parámetros. De los 8.2 puntos que gana, 5.5 vienen de la arquitectura (0.793 sin fotos volteadas) y 2.7 de entrenar con las fotos volteadas. Queda a la altura de la regresión logística plana (481 parámetros), pero la jerárquica clásica sigue 4 puntos arriba (0.862). Con el circuito nuevo la jerarquía pesa menos que antes: un plano sin re-subida de 241 parámetros llega a 0.783, contra 0.793 del jerárquico sin fotos volteadas, y a 0.797 contra 0.820 con ellas (Anexo F). Además, el circuito de la pre-entrega entrenado con fotos volteadas da 0.753: de la mejora, entre 5.5 y 6.7 puntos son del circuito. Las compuertas (ejes de rotación, $R_ZR_YR_Z$, CZ, CRZ, CRY) cambian poco a igual número de parámetros; sin compuertas de dos qubits, la lectura por estados base no funciona (0.17). No es una regla general: con lectura ⟨Z⟩ y matriz aprendida, el circuito sin CNOT rinde más que con CNOT (0.762 contra 0.735, Anexo F).
- **Buscamos la ventaja y no apareció (Anexo D).** Un kernel cuántico de fidelidad con nuestra codificación empata con la regresión logística (0.822 – 0.824) y queda debajo del RBF (0.829); sin entrelazamiento efectivo el kernel es clásico y da lo mismo (0.824). Con 5 a 40 fotos por raza el QNN es el peor modelo y con 5 fotos tiene la brecha entrenamiento – prueba más grande (0.57).
- **El límite del circuito está en el entrenamiento y la lectura, no en la codificación:** con la misma codificación que el QNN sin re-subida (0.667), la SVM con el kernel cuántico llega a 0.824.
- Las ablaciones (salvo `L = 10`) usan una sola semilla; las diferencias pequeñas no son concluyentes.
- Entrenar con la regla del desplazamiento de parámetros en hardware costaría ~1e9 *shots* por época con `S = 1000`.
- **En una máquina real el modelo aguanta (Anexo E).** En `ibm_marrakesh` acierta 75.0 % de 148 fotos de prueba, contra 79.1 % del simulador exacto y 73.6 % de una simulación con ruido, con 1 024 *shots* por circuito. Con 148 fotos el error estándar es de ±3.6 puntos, así que la caída no se distingue con seguridad. El anillo de CNOT no cabe en la red de qubits de IBM: las 36 y 45 CNOT de los circuitos de razas se vuelven 87 y 129 CZ. Repetido con mitigación de errores (desacoplamiento dinámico y *twirling*), acierta 71.6 %: no ayudó, y la diferencia entre las dos corridas no es concluyente.
- **Contra el mejor clásico la brecha es de 5.5 puntos (Anexo F).** Los clásicos del cuaderno principal usan la reducción elegida para el circuito. Con la que les conviene a ellos (LDA con *shrinkage*, elegida con validación), la regresión logística plana sube a 0.854 y la jerárquica a 0.875.
- **Las desviaciones del cuaderno principal y de los anexos A, C y D son poblacionales** (`ddof=0`); la muestral es 1.22 veces mayor (0.820 ± 0.006 en lugar de ± 0.005). Ninguna conclusión cambia.

## Estructura del repositorio

```
.
├── Proyecto_Final_Razas_QML.ipynb   # Cuaderno con todo el código, explicaciones y resultados
├── Anexo_A_dimension_ResNet50.ipynb # Anexo A: por qué vectores de 2 048 (contra 1 024 y 4 096)
├── Anexo_B_numero_de_variables.ipynb # Anexo B: por qué d = 12 variables (barrido de d = 6 a 18)
├── Anexo_C_mejoras_al_circuito.ipynb # Anexo C: mejoras al circuito después de la pre-entrega
├── Anexo_D_kernel_y_pocos_datos.ipynb # Anexo D: kernel cuántico y pocos datos (¿dónde podría ganar lo cuántico?)
├── Anexo_E_hardware_real_IBM.ipynb  # Anexo E: el modelo final en una computadora cuántica real de IBM
├── ibm/                             # Pesos enviados, identificadores de los trabajos y cuentas de la máquina (Anexo E)
├── Anexo_F_comprobaciones.ipynb     # Anexo F: cuatro conclusiones puestas a prueba
├── anexo_f_resultados.json          # Resultados de los 12 entrenamientos del Anexo F
├── README.md
└── data/                            # Se genera solo (no se versiona)
    ├── oxford-iiit-pet/             # Fotos y anotaciones (descarga automática)
    ├── features.npz                 # Características de la ResNet-50 (2 048 por foto)
    ├── features_flip.npz            # Las mismas características de las fotos volteadas (sección 13 y Anexos C, E y F)
    └── features_anexoA.npz          # Vectores de 1 024, 2 048 y 4 096 del anexo A
```

### Anexos

- **Anexo A: ¿por qué 2 048?** Es el tamaño de la salida de `layer4` de la ResNet-50, no un número elegido a mano. Con la
  misma red comparamos vectores de 1 024 (`layer3`), 2 048 y 4 096 (`layer4` con *pooling* promedio y máximo). En
  validación, el QNN obtiene 0.362, **0.620** y 0.580 de F1 (tres semillas); 2 048 es el mejor y el más estable.
- **Anexo B: ¿por qué 12 variables?** Con 6 qubits el circuito admite de 6 a 18 variables. Barrimos $d = 6, 8, \dots, 18$
  con tres semillas: el F1 sube hasta $d = 12$ (0.620) y luego se aplana; 12, 14 y 18 quedan empatados dentro del ruido.
  Elegimos 12 por la regla de un error estándar (el menor $d$ empatado con el mejor), porque es el más estable
  entre semillas (± 0.006), tiene menos parámetros y es el caso simétrico $d = 2n$.
- **Anexo C: mejoras al circuito.** Teoría de cada pieza (rotación general $R_ZR_YR_Z$, los "bloques"
  de Pérez-Salinas, compuertas de entrelazamiento, re-subida y frecuencias de Fourier) y seis experimentos con tres
  semillas, decididos con validación y a igual número de parámetros:
  - **E1 (rotaciones):** los ejes $R_Y,R_Z$ de la pre-entrega son los mejores (0.620); $R_ZR_YR_Z$ y Pérez-Salinas empatan, y Pérez-Salinas usa menos compuertas.
  - **E2 (segunda compuerta):** con la capa de Pérez-Salinas, CZ y CRZ son peores que CNOT (0.45 y 0.47 contra 0.59). Con la capa de la pre-entrega, CZ queda igual dentro del ruido (0.607 ± 0.045 contra 0.620) y CRZ y CRY suben (0.658 y 0.678), pero con 30 parámetros más; a igual tamaño, CRY da 0.62. Sin entrelazar, 0.17.
  - **E3 (un qubit):** basta para la especie (0.989, sin CNOT); no para 12 o 25 razas (0.41 y 0.28).
  - **E4 y E5 (re-subida):** a igual número de parámetros, sin re-subida gana siempre (plano 0.731 contra 0.641; gato 0.834 contra 0.754; perro 0.805 contra 0.759).
  - **E6 (fotos volteadas):** ayuda a las etapas de raza.
  - **Modelos finales en prueba** y su costo en Qiskit: la especie pasa de 12 CNOT a 0; las razas usan más CNOT (36 y 45).
- **Anexo D: ¿dónde podría ganar lo cuántico?** Teoría de los kernels cuánticos (fidelidad, relación con los
  clasificadores variacionales, por qué sin entrelazamiento el kernel es clásico, ancho de banda y concentración,
  kernel proyectado) y de la generalización con pocos datos (cota de Caro et al.). Dos experimentos:
  - **E1 (kernel cuántico):** SVM con kernel de fidelidad ($r = 1, 2, 3$), proyectado y RBF. En prueba, 0.822 – 0.824 los cuánticos, 0.807 el proyectado, 0.829 el RBF y 0.822 la regresión logística. Con *shots*: 0.785 con 1 000 por circuito, y harían falta 16.4 millones de circuitos.
  - **E2 (pocos datos):** 5, 10, 20, 40 y todas las fotos por raza. El QNN es el peor en todos los tamaños (0.39 con 5 fotos contra 0.74 de la regresión logística); el kernel cuántico sigue al RBF a 0.015 o menos.
- **Anexo E: el modelo final en una computadora cuántica real.** Los tres circuitos del jerárquico final se escriben
  en Qiskit (coinciden con PennyLane hasta 1e-15), se adaptan a la máquina y se ejecutan con `SamplerV2` sobre 148
  fotos de prueba (4 por raza, elegidas con semilla fija) y 1 024 *shots* por circuito. Todo se compara en las mismas
  fotos:
  - **Exactitud:** 79.1 % exacto, 77.5 % solo con el muestreo, 73.6 % con ruido simulado (`FakeFez`) y **75.0 % en
    `ibm_marrakesh`**. La diferencia con el exacto no es concluyente con 148 fotos (prueba de signos, $p = 0.26$).
  - **Costo de la conectividad:** 36 y 45 CNOT se vuelven 87 y 129 CZ. El ruido se nota en las frecuencias (distancia
    de variación total de 0.13 y 0.19 respecto al exacto), pero la raza predicha coincide con la del simulador exacto
    en 82 % de las fotos (92 % solo con el muestreo).
  - **Especie:** con un qubit, 142 de 148 aciertos, uno menos que el simulador.
  - **Mitigación de errores:** con desacoplamiento dinámico y *twirling*, en los mismos qubits, 71.6 % (106 de 148). No
    ayudó; frente a la corrida sin mitigación la diferencia no es concluyente ($p = 0.47$).
  - **Tiempo de máquina:** 166 segundos para las 148 fotos (185 con mitigación). El cuaderno se puede volver a ejecutar sin cuenta de
    IBM: lee los pesos, los identificadores de los trabajos y las cuentas de la carpeta `ibm/`.
- **Anexo F: comprobaciones de las conclusiones.** Cuatro afirmaciones del proyecto se apoyaban en comparaciones
  incompletas; aquí está el experimento que faltaba en cada una (tres semillas, F1 en prueba):
  - **Circuito o datos:** el jerárquico de la pre-entrega con fotos volteadas da 0.753. De los 8.2 puntos de mejora,
    entre 5.5 y 6.7 son del circuito y entre 1.5 y 2.8 de las fotos volteadas.
  - **Jerarquía:** el plano nuevo de 241 parámetros con fotos volteadas da 0.797, contra 0.820 del jerárquico. La
    jerarquía aporta 1.0 puntos sin fotos volteadas y 2.3 con ellas (en la pre-entrega, casi 4).
  - **Entrelazamiento:** con lectura ⟨Z⟩ y matriz aprendida, el circuito sin CNOT da 0.762 y con CNOT 0.735. El
    entrelazamiento solo es indispensable para la lectura por estados base.
  - **Clásicos con su propia reducción:** la regresión logística plana sube a 0.854 y la jerárquica a 0.875.
  - También convierte las desviaciones del proyecto de poblacionales a muestrales.

## Reproducibilidad

- Entorno: Python 3.11 con PennyLane 0.45.1 (la misma versión de los laboratorios), Qiskit 2.6, scikit-learn, PyTorch y torchvision.
  Por ejemplo: `python -m venv .venv`, luego `pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu`
  y `pip install pennylane==0.45.1 qiskit scikit-learn pandas matplotlib ipykernel pylatexenc`.
  El Anexo E necesita además `pip install qiskit-ibm-runtime qiskit-aer`.
- Ejecutar el cuaderno completo. Si no encuentra `data/`, descarga el conjunto y extrae las características
  (se hace una sola vez; unos 5 minutos en CPU, más unos 2 para las fotos volteadas). El resto del cuaderno corre en
  unos 25 minutos en CPU; el Anexo A tardó unos 100 en nuestra ejecución y el Anexo B unos 17 con 6 procesos en
  paralelo; el Anexo C, en unos 15 con 6 procesos, el Anexo D en unos 25 y los anexos E y F en unos 3 cada uno (leen
  resultados guardados: el E no necesita cuenta de IBM y el F no vuelve a entrenar; si se borra
  `anexo_f_resultados.json`, entrena de nuevo en unos 17 minutos).
- La variable `MODO_RAPIDO` (al inicio del cuaderno) se pone en `True` para una corrida corta de prueba; el valor por
  defecto `False` reproduce los resultados de este documento.
- Semillas fijas: partición con `SEED` y semillas 0, 1 y 2 para el QNN.

## Referencias

- Parkhi, Vedaldi, Zisserman & Jawahar (2012). *Cats and Dogs*. CVPR.
- He, Zhang, Ren & Sun (2016). *Deep residual learning for image recognition*. CVPR.
- Pérez-Salinas et al. (2020). *Data re-uploading for a universal quantum classifier*. Quantum 4, 226.
- Schuld, Sweke & Meyer (2021). *Effect of data encoding on the expressive power of variational quantum-machine-learning models*. Phys. Rev. A 103, 032430.
- Bergholm et al. (2018). *PennyLane: Automatic differentiation of hybrid quantum-classical computations*.
- Pérez-Salinas et al. (2021). *One qubit as a universal approximant*. Phys. Rev. A 104, 012405.
- Shorten & Khoshgoftaar (2019). *A survey on image data augmentation for deep learning*. Journal of Big Data 6, 60.
- Havlíček et al. (2019). *Supervised learning with quantum-enhanced feature spaces*. Nature 567, 209–212.
- Schuld (2021). *Supervised quantum machine learning models are kernel methods*. arXiv:2101.11020.
- Huang et al. (2021). *Power of data in quantum machine learning*. Nature Communications 12, 2631.
- Caro et al. (2022). *Generalization in quantum machine learning from few training data*. Nature Communications 13, 4919.
