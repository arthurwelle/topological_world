"""Disputed borders from the Esri Vector Basemaps reference document (v2, January 2024).

The table "Esri Vector Basemaps Disputed Boundaries with IDs" (page 26 on) lists every boundary
line drawn dashed in those basemaps.  It mixes international borders with internal lines
(Kashmir districts, South Ossetia, Northern Cyprus...).  Each row is matched here to the pair
of countries whose shared border it disputes, or left out with the reason.

    python scripts/20_disputas.py      ->  dados/processados/disputas_esri.csv
"""
import csv, importlib, re, sys

import fitz

sys.path.insert(0, "scripts")
G = importlib.import_module("04_gera_saida")
PDF = "docs/esrivectorbasemaps_referencedoc_v2_da2024.pdf"

# DisputeID -> pair of countries (ISO 3166 alpha-2 as in paises.py), or the reason it is left out
PAIR = {
    1: "CN RU", 2: "CN IN", 3: "CN IN", 96: "CN IN", 102: "CN IN", 103: "CN IN",
    4: "BT CN", 5: "BT CN", 14: "BT CN", 104: "BT CN", 105: "BT CN",
    6: "CN TJ",
    7: "CN PK", 122: "CN PK", 133: "CN PK",                    # Trans-Karakoram Tract, claimed by India
    13: "CN PK",
    8: "IN PK", 10: "IN PK", 17: "IN PK", 98: "IN PK", 99: "IN PK", 108: "IN PK",
    9: "IN NP", 11: "IN NP", 12: "IN NP",
    20: "AR CL", 27: "AR CL",
    21: "BR UY", 22: "BR UY",
    23: "GY SR", 24: "GY SR",
    25: "FR SR", 26: "FR SR",                                  # French Guiana
    30: "MW TZ", 32: "MW TZ", 33: "MW TZ", 34: "MW TZ", 35: "MW TZ", 36: "MW TZ",
    37: "ET SO",
    38: "SD SS", 39: "SD SS", 138: "SD SS", 139: "SD SS",
    40: "EG SD", 41: "EG SD", 42: "EG SD",                     # Hala'ib Triangle
    45: "JO PS",                                               # West Bank and Jordan
    46: "IL LB", 49: "IL LB",                                  # 49: Shebaa Farms, by the Golan
    47: "IL SY", 48: "IL SY",                                  # Golan Heights
    50: "CY GB", 51: "CY GB",                                  # Akrotiri and Dhekelia
    53: "KE SS", 54: "KE SS", 56: "KE SS",                     # Ilemi Triangle
    57: "IL PS", 145: "IL PS", 157: "IL PS", 245: "IL PS",
    58: "CD CG", 59: "CD CG",
    70: "HR SI", 71: "HR RS", 72: "HR RS",
    73: "RS XK", 74: "RS XK", 75: "RS XK",
    80: "EH MA", 81: "EH MA", 82: "EH MA", 83: "EH MA",
    100: "KP KR", 101: "KP KR",
    260: "GY VE",
    15: "-linha interna da Caxemira", 18: "-linha interna da Caxemira", 92: "-linha interna da Índia",
    94: "-linha interna da Caxemira", 97: "-linha interna da Índia", 194: "-linha interna da Caxemira",
    28: "-linha interna da Argentina",
    29: "-Guantánamo não cria fronteira no mapa",
    43: "-Nagorno-Karabakh fica no Azerbaijão", 44: "-Nagorno-Karabakh fica no Azerbaijão",
    52: "-zona neutra da ONU fica em Chipre",
    60: "-Ossétia do Sul fica na Geórgia", 62: "-Ossétia do Sul fica na Geórgia", 64: "-Ossétia do Sul fica na Geórgia",
    65: "-Ossétia do Sul fica na Geórgia", 61: "-Abecásia fica na Geórgia", 63: "-Abecásia fica na Geórgia",
    66: "-Chipre do Norte fica em Chipre", 67: "-Chipre do Norte fica em Chipre",
    68: "-Chipre do Norte fica em Chipre", 69: "-Chipre do Norte fica em Chipre",
    90: "-Hong Kong e Macau ficam na China",
}


def rows():
    doc = fitz.open(PDF)
    lines = [l.strip() for p in range(25, doc.page_count) for l in doc[p].get_text().splitlines()]
    out, i = [], 0
    while i < len(lines) - 1:
        if re.fullmatch(r"\d+", lines[i]) and re.fullmatch(r"Admin\d", lines[i + 1]):
            j, name = i + 2, []
            while j < len(lines) and "default map view" not in lines[j] \
                    and not (re.fullmatch(r"\d+", lines[j]) and lines[j + 1].startswith("Admin")):
                name.append(lines[j]); j += 1
            text = re.sub(r"\s+", " ", " ".join(name)).replace("\ufffd", "'")
            text = re.sub(r"\s*\(see also[^)]*\)|\s*None.*$|\s*U\.S\. Department.*$", "", text, flags=re.I)
            out.append((int(lines[i]), lines[i + 1], text.strip()))
            i = j
        else:
            i += 1
    return out


def main():
    table = rows()
    assert len(table) == 98 and set(PAIR) == {r[0] for r in table}, sorted({r[0] for r in table} ^ set(PAIR))
    target = G.D["target"]
    with open("dados/processados/disputas_esri.csv", "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["dispute_id", "nivel", "linha_esri", "pais_a", "pais_b", "usada", "motivo"])
        for i, level, text in table:
            v = PAIR[i]
            if v.startswith("-"):
                w.writerow([i, level, text, "", "", "nao", v[1:]])
            else:
                a, b = v.split()
                assert frozenset((a, b)) in target, v
                w.writerow([i, level, text, a, b, "sim", ""])
    used = sorted({PAIR[i] for i in PAIR if not PAIR[i].startswith("-")})
    print(len(table), "linhas;", len(used), "fronteiras disputadas:", ", ".join(used))


if __name__ == "__main__":
    main()
