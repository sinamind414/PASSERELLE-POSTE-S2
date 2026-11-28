# -*- coding: utf-8 -*-
"""Fiche technique 1 page — faisabilité fondations selon profondeur réelle des réseaux."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
OUT = os.path.join(BASE, "FICHE_Faisabilite_Fondations_Profondeur_Reseaux_11-12-2026.docx")

doc = Document()
sec = doc.sections[0]
sec.top_margin = Cm(1.2); sec.bottom_margin = Cm(1.2)
sec.left_margin = Cm(1.5); sec.right_margin = Cm(1.5)

st = doc.styles["Normal"]
st.font.name = "Calibri"; st.font.size = Pt(8)
st.paragraph_format.space_after = Pt(2)
st.paragraph_format.line_spacing = 1.0

ORANGE = RGBColor(0xC0, 0x50, 0x10)
RED = RGBColor(0xB0, 0x10, 0x10)
GREY = RGBColor(0x40, 0x40, 0x40)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:fill"), hexcolor); tcPr.append(sh)

def p(text="", bold=False, size=8, color=None, align=None, space=2):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(space)
    if align: par.alignment = align
    r = par.add_run(text); r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    return par

# --- En-tête ---
p("SONATRACH — ACTIVITÉ LIQUÉFACTION & SÉPARATION", True, 9, ORANGE, WD_ALIGN_PARAGRAPH.CENTER, 0)
p("Direction Régionale Industrielle d’Arzew (RIZ) — Département Travaux / HSE", True, 8, GREY, WD_ALIGN_PARAGRAPH.CENTER, 4)

t = doc.add_table(rows=1, cols=4); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = ["RÉFÉRENCE", "DATE", "OBJET", "STATUT"]
obj = t.rows[0].cells
for i, v in enumerate(hdr):
    obj[i].text = ""; r = obj[i].paragraphs[0].add_run(v); r.bold = True; r.font.size = Pt(7); r.font.color.rgb = RGBColor(255,255,255); shade(obj[i], "C05010")
vals = ["RIZ/DT/S2-2026-FON-01", "28/11/2026", "Faisabilité fondations selon profondeur réelle des réseaux — revue A-01 du 11/12", "Document d’instruction — avis technique"]
r2 = t.add_row().cells
for i, v in enumerate(vals):
    r2[i].text = ""; rr = r2[i].paragraphs[0].add_run(v); rr.font.size = Pt(7)
for c in t.rows[1].cells: shade(c, "F2F2F2")

p("", 0, 4)
p("FICHE TECHNIQUE — DIFFUSION TABLE RONDE DU 11/12/2026 (ENGAGEMENT ENCC A-01)", True, 9, RED, WD_ALIGN_PARAGRAPH.CENTER, 4)

# --- Base de calcul ---
p("BASE DE CALCUL", True, 8, ORANGE, 0)
p("Semelles superficielles 2,8 × 2,8 m à 3,6 × 3,6 m (fond de fouille −1,90 à −2,20 m, fouille blindée ≈ 4,5 × 4,5 m) ; "
  "grue mobile 300–400 T (80–120 T/patin) ; diffusion 2:1. Réseaux confirmés entre −1,00 m et −2,20 m "
  "(BT/FO/30 kV : −0,80 à −1,30 m ; gaz/eau/42\" : −1,20 à −2,20 m).", False, 7.5, None, None, 4)

# --- Matrice ---
p("MATRICE COMPARATIVE SELON LA PROFONDEUR RÉELLE (S1)", True, 8, ORANGE, 0)
cols = ["Critère", "Réseaux à −1,00 m", "Réseaux à −2,00 m", "Réseaux > −3,50 m (optimiste)"]
rows = [
 ["Collisions 3D semelles P1–P15",
  "11/15 collisions directes (P5–P15) + ascenseur à 0,65 m du 30 kV",
  "11/15 collisions directes ; le fond de fouille coupe axe/génératrice des réseaux",
  "0 collision physique, mais servitude scellée : accès aux réseaux interdit"],
 ["Charge permanente sur conduites",
  "Incompatible — béton posé sur réseaux (écrasement)",
  "Incompatible — contact direct / décompression latérale (P1 à 0,77 m du 42\")",
  "Surcharge durable 67–89 kPa (0,67–0,89 bar) sous semelle 3×3 m → tassements différentiels"],
 ["Terrassements & pelle 22 T",
  "Fouille mécanique interdite sur 14/15 appuis",
  "Fouille interdite sur 14/15 ; pieux exclus à 4 cm du RGG3 (P9) et 20 cm du 30 kV (P13–P14)",
  "Fouille sous permis strict (PA-1) ; pieux profonds exclus sur 11 superpositions"],
 ["Grutage 300–400 T (100–120 T/patin) — diffusion 2:1",
  "CRITIQUE : plaque 2×2 → 109–131 kPa (1,1–1,3 bar) ; plaque 3×3 → 61–74 kPa. Ponts de charge obligatoires",
  "TRÈS ÉLEVÉ : 2×2 → 61–74 kPa ; 3×3 → 39–47 kPa. Calcul d’ovalisation + avis exploitant exigés",
  "ATTÉNUÉ : 2×2 → 32–39 kPa ; 3×3 → 23–28 kPa. Faisable hors talus 20,2 % et hors G6 (HT)"],
 ["Maintenance & projet RGG3",
  "Blocage total : intervention impossible sans détruire l’ouvrage",
  "Blocage total : incompatibilité frontale avec réhabilitation RGG3 et servitude 42\"",
  "Refus probable des exploitants : semelle de pont au-dessus d’un gazoduc / 30 kV à entretenir"],
 ["Verrous hors profondeur (S0, HT, C1–C3)",
  "Inchangés et bloquants (14 m, G3 ferme 2×2, G6 sous 60/220 kV, coactivité)",
  "Inchangés et bloquants",
  "Inchangés : même à −5 m, gabarit 14 m, fermeture 2×2, HT et exposition piétonne restent entiers"],
 ["Cotation matrice V5 (A3–A5)",
  "Bascule P4 × G4 = 16 (critique maximal)",
  "Bascule P4 × G4 = 16 (critique maximal)",
  "Maintien P3 × G3/G4 = 9–12 (majeur / critique)"],
 ["VERDICT CONSTRUCTIBILITÉ",
  "NON CONSTRUCTIBLE — dévoiement massif ou abandon du tracé",
  "NON CONSTRUCTIBLE — dévoiement massif ou reconception complète",
  "CONDITIONNEL ET TRÈS CONTRAINT — accords écrits + ponts de charge + verrous B/C non résolus"],
]
tb = doc.add_table(rows=1, cols=4); tb.style = "Table Grid"; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
widths = [Cm(3.6), Cm(4.3), Cm(4.3), Cm(4.3)]
for i, h in enumerate(cols):
    c = tb.rows[0].cells[i]; c.text = ""; rr = c.paragraphs[0].add_run(h); rr.bold = True; rr.font.size = Pt(7); rr.font.color.rgb = RGBColor(255,255,255); shade(c, "C05010")
for ri, row in enumerate(rows):
    cells = tb.add_row().cells
    for i, v in enumerate(row):
        cells[i].text = ""; rr = cells[i].paragraphs[0].add_run(v)
        rr.font.size = Pt(6.5)
        if ri == len(rows)-1:
            rr.bold = True; rr.font.color.rgb = RED
        if ri % 2 == 1: shade(cells[i], "FAFAFA")
for r in tb.rows:
    for i, c in enumerate(r.cells):
        c.width = widths[i]

p("", 0, 3)
p("ENSEIGNEMENT CLÉ POUR LA REVUE DU 11/12/2026", True, 8, ORANGE, 0)
p("1. « Les réseaux sont peut-être plus profonds, on passera au-dessus » : même à > −3,50 m, une semelle 3×3 m transmet "
  "67–89 kPa et interdit toute réparation du RGG3 / UDE RIZ / 30 kV. Les câbles BT/HTA/FO sont réglementairement à −0,80/−1,30 m "
  "et le gaz/eau/42\" à −1,20/−2,20 m — soit les deux scénarios de collision directe.", False, 7.5, None, None, 2)
p("2. « On décalera les semelles ou on passera sur pieux » : tout plan A-01 non appuyé sur une détection 3D géoréférencée (S1), "
  "des sondages contradictoires et les visas écrits des exploitants (servitude 42\" Brut, projet RGG3) reste une esquisse non validable en BPE.", False, 7.5, None, None, 4)

p("4 CONTRÔLES IMMÉDIATS À POSER SUR LA TABLE", True, 8, ORANGE, 0)
for txt in [
 "1. Tableau d’interfaces par appui (P1–P15 + ascenseur) : distance bord de fouille blindée / paroi du réseau (pas axe/axe) + cote Z mesurée.",
 "2. Enveloppe de diffusion (G1–G6 + semelles) : refuser les simples plaques sous 100 T/patin au-dessus du 42\" ou du RGG3 ; exiger l’abaque constructeur réel.",
 "3. Visas écrits des exploitants : couloirs de maintenance et planning du projet Réhabilitation RGG3.",
 "4. Priorité S0 : aucun examen des fondations n’a de sens tant que l’exploitation n’a pas tranché par écrit le corridor 14,00 m et l’Option 0 (quais bus).",
]:
    p(txt, False, 7.5, None, None, 2)

p("", 0, 3)
p("CONCLUSION — Avec des réseaux à −1/−2 m, l’implantation actuelle n’est pas constructible sans dévoiement ni reconception. "
  "Le déplacement des seuls appuis (hors servitude 42\" et hors TPC) et des fondations profondes hors enveloppes restent la seule voie "
  "technique, sous réserve des visas exploitants et du préalable S0.", True, 7.5, RED, None, 3)

p("Établi par : Coordination Travaux / HSE RIZ ...........................................................", False, 7, GREY, None, 1)
p("Visa Chef du Département Travaux : ................................................................................", False, 7, GREY, None, 1)

doc.save(OUT)
print("FICHE GENEREE:", OUT, os.path.getsize(OUT)//1024, "Ko")