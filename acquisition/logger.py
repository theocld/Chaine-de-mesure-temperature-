# Enregistrement sur PC des mesures envoyées par le Pico
# Utilisation : python logger.py COM4 glace.csv
#
# Colonnes du fichier :
#   temps_s         temps depuis le lancement de l'acquisition, en s, au ms près
#   brut            valeur brute du convertisseur du MAX31865 (donnée d'origine)
#   resistance_ohm  résistance de la PT100 calculée par le Pico
#   temperature_C   température déduite de la résistance (norme PT100, au-dessus de 0 °C)

import math
import sys

import serial

# Coefficients normalisés de la PT100 (IEC 60751)
A, B, R0 = 3.9083e-3, -5.775e-7, 100.0


def r_vers_t(r):
    """Résistance en ohms vers température en °C, valable au-dessus de 0 °C."""
    return (-A + math.sqrt(A * A - 4 * B * (1 - r / R0))) / (2 * B)


def main():
    port, fichier = sys.argv[1], sys.argv[2]

    with serial.Serial(port, 115200, timeout=2) as ser, open(fichier, "w") as f:
        ser.reset_input_buffer()  # oublie les mesures envoyées avant le lancement
        ser.readline()            # jette la première ligne, souvent tronquée

        f.write("temps_s,brut,resistance_ohm,temperature_C\n")
        print("Acquisition en cours, Ctrl+C pour arrêter")
        print("temps_s  brut  R (ohm)   T (°C)")

        t0 = None
        try:
            while True:
                ligne = ser.readline().decode(errors="ignore").strip()
                if not ligne:
                    continue

                if ligne.startswith("#"):  # message de défaut envoyé par le Pico
                    f.write(ligne + "\n")
                    f.flush()
                    print(ligne)
                    continue

                try:
                    t_ms, brut, r = ligne.split(",")
                    t_ms, brut, r = int(t_ms), int(brut), float(r)
                except ValueError:
                    continue  # ligne incomplète ou abîmée : on l'ignore

                if t0 is None:
                    t0 = t_ms  # la première mesure reçue devient t = 0
                t = (t_ms - t0) / 1000
                temp = r_vers_t(r)

                f.write("{:.3f},{},{:.3f},{:.3f}\n".format(t, brut, r, temp))
                f.flush()
                print("{:7.3f}  {}  {:.3f}  {:.3f}".format(t, brut, r, temp))

        except KeyboardInterrupt:
            print("Enregistré :", fichier)


if __name__ == "__main__":
    main()
