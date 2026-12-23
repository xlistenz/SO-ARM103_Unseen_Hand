# SO-ARM103 · Unseen Hand

[English](../en/README.md) · [繁體中文](../zh-TW/README.md) · [हिन्दी](../hi/README.md) · **Español** · [Français](../fr/README.md) · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · [Português](../pt/README.md) · [Bahasa Indonesia](../id/README.md) · [日本語](../ja/README.md)

**Montaje y cableado en 3D** · [Brazo líder · 21 pasos](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=es#L/prep) · [Brazo seguidor · 32 pasos](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=es#F/prep) · [Cable de la cámara](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=es#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　Combina **03 v0.2.2** con 01, 02 y 04 de v0.2.1. El proyecto naranja ya incluye una F50I en lugar de la F50 de los planos anteriores. Si ya imprimiste la versión anterior, imprime solo F50I. Prescinde de la antigua abrazadera del motor.
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 Violeta](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Naranja](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Montaje y pruebas](BUILD.md) · [Catálogo de piezas](PARTS.md) · [Lista de comprobación interactiva](../../print/v0.2.2/Checklist.html#es) · [Manual ilustrado](../../engineering/Guide_zh-TW.pdf)

<a id="f50i"></a>

## F50I · Soporte de pinza con anclaje integrado para la cámara B201

[Página del proyecto](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=es) · [Comprobar la separación de los orificios de F50I](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=es#checker) · [Montaje en 3D](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=es#service) · [Guía en chino tradicional](../f50i/F50_B201_Guide_zh-Hant.pdf)

**[Proyecto naranja completo · 03](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf)** · [Solo F50I](../f50i/print/F50I_Orange_B201_X1C_PETG.3mf) · [Plantilla · 1:1](../f50i/F50I_Fit_1to1.pdf) · [Pieza de prueba opcional](../f50i/optional_fit/TEST_ONLY_B201_M2p5.3mf)

| ![Soporte de pinza con anclaje integrado para la cámara B201](../f50i/images/hero_1800.png) | ![B201 · M2.5 × 9 mm](../f50i/images/standoffs_1600.png) |
|---|---|

Mide la separación horizontal y vertical entre los centros de los orificios interiores de la placa B201 (IMX291) de 38 × 38 × 1,5 mm. Deben formar un cuadrado de 27,8 a 29,2 mm de lado. Los 28 mm se estimaron a partir de una foto. Falta comprobar el ajuste físico.

1. Desconecta la alimentación y el USB. Fija F50I a J5, instala F6 y F61 y **monta F60 antes que la cámara** para evitar que choque con el objetivo.
2. En la mesa, orienta el objetivo hacia ti. Introduce dos de los cuatro tornillos M2,5 × 5 mm por los orificios interiores superior izquierdo e inferior derecho. Fija por detrás dos separadores de latón M2,5 × 9 mm con rosca hembra en ambos extremos.
3. Desliza la cámara cuesta abajo dejando unos 2 mm entre los separadores y la superficie. Alinea las ranuras, apoya los separadores y coloca los otros dos tornillos desde atrás. Comprueba el espacio para el conector y pasa el cable USB por la abertura central hasta F52, con holgura en la muñeca.

Dos brazos para enseñar un movimiento con la mano. El operador guía la empuñadura del brazo de mando y acciona un gatillo. El brazo seguidor está diseñado para reproducir el gesto y mover dos dedos paralelos mediante un piñón y dos cremalleras opuestas.

**[Guía de montaje y pruebas](BUILD.md)** · [Lista de materiales](../../engineering/01_inputs/BOM.csv) · [Visor de piezas](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html)

![Vista frontal · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

El brazo de mando, morado y verde, lleva la empuñadura. El seguidor, naranja y rojo, lleva la pinza paralela.　[**Galería · 18 PNG**](GALLERY.md)

> **UH02H · edición J · prototipo digital.** Se han comprobado los modelos y el laminado. Queda por medir el comportamiento del conjunto físico. La carga de 100 g es un objetivo de ensayo. Evita la extensión máxima incluso en vacío. El proyecto contiene simulaciones locales y archivos de fabricación. El control de motores requiere una implementación independiente.

## Por dónde empezar

**[Paquete de taller · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Archivo completo de ingeniería · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Sumas de verificación](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> Los archivos v0.2.0 conservan los proyectos 01 y 03 originales. Usa las versiones actualizadas de los enlaces anteriores.

[00 · Probetas de ajuste](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · v0.2.2](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html#F50I)

Descomprime la carpeta completa y abre `START.html` localmente en Chrome o Edge. En el repositorio, el punto de entrada es [engineering/START.html](../../engineering/START.html). Para identificar una pieza, abre [Service.html](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html) en local y busca su código en la lista superior derecha. Por ejemplo, `F52` corresponde a la tapa de salida de la cámara, en la primera placa roja. Exporta los registros JSON antes de cerrar. El PDF interactivo guarda sus propias marcas por separado.

La interfaz de ingeniería y los PDF originales están en chino tradicional. Las siglas inglesas se conservan en las ilustraciones y los archivos. **L** significa *Leader* (mando), **F** significa *Follower* (seguidor), **BUS** identifica los cables de los servos y **CAM** el espacio reservado para la cámara. Las referencias izquierda y derecha de la pinza aparecen al final del código, como en F62L y F62R.

## Cuatro proyectos de PETG para una pareja de brazos

| Proyecto 3MF | Contenido | Piezas | Placas | PETG | Tiempo |
|---|---|---:|---:|---:|---:|
| [01 Violeta](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | Mando, estructura y gatillo | 11 | 2 | 442,50 g | 44 h 08 |
| [02 Verde](../../print/v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | Empuñadura L51 y ocho tapas | 9 | 2 | 61,55 g | 7 h 16 |
| [03 Naranja](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | Seguidor, estructura y transmisión · F50I | 18 | 4 | 469,53 g | 48 h 41 |
| [04 Rojo](../../print/v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | Dos dedos y 16 tapas | 18 | 2 | 74,72 g | 13 h 11 |
| **Total** | **J** | **56** | **10** | **1 048,30 g** | **113 h 15** |

El cálculo incluye soportes y bordes de adhesión. Suma aparte las probetas, los útiles y las reimpresiones. Cada archivo usa un solo filamento y se puede imprimir sin AMS. Antes de dedicar más de cuatro días de máquina al juego completo, empieza por las [probetas 00](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf).

## Cómo se diseñaron las ramas

La [optimización topológica](../../engineering/06_design/Topology.html) reunió 16 estudios tridimensionales y 2 234 iteraciones. Los mapas de densidad y energía de deformación guiaron la reconstrucción de nervios redondeados e imprimibles. Se reservaron superficies de apoyo, guías, dentado, accesos de tornillo y pasos de cable. Puedes comparar los [diseños desde el mismo ángulo](../../engineering/04_cad/comparison/index.html) y examinar la [repetibilidad del cálculo](../../engineering/03_analysis/volume/repeatability.json).

En [840 comparaciones visuales](../../engineering/06_design/conceal/paths.html), las tapas largas redujeron el área visible proyectada de los cables de los servos en un 44,1 % frente a las cortas. Al incluir la ruta de cámara, la reducción fue del 40,9 %. La comparación excluye conectores, sombras y ocultación entre brazos. Se mantienen curvas libres junto a los ejes para que el cable pueda moverse.

## Mecanismos y movimiento

Las imágenes proceden del modelo CAD y de simulaciones. La fuerza de agarre y la carga útil aún deben medirse en el prototipo físico.

| ![Estructura abierta del antebrazo L30](../images/j/02_Branch_frame.png) | ![Tapas verdes desmontables](../images/j/04_Cable_covers.png) |
|---|---|
| **Estructura abierta del antebrazo L30**  <br>Los nervios se bifurcan alrededor de los huecos y se unen en los anclajes macizos de ambos extremos. | **Tapas verdes desmontables**  <br>Al retirar las tapas se accede al cableado de los servos. La holgura del cable permite que giren las articulaciones. |
| ![Despiece de la pinza paralela](../images/j/06_Parallel_gripper.png) | ![Simulación de agarre del bloque B1](../images/j/07_Grip_simulation.png) |
| **Despiece de la pinza paralela**  <br>El piñón F61 mueve las dos cremalleras en sentidos opuestos. Ambos dedos se deslizan sobre las mismas dos varillas. | **Simulación de agarre del bloque B1**  <br>Los dedos se cierran simétricamente sobre los 40 mm de ancho del bloque sin desplazar el centro de la abertura. |
| ![Simulación de seguimiento](../images/j/01_Teleoperation.png) | ![Simulación de traslado sobre un obstáculo bajo](../images/j/08_Transfer_simulation.png) |
| **Simulación de seguimiento**  <br>El brazo naranja reproduce la postura del morado mientras sujeta el bloque azul. | **Simulación de traslado sobre un obstáculo bajo**  <br>El cubo de 75 mm de arista permite ver el espacio que queda entre su base y el obstáculo durante el recorrido. |

[Galería · 18 PNG](GALLERY.md)

## Archivos de ingeniería y procedencia

[STEP L](../../engineering/04_cad/UH02H_Leader.step) · [STEP F](../../engineering/04_cad/UH02H_Follower.step) · [STEP F60–F65](../f50i/reference/SO103_F50I_Gripper_40mm.step) · [URDF](../../engineering/04_cad/kinematics/README.md) · [STEP/STL](../../engineering/04_cad/production_parts.json)

El sistema retoma el método de enseñanza y las interfaces de los servos de [SO-101](https://github.com/TheRobotStudio/SO-ARM100) y adapta la pinza paralela de [SO-102](https://github.com/roboninecom/SO-ARM102). Consulta los [cambios y créditos](../../engineering/NOTICE.md) y las [licencias por componente](../../LICENSING.md) antes de redistribuirlo.

[Montaje y pruebas](BUILD.md) · [Catálogo de piezas](PARTS.md) · [Engineering](../../docs/ENGINEERING.md) · [GitHub Releases](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases) · [LICENSE](../../LICENSING.md)
