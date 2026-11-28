# Maquette BIM — Passerelle piétonne Poste S2 (Arzew)

Maquette 3D paramétrique générée sous **Blender 5.0** à partir des données du dossier
(axes d'appuis du plan DXF, niveaux, réseaux, contraintes d'implantation).

## Fichiers produits

| Fichier | Contenu |
|---|---|
| `maquette_passerelle_s2.py` | Script générateur `bpy` (paramétrique, réutilisable) |
| `maquette_passerelle_s2.blend` | Scène Blender éditable |
| `renders/maquette_vue_3-4.png` | Rendu perspective aérien |
| `renders/maquette_plan.png` | Rendu plan (orthographique, vue de dessus) |
| `renders/maquette_rampe.png` | Rendu gros plan rampe en U (P7→P15 + demi-tour) |

## Régénérer

```bash
"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" --background --python maquette_passerelle_s2.py
```

## Contenu de la scène

**Passerelle**
- Tablier largeur 3,00 m, épaisseur 0,35 m, niveau haut **+33,60 m** (franchissement 2×2 + voie ferrée).
- Poteaux béton **0,75 × 0,75 m** sur semelles isolées **3,00 × 3,00 m**.
- Garde-corps double fil + potelets tous les ~2,5 m.
- **Rampe en U** côté Nord-Est (P7→P15, demi-tour 180°), descente +33,60 → +28,10 m.
- Paliers / raccordements.

**Site**
- Sol général, plateau NE (+28,00 m), chaussée **2×2 voies** (+22,40 m), **voie ferrée** (ballast + rails).
- Zones de grutage G1/G2/G3 (G3 sur la 2×2).

**Réseaux (tubes colorés, au sol)**
- Conduite hydrocarbures **42" Brut** (rouge) — coupe le franchissement au sud.
- **Gaz RGG3** (jaune), **HTA 30 kV** (orange), **Eau UDE** (bleu), **Fibre optique** (magenta).

**Annotations / cotation**
- Repères d'axes **P1→P15**, niveaux clés, travée ~38,77 m, étiquettes réseaux, titre.

## Maquette du projet réel (`maquette_projet_reel.blend`)

Reconstruction fidèle aux plans 3D SEGMAR/BOUAYADA (19/10/2026) et aux DXF :
- vrai **levé topo** (courbes 20→40 m, routes, voie ferrée) et **62 arbres** du DXF ;
- **passerelle réelle** : appuis `POTEAU_BÉTON_-_CARRÉ_-_75A→750` (P1, P2, P7→P15),
  tablier et rampe en **treillis**, **piles en V**, **canopée orange ondulée**,
  1 288 positions de **garde-corps** issues du DXF ;
- **aménagement** : poste de contrôle S2, voirie, **stade** (terrain de football),
  5 abris bus, murs de soutènement.

Sorties : `renders_reel/projet_reel_vue.png`, `projet_reel_plan.png`, `projet_reel_pass.png`.

> Le stade n'était dans aucun DXF. Sa position a été géoréférencée via **Google Maps**
> (confirmé dans Google Earth Pro) avec deux points de contrôle :
> - Poste de contrôle S2 : **35.8060458, -0.2617112** → DXF (81,83 / 27,14)
> - Stade SONATRACH : **35.8077301, -0.2619534** → DXF (59,96 / 214,64)
>
> Écart réel : **187,5 m au Nord** et **21,9 m à l'Ouest** du poste (l'estimation
> initiale depuis la photo sous-estimait de ~42 m). Transformation utilisée :
> `lat = 35.8060458 + (Y−27,14)/111320` ; `lon = −0.2617112 + (X−81,83)/90236`.

## Analyse des levés complémentaires (28/11/2026)

Trois DXF supplémentaires ont été analysés (`parse_dxf.py`, `parse_dxf_ascii.py`,
`compare_topo.py`). **Décision : ils ne remplacent pas le topo actuel.**

| Fichier | Emprise | Niveaux | Verdict |
|---|---|---|---|
| Original (Desktop) | 435 × 239 m | 20→40 / 20 m | **Conservé** : seul repère cohérent avec P1→P15 |
| CCDFE5 | 633 × 1667 m | 0→50 / 5 m, 854 arbres, hydrographie | Repère différent (courbes 45 m au poste au lieu de 35–40 m) |
| F85FE7 | 622 × 431 m | 15→50 / 5 m, 259 arbres | Repère différent (aucune courbe près du poste) |
| MNT_S2_courbes_1m | −143→155 / −274→141 | 1 m (3 955 sommets) | **2D** (Z = 0, aucun code 38 ni cote) et ne couvre pas le stade |

Test de recalage MNT → topo site : distance minimale de **53 à 208 m** entre les
sommets des deux jeux de courbes. Aucun point de contrôle commun exploitable →
pas de fusion possible sans transformation fournie.

## Correction du levé topographique (DXF réel)

Le sol simplifié de la première version a été remplacé par les données du fichier
`topoexport_3D_modeling.dxf` (DXF binaire AutoCAD AC1024) via `corriger_topo_blender.py` :

- **9 courbes de niveau réelles** à Z = 20 / 25 / 30 / 35 / 40 m, colorées par altitude,
  avec les étiquettes de cotes du levé ;
- **24 axes et 24 contours de routes** avec leurs altitudes réelles ;
- **1 axe de voie ferrée** (39 sommets, Z réels 21,08 → 26,75 m) ;
- plan de sol de base à l'altitude minimale du levé.

La passerelle (axes P1→P15) et les réseaux sont conservés. Nouveaux livrables :
`maquette_passerelle_s2_topo.blend` et `renders/maquette_topo_corrigee.png`.

> Le rapport d'implantation affirmait `Z = 0,000 m` (profondeurs non renseignées) :
> le DXF topographique apporte les altitudes réelles manquantes. Les deux DXF du
> dossier (`topoexport...` et `passerelle -Plan Masse2.dxf`) ne semblent toutefois pas
> dans le même repère (emprise 0–435 / 0–239 pour le topo, −50–250 / −175–50 pour le
> plan de masse) : la superposition precise des réseaux du plan de masse nécessite
> la translation/rotation d'origine, non fournie au dossier.

## Notes

- Maquette **conceptuelle BIM** destinée à la visualisation et au support de démonstration ;
  les cotes proviennent du dossier et ne remplacent pas les plans d'exécution.
- Le relief (Z) du site est schématisé (le DXF source ne renseigne pas les profondeurs réseaux).
- Aucune profondeur (Z) des réseaux n'étant fournie au dossier, ils sont posés au niveau du sol
  pour la lisibilité — c'est précisément l'un des verrous documentés (R-02/R-03).