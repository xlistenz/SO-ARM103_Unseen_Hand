# SO-ARM103 · Unseen Hand · UH02H / J

[English](../en/BUILD.md) · [繁體中文](../zh-TW/BUILD.md) · [हिन्दी](../hi/BUILD.md) · **Español** · [Français](../fr/BUILD.md) · [العربية](../ar/BUILD.md) · [বাংলা](../bn/BUILD.md) · [Русский](../ru/BUILD.md) · [Português](../pt/BUILD.md) · [Bahasa Indonesia](../id/BUILD.md) · [日本語](../ja/BUILD.md)

**Montaje y cableado en 3D** · [Brazo líder · 21 pasos](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=es#L/prep) · [Brazo seguidor · 32 pasos](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=es#F/prep) · [Cable de la cámara](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=es#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　Combina **03 v0.2.2** con 01, 02 y 04 de v0.2.1. El proyecto naranja ya incluye una F50I en lugar de la F50 de los planos anteriores. Si ya imprimiste la versión anterior, imprime solo F50I. Prescinde de la antigua abrazadera del motor.
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 Violeta](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Naranja](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Descripción general](README.md) · [Catálogo de piezas](PARTS.md) · [Lista de comprobación interactiva](../../print/v0.2.2/Checklist.html#es) · [Manual ilustrado](../../engineering/Guide_zh-TW.pdf)

## F50I · [Soporte de pinza con anclaje integrado para la cámara B201](README.md#f50i)

Desconecta la alimentación y el USB. Fija F50I a J5, instala F6 y F61 y **monta F60 antes que la cámara** para evitar que choque con el objetivo.

Con la muñeca separada de J4 y J5 y F6 desconectados, desliza F6 desde el lado +X. Coloca los cuatro tornillos PA2 × 6 traseros, primero 41 y 48 y luego 47 y 46 por los orificios de servicio de F40. Conecta J5 antes de cerrar la muñeca.

[Página del proyecto](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=es) · [Comprobar la separación de los orificios de F50I](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=es#checker) · [Montaje en 3D](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=es#service) · [Guía en chino tradicional](../f50i/F50_B201_Guide_zh-Hant.pdf)

## Montaje, ajuste y validación

[Volver a los cuatro proyectos 3MF](README.md) · [Manual ilustrado](../../engineering/Guide_zh-TW.pdf) · [Ficha A4](../../workshop/FieldCard_zh-TW.pdf)

**[Paquete de taller · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Archivo completo de ingeniería · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Sumas de verificación](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> Los archivos v0.2.0 conservan los proyectos 01 y 03 originales. Usa las versiones actualizadas de los enlaces anteriores.

[00 · Probetas de ajuste](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

Trabaja con los brazos sujetos y desconectados de la alimentación y del USB. Usa el [visor de montaje](../../engineering/UnseenHand.html) para verificar el orden, el lado y la orientación de cada pieza. Los documentos técnicos y las interfaces originales están en chino tradicional. Sigue los códigos ingleses de las figuras y consulta las páginas 7–10 del manual para los colores, 45–67 para las tapas y 104–105 para el laminado y los pares.

## 1 · Comprueba el kit antes de imprimir

Compara el contenido real de un [Pro Kit](https://robotkingdom.com.tw/product/so-arm101-ai-arm-kit-pro-3d/) con la [lista de materiales](../../engineering/01_inputs/BOM.csv), la [asignación de tornillos por orificio](../../engineering/01_inputs/Fasteners.csv) y la [tabla de cables](../../engineering/01_inputs/BUS_lengths.csv). Las cantidades son requisitos de diseño. Verifica especialmente las bolsas de tornillos y las longitudes disponibles.

- **L** · C044 × 2 (L1, L3), C001 × 1 (L2), C046 × 3 (L4–L6). **F** · C018 × 6 (F1–F6).
- Dos placas XIAO, dos fuentes con sus cables de alimentación, dos cables de datos USB-C, cuatro sargentos de mesa y doce tramos de cable de bus.
- Doce discos de accionamiento H y ocho discos posteriores I. Para L se necesitan 46 tornillos M3 × 6 y 29 autorroscantes PA2 × 6. Para F, 44 y 31 respectivamente. Los 90 M3 incluyen los tornillos centrales.
- Solo para la pinza, añade dos varillas lisas de Ø6 × 125 mm sin cortar y dos rodamientos de bolas con brida MF106 de 6 × 10 × 3 mm. Estos últimos apoyan las cremalleras por detrás. Los dedos se deslizan directamente por las varillas.

> **Mantén el equipo desconectado hasta aclarar la alimentación.** La ficha del kit indica servos de mando de 7,4 V y una fuente de 5 V. [FEETECH C001](https://ftservo.github.io/ftservo-wiki/products/models/st-3215-c001/main/) especifica 6–7,4 V. Contrasta etiquetas, placas, polaridad y conexiones con el proveedor. Nunca conectes los 12 V del seguidor al mando.

## 2 · Empieza con las probetas

1. Abre [00](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf) como proyecto en Bambu Studio. Comprueba el [perfil](../../engineering/05_bambu/saved_parameters.json) para X1 Carbon, boquilla de 0,4 mm, placa de PEI texturizada y Generic PETG. Valores iniciales de boquilla y cama de 255 y 70 °C, primera capa de 0,20 mm, límite volumétrico de 10 mm³/s y factor de flujo de 0,95. Comprueba el secado y la calibración de cada bobina.
2. Imprime primero 00A para comprobar los ajustes, después 00B para la transmisión y 00C para las ramas finas. Son 28 muestras, 97,78 g y 14 h 53 por juego. Mide la brida del MF106 y ensaya Q06, Q07 y Q10. El modelo presupone Ø11,2 mm y 0,6 mm de espesor. Comprueba que ambas correderas se muevan sin atascarse.
3. El encaje H sobresale 0,21 mm por lado. Si Q12 y Q13 siguen demasiado apretadas tras enfriarlas y limpiarlas, prueba la [muestra corta VJ](../../engineering/05_bambu/options/UnseenHand_Fit_Options_X1C_PETG_v02.3mf) de 0,16 mm. Solo si funciona, sustituye las tapas afectadas por sus [variantes J016](../../engineering/05_bambu/colors/J016/). Evita superponerlas. Revisa las marcas tras diez ciclos de montaje y desmontaje.
4. Imprime los cuatro proyectos J una sola vez. Conserva orientación, soportes, modificadores y ajustes por pieza. Cada archivo vuelve a numerar las placas desde 1. Consulta el [inventario](../../print/v0.2.2/checks/parts.csv) y los [cortes de soportes](../../engineering/Supports.html). Limpia sobre todo L02, F02 y la cara posterior de los eslabones largos. Imprime las [plantillas](../../engineering/Templates_1to1_zh-TW.pdf) al 100 % y mide la regla de control.

## 3 · Monta ambos brazos por subconjuntos

<p align="center">
  <img src="../../engineering/06_design/colors/J_L1.png" width="46%" alt="Mando">
  <img src="../../engineering/06_design/colors/J_F1.png" width="46%" alt="Seguidor">
</p>

1. Usa el prefijo L o F según el brazo. Fija cada base 00 con dos sargentos. Comprueba el centrado de J1, los dos discos y el tornillo central antes de introducir el servo. Sigue la vista de montaje para el soporte 01, la placa 02 y la plataforma giratoria 10. Deja libres los conectores.
2. Coloca el asiento 11 sin apretarlo todavía. Introduce J2 desde arriba y fija con cuatro PA2. Desliza la horquilla 20 sobre ambos discos sin abrirla a la fuerza. Asienta ambas caras antes de instalar cuatro M3 por lado. Monta J3 en 20 y encaja 30 sobre los dos discos. Presenta 31 en el extremo de 30 y fija J4 con cuatro PA2.
3. Monta la muñeca aparte. Inserta J5 sin disco en 40 y fíjalo con dos PA2. Centra el disco, instala el M3 central y fija L50 / F50I con cuatro M3 mientras tengas acceso. En L, desliza L51 desde abajo, alinea las superficies y fija con un PA2. Comprueba el sentido de J6 antes de atornillar el gatillo L60 al disco.
4. En F, fija F6 a F50I con los cuatro PA2. Usa los orificios de servicio de F40 para alcanzar los interiores. Ensaya Q08. Alinea los cuatro tetones del piñón F61 de 18 dientes con el disco y coloca el M3 central. Si no apoyan todos a la vez, detente. El reparto desigual puede reducir el factor de seguridad por debajo de 1. Nunca corrijas la excentricidad apretando el tornillo.
5. Conecta J5 antes de cerrar la muñeca. Encaja el conjunto sobre los discos de J4 sin atrapar el mazo bajo la horquilla. Coloca cuatro M3 en cada cara.

## 4 · Sincroniza la pinza

<p align="center">
  <img src="../../engineering/04_cad/illustrations/exG.png" width="30%" alt="F50–F65">
  <img src="../../engineering/04_cad/illustrations/seat.png" width="30%" alt="MF106 / F65">
  <img src="../../engineering/04_cad/illustrations/rods.png" width="30%" alt="F62L / F62R">
</p>

<p align="center">
  <img src="../../engineering/04_cad/illustrations/comb.png" width="30%" alt="T74">
  <img src="../../engineering/04_cad/illustrations/gauge.png" width="30%" alt="T82">
  <img src="../../engineering/04_cad/illustrations/engage.png" width="30%" alt="F61 / F63">
</p>

_Los colores de los esquemas ayudan a identificar las piezas. Para imprimir sigue la lista de placas J._

1. Sigue la [secuencia](../../engineering/02_mechanism/assembly_sequence.json) y el capítulo D del manual. Coloca ambos MF106 en F60, con la brida hacia F65. Cada arandela F65 debe sujetar solo el aro interior. Comprueba el giro libre del exterior tras instalar los M3.
2. Fuera del bastidor, pasa cada varilla por ambos dedos F62L y F62R. Las caras de contacto deben quedar enfrentadas. Centra las varillas y mantén 32 mm entre ejes. Con el calibre T74 entre los dedos, desplaza las cremalleras F63 hacia dentro sin instalar los pasadores F64.
3. Encaja verticalmente los cuatro extremos en sus alojamientos sin cargar los dientes. Retira T74 y mantén 74 mm de apertura. Desplaza las cremalleras hacia fuera hasta los topes e introduce los pasadores por detrás.
4. Usa T82 para engranar a 82 mm, con cada cara a 41 mm del centro. Comprueba el engrane uniforme y los tres orificios de fijación antes de cerrar el bastidor. Retira todos los calibres. La apertura geométrica es de 0 a 84 mm. Reserva margen en ambos extremos para los límites de control.

## 5 · Cableado y mantenimiento

| Mando / Seguidor | Tapas de cables |
|---|---|
| Mando · BUS | <bdi dir="ltr">L03 · L04 · L23 · L22 · L33 · L32 · L42 · L43</bdi> |
| Seguidor · BUS | <bdi dir="ltr">F03 · F04 · F23 · F22 · F33 · F32 · F42 · F43</bdi> |
| Seguidor · CAM | <bdi dir="ltr">F05 · F13 · F25 · F24 · F35 · F34 · F41 · F52</bdi> |

Para sacar el cable de la cámara, retira primero F52 y después F41. Deja que el cable se deslice bajo F13.

Introduce los cables lateralmente, dejando curvas libres en la base, el hombro y la muñeca. El modelo considera Ø3,2 mm para BUS. En el tramo 34, mide unos 145,6 mm útiles de cable flexible entre conectores para el recorrido previsto. Revisa 45b y 56 al mover la muñeca. Para retirar F43, libera las pestañas y levanta unos 2,5 mm. Continúa en diagonal hacia el codo para evitar 56b. Consulta el [visor](../../workshop/Service.html) para cada tapa.

CAM reserva un recorrido de unos 684 mm para un cable de Ø4 mm. Comprueba el paso del conector y la holgura en movimiento. La cámara, el cable, los separadores y los tornillos quedan fuera del kit. Puedes dejar vacío el canal con las tapas colocadas.

## 6 · Evalúa los límites y registra los ensayos

La [simulación de par](../../engineering/03_analysis/colours/torque.csv) de la trayectoria plana a 160 mm con 100 g estima picos de 0,736 N·m en J2 y 0,786 N·m en J3, incluido el margen previsto. A la extensión máxima de 482,8 mm se estiman 1,423 N·m en vacío y 1,866 N·m con 100 g. Ambos exceden los 0,981 N·m nominales de referencia del [C018](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/). Evita esa postura. De 18 escenarios de distintas cargas, 18 pasan el criterio de par con la configuración básica, 16 con un 5 % más de masa plástica y 8 al añadir una cámara de 30 g y cable de 15 g a la versión básica.

Tras validar la alimentación y con un sistema de control adecuado, comprueba identificadores, ceros, sentidos, límites por software y correspondencia entre gatillo y apertura. Empieza despacio, cerca de la base, sin cámara ni carga. Solo si funciona bien, ensaya 50 g y luego 100 g. [Registra](../../engineering/Fit_Check.html) corriente, calentamiento, flexión, deslizamiento y repetibilidad. Para ante cables tensos, tapas sueltas, dientes trabados, grietas o blanqueamiento del PETG.

## 7 · Reproduce los resultados y contribuye

Desde la raíz del repositorio, comprueba la copia intacta con Python 3.12 en Windows. Si descargaste el paquete completo, entra en `v02` en lugar de `engineering`. La verificación usa la biblioteca estándar y no envía trabajos de impresión.

~~~powershell
cd engineering
py -3.12 src/verify.py
~~~

Para modificar el diseño, sigue las [instrucciones de reconstrucción](../../engineering/src/README.md) en un directorio vacío con un entorno virtual y las [dependencias indicadas](../../engineering/src/requirements.txt). Documenta pieza, revisión, material, orientación, versión de Bambu Studio y mediciones antes y después. Adjunta un caso reproducible y distingue resultados simulados de observaciones físicas. Conserva los [avisos](../../engineering/NOTICE.md) y las [licencias](../../LICENSING.md).

![Tapas de cables · BUS / CAM](../../workshop/cable-map.png)

[Descripción general](README.md) · [Catálogo de piezas](PARTS.md) · [Lista de comprobación interactiva](../../print/v0.2.2/Checklist.html#es) · [Manual ilustrado](../../engineering/Guide_zh-TW.pdf)
