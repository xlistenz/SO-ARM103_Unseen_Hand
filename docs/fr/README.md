# SO-ARM103 · Unseen Hand

[English](../en/README.md) · [繁體中文](../zh-TW/README.md) · [हिन्दी](../hi/README.md) · [Español](../es/README.md) · **Français** · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · [Português](../pt/README.md) · [Bahasa Indonesia](../id/README.md) · [日本語](../ja/README.md)

**Montage et câblage 3D** · [Bras maître · 21 étapes](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=fr#L/prep) · [Bras suiveur · 32 étapes](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=fr#F/prep) · [Câble de la caméra](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=fr#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　Utiliser **03 v0.2.2** avec 01, 02 et 04 de la v0.2.1. Le projet orange contient déjà un support F50I qui remplace le F50 des anciens plans. Si les pièces orange sont déjà imprimées, imprimer uniquement F50I. L’ancien clip moteur est inutile.
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 Violet](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Orange](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Montage et essais](BUILD.md) · [Catalogue des pièces](PARTS.md) · [Liste de contrôle interactive](../../print/v0.2.2/Checklist.html#fr) · [Manuel illustré](../../engineering/Guide_zh-TW.pdf)

<a id="f50i"></a>

## F50I · Support de pince avec fixation intégrée pour la caméra B201

[Page du projet](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=fr) · [Vérifier les entraxes du F50I](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=fr#checker) · [Montage en 3D](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=fr#service) · [Guide en chinois traditionnel](../f50i/F50_B201_Guide_zh-Hant.pdf)

**[Projet orange complet · 03](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf)** · [F50I seul](../f50i/print/F50I_Orange_B201_X1C_PETG.3mf) · [Gabarit · 1:1](../f50i/F50I_Fit_1to1.pdf) · [Pièce d’essai facultative](../f50i/optional_fit/TEST_ONLY_B201_M2p5.3mf)

| ![Support de pince avec fixation intégrée pour la caméra B201](../f50i/images/hero_1800.png) | ![B201 · M2.5 × 9 mm](../f50i/images/standoffs_1600.png) |
|---|---|

Mesurer les entraxes horizontal et vertical des trous intérieurs de la carte B201 (IMX291) de 38 × 38 × 1,5 mm. Les trous doivent former un carré de 27,8 à 29,2 mm de côté. La cote de 28 mm est une estimation sur photo. Le montage reste à vérifier sur pièces réelles.

1. Débrancher l’alimentation et le câble USB. Fixer F50I sur J5, installer F6 et F61, puis **monter F60 avant la caméra** pour éviter de heurter l’objectif.
2. Sur l’établi, orienter l’objectif vers soi. Passer deux des quatre vis M2,5 × 5 mm par les trous intérieurs en haut à gauche et en bas à droite. Fixer au dos deux entretoises en laiton M2,5 × 9 mm taraudées aux deux extrémités.
3. Faire glisser la caméra vers le bas en gardant environ 2 mm entre les entretoises et le plan incliné. Aligner les fentes, plaquer les entretoises et poser les deux autres vis par l’arrière. Vérifier le dégagement de la fiche et passer le câble USB par l’ouverture centrale jusqu’à F52 en laissant du mou au poignet.

Deux bras pour enseigner un geste à la main. L’opérateur déplace la poignée du bras de commande et actionne une gâchette. Le bras suiveur est conçu pour reproduire le geste et déplacer deux doigts parallèles grâce à un pignon et deux crémaillères opposées.

**[Guide de montage et d’essais](BUILD.md)** · [Nomenclature](../../engineering/01_inputs/BOM.csv) · [Vue des pièces](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html)

![Vue de face · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

Le bras de commande, violet et vert, porte la poignée. Le bras suiveur, orange et rouge, porte la pince parallèle.　[**Galerie · 18 PNG**](GALLERY.md)

> **UH02H · édition J · prototype numérique.** La géométrie et le tranchage ont été contrôlés. Le comportement du montage réel reste à mesurer. La charge de 100 g est un objectif d’essai. Éviter l’extension maximale, même à vide. Le projet fournit des simulations locales et des fichiers de fabrication. La commande des moteurs reste à développer séparément.

## Par où commencer

**[Dossier d’atelier · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Archive technique complète · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Sommes de contrôle](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> Les archives v0.2.0 conservent les projets 01 et 03 d’origine. Utiliser les versions mises à jour indiquées plus haut.

[00 · Éprouvettes d’ajustement](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · v0.2.2](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html#F50I)

Décompresser le dossier entier et ouvrir `START.html` en local dans Chrome ou Edge. Dans le dépôt, commencer par [engineering/START.html](../../engineering/START.html). Pour retrouver une pièce, ouvrir [Service.html](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html) en local et saisir son code dans la liste en haut à droite. Par exemple, `F52` désigne le cache de sortie du câble de caméra sur le premier plateau rouge. Exporter le suivi en JSON avant de fermer. Le PDF interactif conserve ses coches séparément.

L’interface technique et les PDF d’origine sont en chinois traditionnel. Les repères anglais restent identiques dans les illustrations et les fichiers. **L** signifie *Leader* (commande), **F** signifie *Follower* (suiveur), **BUS** repère les câbles des servomoteurs et **CAM** le passage réservé à la caméra. Sur la pince, le côté gauche ou droit se lit en fin de référence, par exemple F62L et F62R.

## Quatre projets PETG pour une paire de bras

| Projet 3MF | Contenu | Pièces | Plateaux | PETG | Durée |
|---|---|---:|---:|---:|---:|
| [01 Violet](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | Commande, structure et gâchette | 11 | 2 | 442,50 g | 44 h 08 |
| [02 Vert](../../print/v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | Poignée L51 et huit caches | 9 | 2 | 61,55 g | 7 h 16 |
| [03 Orange](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | Suiveur, structure et transmission · F50I | 18 | 4 | 469,53 g | 48 h 41 |
| [04 Rouge](../../print/v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | Deux doigts et 16 caches | 18 | 2 | 74,72 g | 13 h 11 |
| **Total** | **J** | **56** | **10** | **1 048,30 g** | **113 h 15** |

L’estimation inclut les supports et les bordures d’adhérence. Ajouter séparément les éprouvettes, les gabarits et les réimpressions. Chaque fichier utilise un seul filament et s’imprime sans AMS. Avant de réserver plus de quatre jours d’impression pour l’ensemble, commencer par les [éprouvettes 00](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf).

## Conception des ramifications

L’[optimisation topologique](../../engineering/06_design/Topology.html) regroupe 16 études tridimensionnelles et 2 234 itérations. Les cartes de densité et d’énergie de déformation ont guidé la reconstruction de nervures arrondies et imprimables. Les portées, glissières, dentures, accès aux vis et passages de câbles ont été préservés. Consulter les [variantes sous le même angle](../../engineering/04_cad/comparison/index.html) et la [répétabilité du calcul](../../engineering/03_analysis/volume/repeatability.json).

Sur [840 comparaisons visuelles](../../engineering/06_design/conceal/paths.html), les caches longs ont réduit de 44,1 % la surface visible projetée des câbles des servomoteurs par rapport aux caches courts. En incluant le trajet de la caméra, la réduction atteint 40,9 %. La comparaison exclut les connecteurs, les ombres et le masquage entre les bras. Des boucles libres près des axes permettent aux câbles de suivre le mouvement.

## Mécanismes et mouvements

Ces vues proviennent de la CAO et de simulations. La force de serrage et la charge utile restent à mesurer sur un prototype physique.

| ![Structure ajourée de l’avant-bras L30](../images/j/02_Branch_frame.png) | ![Caches verts amovibles](../images/j/04_Cable_covers.png) |
|---|---|
| **Structure ajourée de l’avant-bras L30**  <br>Les nervures se divisent autour des ouvertures et se rejoignent aux points de fixation pleins des deux extrémités. | **Caches verts amovibles**  <br>Le retrait des caches donne accès aux câbles des servomoteurs. Les boucles laissent assez de jeu pour la rotation des articulations. |
| ![Vue éclatée de la pince parallèle](../images/j/06_Parallel_gripper.png) | ![Simulation de la prise du bloc B1](../images/j/07_Grip_simulation.png) |
| **Vue éclatée de la pince parallèle**  <br>Le pignon F61 entraîne les deux crémaillères en sens opposés. Les deux doigts coulissent sur la même paire de tiges. | **Simulation de la prise du bloc B1**  <br>Les doigts se referment symétriquement sur la largeur de 40 mm du bloc. Le centre de l’ouverture reste fixe. |
| ![Simulation du suivi de mouvement](../images/j/01_Teleoperation.png) | ![Simulation du passage au-dessus d’un obstacle bas](../images/j/08_Transfer_simulation.png) |
| **Simulation du suivi de mouvement**  <br>Le bras orange reproduit la posture du bras violet tout en tenant le bloc bleu. | **Simulation du passage au-dessus d’un obstacle bas**  <br>Le cube de 75 mm de côté permet de visualiser la distance entre sa face inférieure et l’obstacle pendant le déplacement. |

[Galerie · 18 PNG](GALLERY.md)

## Fichiers techniques et origine

[STEP L](../../engineering/04_cad/UH02H_Leader.step) · [STEP F](../../engineering/04_cad/UH02H_Follower.step) · [STEP F60–F65](../f50i/reference/SO103_F50I_Gripper_40mm.step) · [URDF](../../engineering/04_cad/kinematics/README.md) · [STEP/STL](../../engineering/04_cad/production_parts.json)

Le système reprend la commande par démonstration et les interfaces des servomoteurs du [SO-101](https://github.com/TheRobotStudio/SO-ARM100) et adapte la pince parallèle du [SO-102](https://github.com/roboninecom/SO-ARM102). Consulter les [modifications et crédits](../../engineering/NOTICE.md) et les [licences par composant](../../LICENSING.md) avant redistribution.

[Montage et essais](BUILD.md) · [Catalogue des pièces](PARTS.md) · [Engineering](../../docs/ENGINEERING.md) · [GitHub Releases](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases) · [LICENSE](../../LICENSING.md)
