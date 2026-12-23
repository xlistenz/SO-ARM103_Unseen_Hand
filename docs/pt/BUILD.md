# SO-ARM103 · Unseen Hand · UH02H / J

[English](../en/BUILD.md) · [繁體中文](../zh-TW/BUILD.md) · [हिन्दी](../hi/BUILD.md) · [Español](../es/BUILD.md) · [Français](../fr/BUILD.md) · [العربية](../ar/BUILD.md) · [বাংলা](../bn/BUILD.md) · [Русский](../ru/BUILD.md) · **Português** · [Bahasa Indonesia](../id/BUILD.md) · [日本語](../ja/BUILD.md)

**Montagem e cabeamento em 3D** · [Braço líder · 21 etapas](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=pt#L/prep) · [Braço seguidor · 32 etapas](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=pt#F/prep) · [Cabo da câmera](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=pt#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　Use **03 v0.2.2** com 01, 02 e 04 da v0.2.1. O projeto laranja já inclui uma peça F50I no lugar da F50 dos desenhos anteriores. Se você já imprimiu a versão anterior, imprima apenas a F50I. Dispense a presilha antiga do motor.
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 Roxo](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Laranja](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Visão geral](README.md) · [Catálogo de peças](PARTS.md) · [Lista de verificação interativa](../../print/v0.2.2/Checklist.html#pt) · [Manual ilustrado](../../engineering/Guide_zh-TW.pdf)

## F50I · [Suporte da garra com fixação integrada para a câmera B201](README.md#f50i)

Desconecte a alimentação e o USB. Fixe a F50I em J5, instale F6 e F61 e **monte a F60 antes da câmera** para evitar que a estrutura bata na lente.

Com o pulso separado de J4 e J5 e F6 desconectados, deslize F6 pelo lado +X. Instale os quatro parafusos traseiros PA2 × 6, primeiro 41 e 48 e depois 47 e 46 pelas aberturas de manutenção da F40. Conecte J5 antes de fechar o pulso.

[Página do projeto](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=pt) · [Conferir a distância entre os furos do F50I](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=pt#checker) · [Montagem em 3D](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=pt#service) · [Guia em chinês tradicional](../f50i/F50_B201_Guide_zh-Hant.pdf)

## Montagem, ajuste e validação

[Voltar aos quatro projetos 3MF](README.md) · [Manual ilustrado](../../engineering/Guide_zh-TW.pdf) · [Ficha A4](../../workshop/FieldCard_zh-TW.pdf)

**[Pacote de oficina · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Arquivo completo de engenharia · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Somas de verificação](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> Os pacotes v0.2.0 ainda contêm os projetos 01 e 03 originais. Use as versões atualizadas nos links acima.

[00 · Corpos de prova de encaixe](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

Trabalhe com os braços apoiados e desconectados da alimentação e do USB. Use o [visualizador de montagem](../../engineering/UnseenHand.html) para verificar a ordem, o lado e a orientação das peças. Os documentos técnicos e as interfaces originais estão em chinês tradicional. Siga os códigos em inglês nas figuras e consulte as páginas 7 a 10 do manual para as cores, 45 a 67 para as tampas e 104 a 105 para o fatiamento e os torques.

## 1 · Confira o kit antes de imprimir

Compare o conteúdo real de um [Pro Kit](https://robotkingdom.com.tw/product/so-arm101-ai-arm-kit-pro-3d/) com a [lista de materiais](../../engineering/01_inputs/BOM.csv), o [mapa de parafusos por furo](../../engineering/01_inputs/Fasteners.csv) e a [tabela de cabos](../../engineering/01_inputs/BUS_lengths.csv). As quantidades indicam o que o projeto exige. Confira especialmente os pacotes de parafusos e os comprimentos disponíveis.

- **L** · C044 × 2 (L1, L3), C001 × 1 (L2), C046 × 3 (L4–L6). **F** · C018 × 6 (F1–F6).
- Duas placas XIAO, duas fontes com seus cabos de alimentação, dois cabos de dados USB-C, quatro grampos de bancada e doze trechos de cabo de barramento.
- Doze discos de acionamento H e oito discos traseiros I. Para L, separe 46 parafusos M3 × 6 e 29 autoatarraxantes PA2 × 6. Para F, 44 e 31, respectivamente. Os 90 M3 incluem os parafusos centrais.
- Só para a garra, acrescente duas hastes lisas de Ø6 × 125 mm sem cortar e dois rolamentos de esferas flangeados MF106 de 6 × 10 × 3 mm. Os rolamentos apoiam as costas das cremalheiras. Os dedos deslizam diretamente nas hastes.

> **Mantenha o equipamento desligado até confirmar a alimentação.** A descrição do kit indica servos de comando de 7,4 V e uma fonte de 5 V. A especificação do [FEETECH C001](https://ftservo.github.io/ftservo-wiki/products/models/st-3215-c001/main/) é de 6 a 7,4 V. Confirme as etiquetas, as placas, a polaridade e as ligações com o fornecedor. Nunca ligue os 12 V do seguidor ao braço de comando.

## 2 · Comece pelos corpos de prova

1. Abra [00](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf) como projeto no Bambu Studio. Confira o [perfil](../../engineering/05_bambu/saved_parameters.json) para X1 Carbon, bico de 0,4 mm, mesa de PEI texturizada e Generic PETG. Valores iniciais de 255 °C no bico e 70 °C na mesa, primeira camada de 0,20 mm, vazão volumétrica máxima de 10 mm³/s e fator de fluxo de 0,95. Verifique a secagem e a calibração de cada bobina.
2. Imprima primeiro 00A para conferir os encaixes, depois 00B para a transmissão e 00C para os ramos finos. São 28 amostras, 97,78 g e 14 h 53 por conjunto. Meça a flange do MF106 e teste Q06, Q07 e Q10. O modelo pressupõe Ø11,2 mm e espessura de 0,6 mm. Confira se os dois cursores deslizam sem travar.
3. A lingueta H avança 0,21 mm de cada lado. Se Q12 e Q13 continuarem apertadas após esfriar e limpar, teste a [amostra curta VJ](../../engineering/05_bambu/options/UnseenHand_Fit_Options_X1C_PETG_v02.3mf) de 0,16 mm. Se passar, substitua só as tampas necessárias pelas [variantes J016](../../engineering/05_bambu/colors/J016/). Não sobreponha as tampas. Examine as marcas após dez ciclos de montagem e desmontagem.
4. Imprima os quatro projetos J uma única vez. Preserve as orientações, os suportes, os modificadores e os ajustes por peça. A numeração das mesas começa em 1 em cada arquivo. Consulte o [inventário](../../print/v0.2.2/checks/parts.csv) e as [seções dos suportes](../../engineering/Supports.html). Limpe bem L02, F02 e a parte traseira dos elos longos. Imprima os [gabaritos](../../engineering/Templates_1to1_zh-TW.pdf) em escala de 100% e meça a régua de controle.

## 3 · Monte os braços por subconjuntos

<p align="center">
  <img src="../../engineering/06_design/colors/J_L1.png" width="46%" alt="Comando">
  <img src="../../engineering/06_design/colors/J_F1.png" width="46%" alt="Seguidor">
</p>

1. Use o prefixo L ou F do braço correspondente. Fixe cada base 00 com dois grampos. Confira a centralização de J1, os dois discos e o parafuso central antes de inserir o servo. Siga a vista de montagem para o suporte 01, a placa em 02 e a plataforma giratória 10. Mantenha os conectores acessíveis.
2. Posicione o apoio 11 sem apertar. Insira J2 por cima e fixe com quatro PA2. Deslize o garfo 20 sobre os dois discos sem forçar a abertura. Assente ambas as faces e coloque quatro M3 de cada lado. Monte J3 em 20 e encaixe 30 nos dois discos. Posicione 31 na ponta de 30 e fixe J4 com quatro PA2.
3. Monte o punho à parte. Insira J5 sem disco em 40 e fixe com dois PA2. Centralize o disco, coloque o M3 central e fixe L50 / F50I com quatro M3 enquanto houver acesso. Em L, introduza L51 por baixo, alinhe as faces e fixe com um PA2. Confira o sentido de J6 antes de parafusar o gatilho L60 no disco.
4. Em F, fixe F6 a F50I com os quatro PA2. Use as aberturas de manutenção de F40 para alcançar os parafusos internos. Teste Q08. Alinhe os quatro pinos do pinhão F61 de 18 dentes com o disco e coloque o M3 central. Pare se os quatro apoios não encostarem ao mesmo tempo. A distribuição desigual pode reduzir o fator de segurança abaixo de 1. Nunca corrija uma excentricidade apertando o parafuso.
5. Conecte J5 antes de fechar o punho. Encaixe o conjunto nos discos de J4 sem prender os cabos sob o garfo. Coloque quatro M3 em cada face.

## 4 · Sincronize a garra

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

_As cores dos diagramas ajudam a identificar as peças. Para imprimir, siga a lista de placas J._

1. Siga a [sequência](../../engineering/02_mechanism/assembly_sequence.json) e o capítulo D do manual. Monte os dois MF106 em F60, com a flange voltada para F65. Cada arruela F65 deve segurar somente o anel interno. Confira se o anel externo gira livremente após instalar os M3.
2. Fora da armação, passe cada haste pelos dois dedos F62L e F62R, com as faces de contato frente a frente. Centralize as hastes e mantenha 32 mm entre eixos. Com o gabarito T74 entre os dedos, desloque as cremalheiras F63 para dentro sem colocar os pinos F64.
3. Encaixe verticalmente as quatro pontas nos alojamentos sem carregar os dentes. Retire T74 e mantenha 74 mm de abertura. Desloque as cremalheiras para fora até os ressaltos e insira os pinos por trás.
4. Use T82 para engrenar a 82 mm, com cada face a 41 mm do centro. Confira o engrenamento uniforme e os três furos de fixação antes de fechar a armação. Retire todos os gabaritos. A abertura geométrica vai de 0 a 84 mm. Reserve folga nas duas extremidades para os limites de controle.

## 5 · Cabeamento e manutenção

| Comando / Seguidor | Tampas dos cabos |
|---|---|
| Comando · BUS | <bdi dir="ltr">L03 · L04 · L23 · L22 · L33 · L32 · L42 · L43</bdi> |
| Seguidor · BUS | <bdi dir="ltr">F03 · F04 · F23 · F22 · F33 · F32 · F42 · F43</bdi> |
| Seguidor · CAM | <bdi dir="ltr">F05 · F13 · F25 · F24 · F35 · F34 · F41 · F52</bdi> |

Ao retirar o cabo da câmera, remova F52 antes de F41. Deixe o cabo deslizar sob F13.

Acomode os cabos pela lateral, deixando curvas livres na base, no ombro e no punho. O modelo considera Ø3,2 mm para BUS. No trecho 34, confira se há cerca de 145,6 mm úteis de cabo flexível entre conectores para o percurso previsto. Observe 45b e 56 ao mover o punho. Para retirar F43, solte as linguetas e levante cerca de 2,5 mm. Continue na diagonal em direção ao cotovelo para evitar 56b. Consulte o [visualizador](../../workshop/Service.html) para cada tampa.

CAM reserva um percurso de cerca de 684 mm para um cabo de Ø4 mm. Confira a passagem do conector e a folga durante o movimento. A câmera, o cabo, os espaçadores e os parafusos ficam fora do kit. O canal pode permanecer vazio com as tampas instaladas.

## 6 · Avalie os limites e registre os testes

A [simulação de torque](../../engineering/03_analysis/colours/torque.csv) da trajetória plana a 160 mm com 100 g estima picos de 0,736 N·m em J2 e 0,786 N·m em J3, incluindo a margem prevista. Na extensão máxima de 482,8 mm, o modelo prevê 1,423 N·m sem carga e 1,866 N·m com 100 g. Ambos excedem os 0,981 N·m nominais de referência do [C018](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/). Evite essa postura. Dos 18 cenários com cargas variadas, 18 atendem ao critério de torque na configuração básica, 16 com 5% a mais de massa plástica e 8 ao acrescentar uma câmera de 30 g e cabo de 15 g à versão básica.

Depois de validar a alimentação e com um sistema de controle adequado, confira identificadores, posições de zero, sentidos, limites de software e relação entre gatilho e abertura. Comece devagar, perto da base, sem câmera e sem carga. Se tudo funcionar, teste 50 g e depois 100 g. [Registre](../../engineering/Fit_Check.html) corrente, aquecimento, flexão, deslizamento e repetibilidade. Pare se houver cabos tensionados, tampas soltas, dentes travados, trincas ou esbranquiçamento do PETG.

## 7 · Reproduza os resultados e contribua

Na raiz do repositório, verifique a cópia intacta com Python 3.12 no Windows. Se baixou o pacote completo, entre em `v02` em vez de `engineering`. A verificação usa a biblioteca padrão e não envia tarefas de impressão.

~~~powershell
cd engineering
py -3.12 src/verify.py
~~~

Para modificar o projeto, siga as [instruções de reconstrução](../../engineering/src/README.md) em um diretório vazio com ambiente virtual e as [dependências indicadas](../../engineering/src/requirements.txt). Informe peça, revisão, material, orientação, versão do Bambu Studio e medições antes e depois da alteração. Inclua um caso reproduzível e diferencie resultados simulados de observações físicas. Preserve os [avisos](../../engineering/NOTICE.md) e as [licenças](../../LICENSING.md).

![Tampas dos cabos · BUS / CAM](../../workshop/cable-map.png)

[Visão geral](README.md) · [Catálogo de peças](PARTS.md) · [Lista de verificação interativa](../../print/v0.2.2/Checklist.html#pt) · [Manual ilustrado](../../engineering/Guide_zh-TW.pdf)
