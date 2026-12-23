# SO-ARM103 · Unseen Hand · UH02H / J

[English](../en/BUILD.md) · [繁體中文](../zh-TW/BUILD.md) · [हिन्दी](../hi/BUILD.md) · [Español](../es/BUILD.md) · **Français** · [العربية](../ar/BUILD.md) · [বাংলা](../bn/BUILD.md) · [Русский](../ru/BUILD.md) · [Português](../pt/BUILD.md) · [Bahasa Indonesia](../id/BUILD.md) · [日本語](../ja/BUILD.md)

**Montage et câblage 3D** · [Bras maître · 21 étapes](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=fr#L/prep) · [Bras suiveur · 32 étapes](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=fr#F/prep) · [Câble de la caméra](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=fr#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　Utiliser **03 v0.2.2** avec 01, 02 et 04 de la v0.2.1. Le projet orange contient déjà un support F50I qui remplace le F50 des anciens plans. Si les pièces orange sont déjà imprimées, imprimer uniquement F50I. L’ancien clip moteur est inutile.
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 Violet](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Orange](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Vue d’ensemble](README.md) · [Catalogue des pièces](PARTS.md) · [Liste de contrôle interactive](../../print/v0.2.2/Checklist.html#fr) · [Manuel illustré](../../engineering/Guide_zh-TW.pdf)

## F50I · [Support de pince avec fixation intégrée pour la caméra B201](README.md#f50i)

Débrancher l’alimentation et le câble USB. Fixer F50I sur J5, installer F6 et F61, puis **monter F60 avant la caméra** pour éviter de heurter l’objectif.

Garder le poignet séparé de J4 et laisser J5 et F6 débranchés. Glisser F6 par le côté +X. Poser les quatre vis arrière PA2 × 6, d’abord 41 et 48, puis 47 et 46 par les ouvertures de service de F40. Brancher J5 avant de refermer le poignet.

[Page du projet](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=fr) · [Vérifier les entraxes du F50I](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=fr#checker) · [Montage en 3D](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=fr#service) · [Guide en chinois traditionnel](../f50i/F50_B201_Guide_zh-Hant.pdf)

## Montage, réglage et validation

[Revenir aux quatre projets 3MF](README.md) · [Manuel illustré](../../engineering/Guide_zh-TW.pdf) · [Fiche A4](../../workshop/FieldCard_zh-TW.pdf)

**[Dossier d’atelier · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Archive technique complète · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Sommes de contrôle](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> Les archives v0.2.0 conservent les projets 01 et 03 d’origine. Utiliser les versions mises à jour indiquées plus haut.

[00 · Éprouvettes d’ajustement](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

Travailler avec les bras soutenus, alimentation et USB débranchés. Utiliser la [vue de montage](../../engineering/UnseenHand.html) pour vérifier l’ordre, le côté et l’orientation de chaque pièce. Les documents techniques et les interfaces d’origine sont en chinois traditionnel. Suivre les repères anglais des illustrations et consulter les pages 7 à 10 du manuel pour les couleurs, 45 à 67 pour les caches et 104 à 105 pour le tranchage et les couples.

## 1 · Vérifier le kit avant impression

Comparer le contenu réel d’un [Pro Kit](https://robotkingdom.com.tw/product/so-arm101-ai-arm-kit-pro-3d/) à la [nomenclature](../../engineering/01_inputs/BOM.csv), au [plan de vissage par trou](../../engineering/01_inputs/Fasteners.csv) et au [tableau des câbles](../../engineering/01_inputs/BUS_lengths.csv). Ces quantités correspondent aux besoins de conception. Vérifier notamment les sachets de vis et les longueurs disponibles.

- **L** · C044 × 2 (L1, L3), C001 × 1 (L2), C046 × 3 (L4–L6). **F** · C018 × 6 (F1–F6).
- Deux cartes XIAO, deux alimentations avec leurs cordons, deux câbles de données USB-C, quatre serre-joints de table et douze tronçons de câble de bus.
- Douze palonniers circulaires H et huit disques arrière I. Pour L, prévoir 46 vis M3 × 6 et 29 vis autotaraudeuses PA2 × 6. Pour F, respectivement 44 et 31. Les 90 vis M3 comprennent les vis centrales.
- Pour la pince uniquement, ajouter deux tiges lisses Ø6 × 125 mm entières et deux roulements à billes à collerette MF106 de 6 × 10 × 3 mm. Ils servent d’appui au dos des crémaillères. Les doigts coulissent directement sur les tiges.

> **Laisser le matériel hors tension tant que l’alimentation reste à confirmer.** Le kit mentionne des servomoteurs de commande de 7,4 V et une alimentation de 5 V. [FEETECH C001](https://ftservo.github.io/ftservo-wiki/products/models/st-3215-c001/main/) spécifie 6 à 7,4 V. Faire confirmer les étiquettes, les cartes, la polarité et le câblage par le fournisseur. Ne jamais appliquer les 12 V du suiveur au bras de commande.

## 2 · Commencer par les éprouvettes

1. Ouvrir [00](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf) comme projet Bambu Studio. Vérifier le [profil](../../engineering/05_bambu/saved_parameters.json) pour X1 Carbon, buse de 0,4 mm, plateau PEI texturé et Generic PETG. Réglages initiaux de la buse et du lit à 255 et 70 °C, première couche de 0,20 mm, débit volumique maximal de 10 mm³/s et rapport de débit de 0,95. Contrôler le séchage et l’étalonnage pour chaque bobine.
2. Imprimer d’abord 00A pour les ajustements, puis 00B pour la transmission et 00C pour les branches fines. Un jeu représente 28 échantillons, 97,78 g et 14 h 53. Mesurer la collerette du MF106 et essayer Q06, Q07 et Q10. Le modèle suppose un diamètre de 11,2 mm et une épaisseur de 0,6 mm. Vérifier que les deux coulisseaux glissent sans coincer.
3. L’ergot H dépasse de 0,21 mm de chaque côté. Si Q12 et Q13 restent trop serrées après refroidissement et nettoyage, essayer l’[échantillon court VJ](../../engineering/05_bambu/options/UnseenHand_Fit_Options_X1C_PETG_v02.3mf) de 0,16 mm. En cas de réussite, remplacer uniquement les caches concernés par leurs [variantes J016](../../engineering/05_bambu/colors/J016/). Ne pas les superposer. Examiner les empreintes après dix cycles de montage et démontage.
4. Imprimer une seule fois les quatre projets J. Conserver les orientations, supports, modificateurs et réglages individuels. Les plateaux de chaque fichier sont numérotés à partir de 1. Consulter l’[inventaire](../../print/v0.2.2/checks/parts.csv) et les [coupes des supports](../../engineering/Supports.html). Nettoyer particulièrement L02, F02 et le dos des longs segments. Imprimer les [gabarits](../../engineering/Templates_1to1_zh-TW.pdf) à 100 % et mesurer la règle de contrôle.

## 3 · Monter les deux bras par sous-ensembles

<p align="center">
  <img src="../../engineering/06_design/colors/J_L1.png" width="46%" alt="Commande">
  <img src="../../engineering/06_design/colors/J_F1.png" width="46%" alt="Suiveur">
</p>

1. Utiliser le préfixe L ou F du bras concerné. Fixer chaque base 00 avec deux serre-joints. Vérifier le centrage de J1, les deux disques et la vis centrale avant d’insérer le servo. Suivre la vue de montage pour le support 01, la carte sur 02 et la tourelle 10. Dégager les connecteurs.
2. Poser le siège 11 sans le serrer. Introduire J2 par le haut et fixer avec quatre PA2. Faire coulisser la fourche 20 sur les deux disques sans écarter les branches de force. Vérifier les appuis puis poser quatre M3 de chaque côté. Monter J3 dans 20 et engager 30 sur les deux disques. Présenter 31 au bout de 30 et fixer J4 avec quatre PA2.
3. Assembler le poignet à part. Insérer J5 sans palonnier dans 40 et fixer avec deux PA2. Centrer le palonnier, poser la vis M3 centrale puis fixer L50 / F50I avec quatre M3 tant que les trous sont accessibles. Sur L, insérer L51 par le bas, ajuster les faces et fixer avec une PA2. Vérifier le sens de J6 avant de visser la gâchette L60 au palonnier.
4. Sur F, fixer F6 à F50I avec les quatre PA2. Utiliser les ouvertures de service de F40 pour atteindre les vis intérieures. Essayer Q08. Aligner les quatre ergots du pignon F61 à 18 dents avec le palonnier puis poser la M3 centrale. Arrêter si les quatre appuis ne portent pas simultanément. Une charge mal répartie peut abaisser le coefficient de sécurité sous 1. Ne jamais corriger un défaut de centrage par serrage.
5. Raccorder J5 avant de refermer le poignet. Engager l’ensemble sur les disques de J4 sans pincer le faisceau sous la fourche. Poser quatre M3 sur chaque face.

## 4 · Synchroniser la pince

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

_Les couleurs des schémas servent au repérage. Pour imprimer, suivez le tableau des plateaux J._

1. Suivre la [séquence](../../engineering/02_mechanism/assembly_sequence.json) et le chapitre D du manuel. Monter les deux MF106 sur F60, collerette vers F65. Chaque rondelle F65 doit immobiliser uniquement la bague intérieure. Vérifier la rotation libre de la bague extérieure après pose des M3.
2. En dehors du cadre, enfiler chaque tige dans les deux doigts F62L et F62R, faces de contact en regard. Centrer les tiges et maintenir un entraxe de 32 mm. Avec la cale T74 entre les doigts, décaler les crémaillères F63 vers l’intérieur sans poser les goupilles F64.
3. Engager verticalement les quatre extrémités dans leurs logements sans charger les dents. Retirer T74 en gardant une ouverture de 74 mm. Repousser les crémaillères vers l’extérieur jusqu’aux épaulements et introduire les goupilles par l’arrière.
4. Utiliser T82 pour engrener à 82 mm, chaque face à 41 mm du centre. Vérifier la régularité de l’engrènement et les trois trous de fixation avant de fermer le cadre. Retirer toutes les cales. L’ouverture géométrique va de 0 à 84 mm. Prévoir une marge de commande aux deux extrémités.

## 5 · Câblage et entretien

| Commande / Suiveur | Caches de câbles |
|---|---|
| Commande · BUS | <bdi dir="ltr">L03 · L04 · L23 · L22 · L33 · L32 · L42 · L43</bdi> |
| Suiveur · BUS | <bdi dir="ltr">F03 · F04 · F23 · F22 · F33 · F32 · F42 · F43</bdi> |
| Suiveur · CAM | <bdi dir="ltr">F05 · F13 · F25 · F24 · F35 · F34 · F41 · F52</bdi> |

Pour retirer le câble de la caméra, déposer F52 avant F41. Laisser le câble coulisser sous F13.

Poser les câbles latéralement, en laissant des boucles libres à la base, à l’épaule et au poignet. Le modèle retient Ø3,2 mm pour BUS. Sur le tronçon 34, vérifier que la longueur souple utile entre connecteurs atteint environ 145,6 mm pour le trajet prévu. Surveiller 45b et 56 en déplaçant le poignet. Pour déposer F43, libérer les languettes et soulever d’environ 2,5 mm. Poursuivre en biais vers le coude pour éviter 56b. Consulter la [vue de maintenance](../../workshop/Service.html) pour chaque cache.

CAM réserve un trajet d’environ 684 mm pour un câble de Ø4 mm. Vérifier le passage du connecteur et le jeu en mouvement. La caméra, son câble, les entretoises et les vis sont hors kit. Le canal peut rester vide sous ses caches.

## 6 · Évaluer les limites et consigner les essais

La [simulation de couple](../../engineering/03_analysis/colours/torque.csv) sur la trajectoire plane à 160 mm avec 100 g donne des pointes de 0,736 N·m sur J2 et 0,786 N·m sur J3, marge comprise. À l’extension maximale de 482,8 mm, le modèle prévoit 1,423 N·m à vide et 1,866 N·m avec 100 g. Les deux dépassent le couple nominal de référence de 0,981 N·m du [C018](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/). Éviter cette posture. Sur 18 scénarios de charges diverses, 18 satisfont au critère de couple en configuration de base, 16 avec 5 % de masse plastique en plus et 8 après ajout à la version de base d’une caméra de 30 g et d’un câble de 15 g.

Après validation de l’alimentation et avec une commande adaptée, vérifier identifiants, zéros, sens de rotation, limites logicielles et relation entre gâchette et ouverture. Commencer lentement près de la base, sans caméra et à vide. Si tout fonctionne, essayer 50 g puis 100 g. [Consigner](../../engineering/Fit_Check.html) courant, échauffement, flexion, glissement et répétabilité. Arrêter dès qu’un câble se tend, qu’un cache se détache, que les dents coincent ou que le PETG se fissure ou blanchit.

## 7 · Reproduire les résultats et contribuer

Depuis la racine du dépôt, vérifier la copie intacte avec Python 3.12 sous Windows. Pour l’archive complète, entrer dans `v02` au lieu de `engineering`. La vérification utilise la bibliothèque standard et ne lance aucune impression.

~~~powershell
cd engineering
py -3.12 src/verify.py
~~~

Pour modifier la conception, suivre les [instructions de reconstruction](../../engineering/src/README.md) dans un dossier vide avec un environnement virtuel et les [dépendances indiquées](../../engineering/src/requirements.txt). Préciser pièce, révision, matériau, orientation, version de Bambu Studio et mesures avant et après modification. Fournir un cas reproductible et distinguer les résultats simulés des observations physiques. Conserver les [mentions](../../engineering/NOTICE.md) et les [licences](../../LICENSING.md).

![Caches de câbles · BUS / CAM](../../workshop/cable-map.png)

[Vue d’ensemble](README.md) · [Catalogue des pièces](PARTS.md) · [Liste de contrôle interactive](../../print/v0.2.2/Checklist.html#fr) · [Manuel illustré](../../engineering/Guide_zh-TW.pdf)
