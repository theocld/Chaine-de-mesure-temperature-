# Chaîne de mesure de température PT100

Chaîne de mesure complète, de la sonde au fichier de données : une sonde PT100 3 fils de classe B, conditionnée par un MAX31865, lue 5 fois par seconde par un Raspberry Pi Pico et enregistrée sur PC au format CSV.

<p align="center">
  <img src="docs/photo_banc.jpg" alt="Banc de mesure : sonde PT100, module MAX31865 et Raspberry Pi Pico sur plaque d'essai" width="480">
</p>
<p align="center"><em>Le banc : sonde PT100 à gauche, module MAX31865 au centre, Raspberry Pi Pico en haut.</em></p>

| Résultat | Valeur |
| --- | --- |
| Incertitude élargie a priori à 22,6 °C | ±0,8 °C (k = 2) |
| Bruit de mesure | 0,03 °C, soit moins d'un point du convertisseur |
| Résolution | 0,034 °C |
| Cadence d'acquisition | 5 Hz |

Le projet couvre le choix des composants, le câblage, la programmation en MicroPython et Python, la mise en service et la vérification fonctionnelle. La chaîne n'est pas étalonnée : son incertitude est évaluée à partir des caractéristiques constructeur (évaluation de type B), complétées par le bruit mesuré (évaluation de type A).

## Sommaire

