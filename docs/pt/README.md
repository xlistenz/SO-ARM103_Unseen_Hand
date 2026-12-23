# SO-ARM103 · Unseen Hand

[English](../en/README.md) · [繁體中文](../zh-TW/README.md) · [हिन्दी](../hi/README.md) · [Español](../es/README.md) · [Français](../fr/README.md) · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · **Português** · [Bahasa Indonesia](../id/README.md) · [日本語](../ja/README.md)

**Montagem e cabeamento em 3D** · [Braço líder · 21 etapas](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=pt#L/prep) · [Braço seguidor · 32 etapas](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=pt#F/prep) · [Cabo da câmera](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=pt#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　Use **03 v0.2.2** com 01, 02 e 04 da v0.2.1. O projeto laranja já inclui uma peça F50I no lugar da F50 dos desenhos anteriores. Se você já imprimiu a versão anterior, imprima apenas a F50I. Dispense a presilha antiga do motor.
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 Roxo](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Laranja](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Montagem e testes](BUILD.md) · [Catálogo de peças](PARTS.md) · [Lista de verificação interativa](../../print/v0.2.2/Checklist.html#pt) · [Manual ilustrado](../../engineering/Guide_zh-TW.pdf)

<a id="f50i"></a>

## F50I · Suporte da garra com fixação integrada para a câmera B201

[Página do projeto](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=pt) · [Conferir a distância entre os furos do F50I](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=pt#checker) · [Montagem em 3D](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=pt#service) · [Guia em chinês tradicional](../f50i/F50_B201_Guide_zh-Hant.pdf)

**[Projeto laranja completo · 03](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf)** · [Apenas F50I](../f50i/print/F50I_Orange_B201_X1C_PETG.3mf) · [Gabarito · 1:1](../f50i/F50I_Fit_1to1.pdf) · [Peça de teste opcional](../f50i/optional_fit/TEST_ONLY_B201_M2p5.3mf)

| ![Suporte da garra com fixação integrada para a câmera B201](../f50i/images/hero_1800.png) | ![B201 · M2.5 × 9 mm](../f50i/images/standoffs_1600.png) |
|---|---|

Meça as distâncias horizontal e vertical entre os centros dos furos internos da placa B201 (IMX291) de 38 × 38 × 1,5 mm. Os furos devem formar um quadrado com lado de 27,8 a 29,2 mm. A medida de 28 mm foi estimada por foto. O encaixe físico ainda não foi testado.

1. Desconecte a alimentação e o USB. Fixe a F50I em J5, instale F6 e F61 e **monte a F60 antes da câmera** para evitar que a estrutura bata na lente.
2. Na bancada, vire a lente para você. Passe dois dos quatro parafusos M2,5 × 5 mm pelos furos internos superior esquerdo e inferior direito. Prenda atrás da placa dois espaçadores de latão M2,5 × 9 mm com rosca interna nas duas pontas.
3. Deslize a câmera para baixo mantendo cerca de 2 mm entre os espaçadores e a face inclinada. Alinhe os rasgos, encoste os espaçadores e coloque os dois parafusos restantes por trás. Confira o espaço para o conector e passe o cabo USB pela abertura central até F52, deixando folga no pulso.

Dois braços para ensinar um movimento à mão. O operador guia a empunhadura do braço de comando e aciona um gatilho. O braço seguidor foi projetado para reproduzir o gesto e mover dois dedos paralelos por meio de um pinhão e duas cremalheiras opostas.

**[Guia de montagem e testes](BUILD.md)** · [Lista de materiais](../../engineering/01_inputs/BOM.csv) · [Visualizador de peças](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html)

![Vista frontal · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

O braço de comando, roxo e verde, tem uma empunhadura. O braço seguidor, laranja e vermelho, tem uma garra paralela.　[**Galeria · 18 PNG**](GALLERY.md)

> **UH02H · edição J · protótipo digital.** A geometria e o fatiamento foram verificados. O desempenho do conjunto físico ainda precisa ser medido. A carga de 100 g é uma meta de teste. Evite a extensão máxima mesmo sem carga. O projeto inclui simulações locais e arquivos de fabricação. O controle dos motores exige uma implementação independente.

## Por onde começar

**[Pacote de oficina · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Arquivo completo de engenharia · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Somas de verificação](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> Os pacotes v0.2.0 ainda contêm os projetos 01 e 03 originais. Use as versões atualizadas nos links acima.

[00 · Corpos de prova de encaixe](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · v0.2.2](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html#F50I)

Extraia a pasta inteira e abra `START.html` localmente no Chrome ou Edge. No repositório, comece por [engineering/START.html](../../engineering/START.html). Para localizar uma peça, abra [Service.html](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html) localmente e pesquise pelo código na lista no canto superior direito. Por exemplo, `F52` é a tampa da saída do cabo da câmera, na primeira mesa vermelha. Exporte os registros em JSON antes de sair. O PDF interativo mantém suas próprias marcações.

A interface de engenharia e os PDFs originais estão em chinês tradicional. Os códigos em inglês são os mesmos nas ilustrações e nos arquivos. **L** indica *Leader* (comando), **F** indica *Follower* (seguidor), **BUS** identifica os cabos dos servos e **CAM** a passagem reservada para a câmera. Na garra, o lado esquerdo ou direito aparece no fim do código, como em F62L e F62R.

## Quatro projetos de PETG para um par de braços

| Projeto 3MF | Conteúdo | Peças | Mesas | PETG | Tempo |
|---|---|---:|---:|---:|---:|
| [01 Roxo](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | Comando, estrutura e gatilho | 11 | 2 | 442,50 g | 44 h 08 |
| [02 Verde](../../print/v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | Empunhadura L51 e oito tampas | 9 | 2 | 61,55 g | 7 h 16 |
| [03 Laranja](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | Seguidor, estrutura e transmissão · F50I | 18 | 4 | 469,53 g | 48 h 41 |
| [04 Vermelho](../../print/v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | Dois dedos e 16 tampas | 18 | 2 | 74,72 g | 13 h 11 |
| **Total** | **J** | **56** | **10** | **1 048,30 g** | **113 h 15** |

A estimativa inclui suportes e bordas de adesão. Reserve material extra para corpos de prova, gabaritos e reimpressões. Cada arquivo usa um único filamento e dispensa AMS. Antes de reservar mais de quatro dias de impressão para o conjunto, comece pelos [corpos de prova 00](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf).

## Como surgiram as ramificações

A [otimização topológica](../../engineering/06_design/Topology.html) reuniu 16 estudos tridimensionais e 2 234 iterações. Os mapas de densidade e energia de deformação orientaram a reconstrução das nervuras arredondadas e imprimíveis. Foram preservadas as superfícies de apoio, as guias, os dentes, os acessos aos parafusos e as passagens de cabos. Compare as [variantes pelo mesmo ângulo](../../engineering/04_cad/comparison/index.html) e examine a [repetibilidade do cálculo](../../engineering/03_analysis/volume/repeatability.json).

Em [840 comparações visuais](../../engineering/06_design/conceal/paths.html), as tampas longas reduziram em 44,1% a área visível projetada dos cabos dos servos em relação às curtas. Incluindo o trajeto da câmera, a redução foi de 40,9%. A comparação exclui conectores, sombras e sobreposição entre os braços. Curvas livres junto aos eixos permitem que os cabos acompanhem o movimento.

## Mecanismos e movimentos

As imagens vêm do modelo CAD e de simulações. A força de preensão e a capacidade de carga ainda precisam ser medidas no protótipo físico.

| ![Estrutura vazada do antebraço L30](../images/j/02_Branch_frame.png) | ![Tampas verdes removíveis](../images/j/04_Cable_covers.png) |
|---|---|
| **Estrutura vazada do antebraço L30**  <br>As nervuras se ramificam ao redor das aberturas e se unem nos pontos de fixação maciços das duas extremidades. | **Tampas verdes removíveis**  <br>A remoção das tampas dá acesso aos cabos dos servos. A folga nos cabos permite a rotação das articulações. |
| ![Vista explodida da garra paralela](../images/j/06_Parallel_gripper.png) | ![Simulação de preensão do bloco B1](../images/j/07_Grip_simulation.png) |
| **Vista explodida da garra paralela**  <br>O pinhão F61 move as duas cremalheiras em sentidos opostos. Os dois dedos deslizam sobre o mesmo par de hastes. | **Simulação de preensão do bloco B1**  <br>Os dedos se fecham de forma simétrica sobre a largura de 40 mm do bloco, mantendo fixo o centro da abertura. |
| ![Simulação de acompanhamento](../images/j/01_Teleoperation.png) | ![Simulação de transporte sobre um obstáculo baixo](../images/j/08_Transfer_simulation.png) |
| **Simulação de acompanhamento**  <br>O braço laranja reproduz a postura do braço roxo enquanto segura o bloco azul. | **Simulação de transporte sobre um obstáculo baixo**  <br>O cubo de 75 mm de aresta permite visualizar a folga entre sua base e o obstáculo durante o trajeto. |

[Galeria · 18 PNG](GALLERY.md)

## Arquivos de engenharia e origem

[STEP L](../../engineering/04_cad/UH02H_Leader.step) · [STEP F](../../engineering/04_cad/UH02H_Follower.step) · [STEP F60–F65](../f50i/reference/SO103_F50I_Gripper_40mm.step) · [URDF](../../engineering/04_cad/kinematics/README.md) · [STEP/STL](../../engineering/04_cad/production_parts.json)

O sistema aproveita o método de ensino e as interfaces dos servos do [SO-101](https://github.com/TheRobotStudio/SO-ARM100) e adapta a garra paralela do [SO-102](https://github.com/roboninecom/SO-ARM102). Consulte as [alterações e os créditos](../../engineering/NOTICE.md) e as [licenças por componente](../../LICENSING.md) antes de redistribuir.

[Montagem e testes](BUILD.md) · [Catálogo de peças](PARTS.md) · [Engineering](../../docs/ENGINEERING.md) · [GitHub Releases](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases) · [LICENSE](../../LICENSING.md)
