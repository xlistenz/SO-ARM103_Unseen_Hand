# SO-ARM103 · Unseen Hand

[English](../en/README.md) · [繁體中文](../zh-TW/README.md) · [हिन्दी](../hi/README.md) · [Español](../es/README.md) · **Français** · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · [Português](../pt/README.md) · [Bahasa Indonesia](../id/README.md) · [日本語](../ja/README.md)

[Montage et essais](BUILD.md) · [Catalogue des pièces](PARTS.md) · [Liste de contrôle interactive](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Checklist.html#fr) · [Manuel illustré](../../engineering/Guide_zh-TW.pdf)

Deux bras pour enseigner un geste à la main. L’opérateur déplace la poignée du bras de commande et actionne une gâchette. Le bras suiveur est conçu pour reproduire le geste et déplacer deux doigts parallèles grâce à un pignon et deux crémaillères opposées.

**[Guide de montage et d’essais](BUILD.md)** · [Nomenclature](../../engineering/01_inputs/BOM.csv) · [Vue des pièces](../../workshop/Service.html)

![Vue de face · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

> **UH02H · édition J · prototype numérique.** La géométrie et le tranchage ont été contrôlés. Le comportement du montage réel reste à mesurer. La charge de 100 g est un objectif d’essai. Éviter l’extension maximale, même à vide. Le projet fournit des simulations locales et des fichiers de fabrication. La commande des moteurs reste à développer séparément.

## Par où commencer

**[Dossier d’atelier · 141 MB](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Archive technique complète · 738 MB](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Sommes de contrôle](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

[00 · Éprouvettes d’ajustement](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

Décompresser le dossier entier et ouvrir `START.html` en local dans Chrome ou Edge. Dans le dépôt, commencer par [engineering/START.html](../../engineering/START.html). Pour retrouver une pièce, ouvrir [Service.html](../../workshop/Service.html) en local et saisir son code dans la liste en haut à droite. Par exemple, `F52` désigne le cache de sortie du câble de caméra sur le premier plateau rouge. Exporter le suivi en JSON avant de fermer. Le PDF interactif conserve ses coches séparément.

L’interface technique et les PDF d’origine sont en chinois traditionnel. Les repères anglais restent identiques dans les illustrations et les fichiers. **L** signifie *Leader* (commande), **F** signifie *Follower* (suiveur), **BUS** repère les câbles des servomoteurs et **CAM** le passage réservé à la caméra. Sur la pince, le côté gauche ou droit se lit en fin de référence, par exemple F62L et F62R.

## Quatre projets PETG pour une paire de bras

| Projet 3MF | Contenu | Pièces | Plateaux | PETG | Durée |
|---|---|---:|---:|---:|---:|
| [01 Violet](../../engineering/05_bambu/colors/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | Commande, structure et gâchette | 11 | 2 | 442,28 g | 44 h 07 |
| [02 Vert](../../engineering/05_bambu/colors/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | Poignée L51 et huit caches | 9 | 2 | 61,52 g | 7 h 16 |
| [03 Orange](../../engineering/05_bambu/colors/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | Suiveur, structure et transmission | 18 | 4 | 465,58 g | 47 h 36 |
| [04 Rouge](../../engineering/05_bambu/colors/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | Deux doigts et 16 caches | 18 | 2 | 74,72 g | 13 h 11 |
| **Total** | **J** | **56** | **10** | **1 044,10 g** | **112 h 10** |

L’estimation inclut les supports et les bordures d’adhérence. Ajouter séparément les éprouvettes, les gabarits et les réimpressions. Chaque fichier utilise un seul filament et s’imprime sans AMS. Avant de réserver plus de quatre jours d’impression pour l’ensemble, commencer par les [éprouvettes 00](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf).

<p align="center">
  <img src="../../engineering/06_design/colors/J_G1.png" width="30%" alt="L51 / L60">
  <img src="../../engineering/06_design/colors/J_J1.png" width="30%" alt="F60 / F61 / F62">
  <img src="../../engineering/06_design/colors/J_J2.png" width="30%" alt="F62L / F62R">
</p>

![Vue arrière · Poignée, doigts parallèles et câblage dissimulé](../../engineering/06_design/colors/J_back.png)

## Conception des ramifications

L’[optimisation topologique](../../engineering/06_design/Topology.html) regroupe 16 études tridimensionnelles et 2 234 itérations. Les cartes de densité et d’énergie de déformation ont guidé la reconstruction de nervures arrondies et imprimables. Les portées, glissières, dentures, accès aux vis et passages de câbles ont été préservés. Consulter les [variantes sous le même angle](../../engineering/04_cad/comparison/index.html) et la [répétabilité du calcul](../../engineering/03_analysis/volume/repeatability.json).

Sur [840 comparaisons visuelles](../../engineering/06_design/conceal/paths.html), les caches longs ont réduit de 44,1 % la surface visible projetée des câbles des servomoteurs par rapport aux caches courts. En incluant le trajet de la caméra, la réduction atteint 40,9 %. La comparaison exclut les connecteurs, les ombres et le masquage entre les bras. Des boucles libres près des axes permettent aux câbles de suivre le mouvement.

## Fichiers techniques et origine

[STEP L](../../engineering/04_cad/UH02H_Leader.step) · [STEP F](../../engineering/04_cad/UH02H_Follower.step) · [STEP F60–F65](../../engineering/04_cad/UH02H_ParallelTool.step) · [URDF](../../engineering/04_cad/kinematics/README.md) · [STEP/STL](../../engineering/04_cad/production_parts.json)

Le système reprend la commande par démonstration et les interfaces des servomoteurs du [SO-101](https://github.com/TheRobotStudio/SO-ARM100) et adapte la pince parallèle du [SO-102](https://github.com/roboninecom/SO-ARM102). Consulter les [modifications et crédits](../../engineering/NOTICE.md) et les [licences par composant](../../LICENSING.md) avant redistribution.

[Montage et essais](BUILD.md) · [Catalogue des pièces](PARTS.md) · [Engineering](../../docs/ENGINEERING.md) · [GitHub Releases](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases) · [LICENSE](../../LICENSING.md)