- [Architecture de la chaîne](#architecture-de-la-chaîne)
- [Caractéristiques des composants](#caractéristiques-des-composants)
- [Câblage](#câblage)
- [Logiciel](#logiciel)
- [Vérification fonctionnelle](#vérification-fonctionnelle)
- [Budget d'incertitude](#budget-dincertitude)
- [Limites et améliorations](#limites-et-améliorations)

## Architecture de la chaîne

```mermaid
flowchart LR
    A["<b>Sonde PT100</b><br/>Classe B, 3 fils<br/>0,385 Ω par °C<br/>Gaine inox Ø 6 mm"] -- "3 fils" --> B["<b>MAX31865</b><br/>Courant de mesure<br/>CAN 15 bits<br/>Réf. 430 Ω ±0,1 %"]
    B -- "SPI 500 kHz" --> C["<b>Raspberry Pi Pico</b><br/>Lecture à 5 Hz<br/>MicroPython"]
    C -- "USB série" --> D["<b>PC</b><br/>Horodatage<br/>Conversion en °C<br/>Fichier CSV"]
```

Le module MAX31865 fait passer le courant dans la sonde et numérise le rapport entre sa résistance et la résistance de référence. Le Pico lit ce nombre, et toute la conversion en température se fait sur le PC.

## Caractéristiques des composants

La précision de la chaîne est fixée par deux éléments : la tolérance de la sonde (±0,41 °C à 22,6 °C) et l'exactitude du convertisseur (0,5 °C max). Le reste est d'un ordre de grandeur inférieur.

### Sonde PT100

| Caractéristique | Valeur |
| --- | --- |
| Référence | iOVEO 036HS01302 |
| Élément sensible | PT100, R₀ = 100 Ω à 0 °C |
| Précision | Classe B selon DIN EN 60751 |
| Tolérance classe B | ±(0,3 + 0,005·\|t\|) °C : ±0,3 °C à 0 °C, ±0,41 °C à 22,6 °C, ±0,8 °C à 100 °C, ±1,3 °C à 200 °C |
| Sensibilité | α = 0,00385 /°C, soit 0,388 Ω/°C à 22,6 °C |
| Plage de mesure | −50 à +200 °C |
| Raccordement | 3 fils |
| Gaine | Inox 1.4404, Ø 6 × 50 mm, doublement sertie |
| Indice de protection | IP65 selon DIN EN 60529 |
| Câble | Silicone souple, 3 × 0,22 mm², 2 m, jusqu'à +200 °C |
| Extrémités | Dénudées sur 50 mm, embouts isolés |
| Conformité | CE, RoHS, REACH |

Caractéristiques déduites :

- **Résistance du câble** : environ 0,16 Ω par fil (cuivre, 2 m, 0,22 mm²). En montage 2 fils, les deux fils ajouteraient 0,32 Ω, soit une erreur de +0,82 °C. Le montage 3 fils la compense, à condition que les fils soient identiques.
- **Courant de mesure** : environ 3,7 mA (2,0 V de polarisation sur R_ref + R_sonde), soit 1,5 mW dissipés dans la sonde. Le coefficient d'auto-échauffement n'est pas donné par le constructeur.
- **Usage en liquide** : IP65 protège des projections, pas de l'immersion. Le constructeur prévoit un doigt de gant ou un raccord à compression pour les liquides.
- **Constante de temps** : non spécifiée par le constructeur.

Source : fiche technique iOVEO 036HS01302, version 10/2026.

### Module de conversion MAX31865

| Caractéristique | Valeur |
| --- | --- |
| Carte | Adafruit MAX31865, version PT100 (réf. 3328) |
| Convertisseur | Delta-sigma 15 bits, sans code manquant |
| Résolution | 0,03125 °C nominale ; ici 430 / 32 768 = 0,0131 Ω par point, soit 0,034 °C |
| Exactitude totale | 0,5 °C max (0,05 % de la pleine échelle), toutes conditions |
| Non-linéarité intégrale | ±1 LSB |
| Résistance de référence | 430 Ω ±0,1 % |
| Tension de polarisation | 2,00 V typique (1,95 à 2,06 V) |
| Temps de conversion | 20 à 21 ms en conversion continue, filtre 50 Hz |
| Réjection 50/60 Hz | 82 dB |
| Bruit ramené à l'entrée | 150 µV efficaces |
| Protection des entrées | ±45 V |
| Résistance de câble admise | 0 à 50 Ω par fil |
| Détection de défauts | Sonde ouverte ou en court-circuit, entrées hors plage, surtension |
| Alimentation de la carte | 3 à 5 V, régulateur 3,3 V intégré, adaptation de niveaux sur le SPI |

Sources : [fiche technique MAX31865, rév. 3](https://www.makerguides.com/wp-content/uploads/2024/06/max31865-datasheet.pdf), [page produit Analog Devices](https://www.analog.com/en/products/max31865.html), [guide Adafruit](https://learn.adafruit.com/adafruit-max31865-rtd-pt100-amplifier).

### Carte d'acquisition

| Caractéristique | Valeur |
| --- | --- |
| Carte | Raspberry Pi Pico H, broches soudées |
| Microcontrôleur | RP2040 |
| Firmware | MicroPython 1.29.0 |
| Liaison avec le module | SPI0, 500 kHz, mode 1 |
| Liaison avec le PC | USB, port série virtuel |
| Cadence d'acquisition | 5 Hz ; période mesurée 200,0 ms ± 0,4 ms |

## Câblage

Le module est relié au Pico par 6 fils sur plaque d'essai : 2 pour l'alimentation, 4 pour le bus SPI0.

| Broche module | Rôle | Sens | Broche Pico | GPIO | Fil |
| --- | --- | --- | --- | --- | --- |
| VIN | Alimentation 3,3 V | Pico → module | 36, 3V3(OUT) | — | Rouge |
| GND | Masse commune | — | 23, GND | — | Noir |
| CLK | Horloge SPI | Pico → module | 24 | GP18 (SCK) | Jaune |
| SDI | Données vers le module | Pico → module | 25 | GP19 (MOSI) | Vert |
| SDO | Données vers le Pico | module → Pico | 21 | GP16 (MISO) | Bleu |
| CS | Sélection du module | Pico → module | 22 | GP17 | Bleu |
| 3V3, RDY | Sortie régulateur, donnée prête | — | non connectées | — | — |

La masse est prise sur la broche 23, l'une des huit masses du Pico.

**Configuration 3 fils du module** : pont « 2/3 Wire » fermé à l'étain ; sur le pont « 24 3 », piste vers « 24 » coupée et pastille centrale reliée à « 3 ». Contrôle au multimètre en continuité. Le pont « 2 Wire » reste ouvert.

**Raccordement de la sonde** : les deux fils jumeaux, à 1 ou 2 Ω l'un de l'autre, sur F+ et RTD+ ; le troisième fil sur RTD−. La borne F− reste libre.

## Logiciel

Deux programmes se partagent le travail : le Pico lit le convertisseur et envoie la valeur brute, le PC horodate, convertit en température et enregistre.

**Programme du Pico** ([`firmware/main.py`](firmware/main.py), MicroPython) — lancé automatiquement à la mise sous tension.

1. Configure le MAX31865 en écrivant `0xD3` dans le registre `0x00` : polarisation active, conversion continue, montage 3 fils, effacement des défauts, filtre 50 Hz.
2. Toutes les 200 ms, lit les registres `0x01` et `0x02` : 15 bits de mesure et 1 bit de défaut.
3. Calcule la résistance R = brut × 430 / 32 768 et envoie une ligne `temps_ms,brut,résistance` sur l'USB. Un défaut de sonde envoie la ligne `# defaut PT100` et relance la configuration.

**Programme du PC** ([`acquisition/logger.py`](acquisition/logger.py), Python 3 + pyserial)

1. Ouvre le port série à 115 200 bauds et ignore les mesures antérieures au lancement.
2. Recale le temps du Pico à zéro sur la première mesure. L'horloge du Pico, qui cadence les mesures, est plus régulière que celle du PC après le passage par l'USB.
3. Convertit la résistance en température par l'équation de Callendar-Van Dusen, valable au-dessus de 0 °C, avec A = 3,9083 × 10⁻³, B = −5,775 × 10⁻⁷ et R₀ = 100 Ω :

```math
T = \frac{-A + \sqrt{A^2 - 4B\left(1 - R/R_0\right)}}{2B}
```

4. Écrit chaque mesure dans un fichier CSV et ignore les lignes incomplètes.

La conversion a été vérifiée sur les valeurs de la norme : 100 Ω donne 0,000 °C, 120 Ω donne 51,566 °C et 138,51 Ω donne 100,012 °C.

**Format des données** — une ligne par mesure, la valeur brute conservée pour pouvoir tout recalculer après un étalonnage :

```csv
temps_s,brut,resistance_ohm,temperature_C
0.000,8291,108.799,22.589
0.200,8292,108.812,22.623
0.400,8292,108.812,22.623
```

Utilisation :

```bash
pip install pyserial
python acquisition/logger.py COM4 donnees/mesure.csv
```

## Vérification fonctionnelle

La chaîne fonctionne et reste stable : elle lit 119,79 Ω sur une résistance de 120 Ω ±5 %, et son bruit est inférieur à un point du convertisseur, soit 0,02 à 0,03 °C.

**Contrôle sur résistance fixe** — résistance de 120 Ω à couche carbone, tolérance ±5 %, à la place de la sonde, avec un pont entre F+ et RTD+ ; 47 mesures sur 9,2 s.

| Grandeur | Valeur |
| --- | --- |
| Valeur nominale | 120,00 Ω, soit 51,57 °C |
| Valeur mesurée (moyenne) | 119,79 Ω, soit 51,03 °C |
| Écart | −0,21 Ω, soit −0,17 % |
| Bruit (écart-type) | 0,55 point, soit 0,007 Ω ou 0,02 °C |

L'écart reste très inférieur à la tolérance de la résistance. Ce contrôle valide le fonctionnement de l'électronique et l'ordre de grandeur de la mesure, pas sa justesse.

**Mesure à l'air ambiant** — sonde à l'air libre, 50 mesures sur 9,8 s : moyenne 22,61 °C (108,81 Ω), écart-type 0,029 °C (0,86 point). La période d'échantillonnage mesurée est de 200,0 ms ± 0,4 ms. La légère baisse, environ 0,06 °C sur l'enregistrement, correspond à la sonde qui revient à l'ambiante après avoir été manipulée.

![Mesure à l'air ambiant : 50 mesures en 9,8 s, toutes dans 0,14 °C](docs/mesure_air_ambiant.png)

Les valeurs ne prennent que cinq niveaux, espacés d'un point du convertisseur : le bruit de la chaîne est de l'ordre de sa résolution.

## Budget d'incertitude

À 22,6 °C, l'incertitude élargie de la chaîne non étalonnée est de ±0,8 °C (k = 2, environ 95 %). La méthode suit le GUM : chaque cause est convertie en incertitude-type, puis combinée en somme quadratique.

| Cause | Évaluation | Valeur | Conversion | Incertitude-type |
| --- | --- | --- | --- | --- |
| Tolérance de la sonde, classe B | Type B, constructeur | ±0,41 °C | ÷ √3 | 0,238 °C |
| Exactitude totale du MAX31865 | Type B, constructeur | ±0,5 °C | ÷ √3 | 0,289 °C |
| Résistance de référence | Type B, constructeur | ±0,1 %, soit ±0,28 °C | ÷ √3 | 0,162 °C |
| Résolution du convertisseur | Type B | q = 0,034 °C | ÷ √12 | 0,010 °C |
| Bruit, une mesure isolée | Type A, mesuré | s = 0,86 point | — | 0,029 °C |
| **Incertitude-type composée** | | | | **0,41 °C** |
| **Incertitude élargie, k = 2** | | | | **0,82 °C** |

```math
u_c = \sqrt{\sum_i u_i^2} \qquad U = 2\,u_c
```

Résultat de la mesure à l'air ambiant : **T = 22,6 °C ± 0,8 °C (k = 2)**.

Hypothèses et limites :

- Les valeurs constructeur sont des bornes : elles suivent une loi rectangulaire, d'où la division par √3.
- L'exactitude du MAX31865 et la tolérance de R_ref se recouvrent peut-être en partie. Les compter toutes les deux est prudent.
- Ne sont pas chiffrés : l'auto-échauffement (coefficient non donné), l'erreur d'installation de la sonde et le déséquilibre entre les fils du câble. Ce dernier reste faible : un écart de 10 % entre deux fils de 0,16 Ω donne 0,04 °C.
- Les deux premières lignes pèsent 84 % de la variance. Un étalonnage sur points fixes les remplacerait par l'incertitude de l'étalonnage, de l'ordre de 0,1 °C.

## Limites et améliorations

La limite principale est l'absence d'étalonnage : l'incertitude repose sur les tolérances constructeur, dominées par la sonde et le convertisseur.

| Amélioration | Effet attendu |
| --- | --- |
| Étalonnage sur deux points fixes : glace fondante à 0 °C et ébullition corrigée de la pression | Remplace les tolérances de la sonde et du convertisseur par l'incertitude de l'étalonnage |
| Contrôle de l'électronique avec des résistances étalons à 0,1 % | Vérifie la justesse du module seul ; la résistance de 120 Ω utilisée ici est à ±5 % |
| Sonde 4 fils, configuration d'origine du module | Élimine complètement la résistance du câble |
| Version soudée sur plaque à pastilles, puis circuit imprimé | Supprime les faux contacts de la plaque d'essai |
| Mesure de la constante de temps et de l'auto-échauffement | Complète deux caractéristiques que le constructeur ne donne pas |
| Doigt de gant pour les mesures en liquide | Respecte l'indice IP65 de la sonde |
| Terme C de Callendar-Van Dusen dans la conversion | Étend le calcul de la température en dessous de 0 °C, jusqu'à −50 °C |
