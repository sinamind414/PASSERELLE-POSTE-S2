# -*- coding: utf-8 -*-
"""Note de position — incompatible terrain/réseaux + grutage."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os
BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
OUT = os.path.join(BASE, "NOTE_POSITION_Mauvais_Terrain_Grutage_Reseaux.docx")
doc = Document(); s = doc.sections[0]
s.top_margin=Cm(1.3); s.bottom_margin=Cm(1.3); s.left_margin=Cm(1.6); s.right_margin=Cm(1.6)
st=doc.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(9); st.paragraph_format.space_after=Pt(3)
ORANGE=RGBColor(0xC0,0x50,0x10); RED=RGBColor(0xA0,0x10,0x10); GREY=RGBColor(0x40,0x40,0x40)
def shade(c,h):
    tc=c._tc.get_or_add_tcPr(); e=OxmlElement("w:shd"); e.set(qn("w:fill"),h); tc.append(e)
def p(t="",b=False,z=9,c=None,a=None,sp=3):
    q=doc.add_paragraph(); q.paragraph_format.space_after=Pt(sp)
    if a: q.alignment=a
    r=q.add_run(t); r.bold=b; r.font.size=Pt(z)
    if c: r.font.color.rgb=c
    return q
p("SONATRACH — ACTIVITÉ LIQUÉFACTION & SÉPARATION",True,10,ORANGE,WD_ALIGN_PARAGRAPH.CENTER,0)
p("Direction Régionale Industrielle d’Arzew (RIZ) — Département Travaux / HSE",True,8,GREY,WD_ALIGN_PARAGRAPH.CENTER,5)
p("NOTE DE POSITION TECHNIQUE — REJET DE L’IMPLANTATION AÉRIENNE AU NIVEAU S2",True,10,RED,WD_ALIGN_PARAGRAPH.CENTER,4)
t=doc.add_table(rows=2,cols=4); t.style="Table Grid"; t.alignment=WD_TABLE_ALIGNMENT.CENTER
for i,v in enumerate(["RÉFÉRENCE","DATE","OBJET","DESTINATAIRE"]):
    c=t.rows[0].cells[i]; c.text=""; r=c.paragraphs[0].add_run(v); r.bold=True; r.font.size=Pt(7); r.font.color.rgb=RGBColor(255,255,255); shade(c,"C05010")
for i,v in enumerate(["RIZ/DT/S2-2026-POS-01","28/11/2026","Terrain S2 — réseaux ≤ −2 m et grutage sur réseaux actifs","Chef Département Travaux / MOA (VP Aval)"]):
    c=t.rows[1].cells[i]; c.text=""; r=c.paragraphs[0].add_run(v); r.font.size=Pt(7)
p("",0,3)
p("1. LE CONSTAT",True,9,ORANGE,0)
p("Les réseaux actifs du site S2 sont implantés entre −0,80 m (BT, fibre, HTA 30 kV) et −2,20 m (42\" Brut, RGG3, "
  "EAU-UDE RIZ, EAU-DRE). Aucun réseau n’est à plus de −2 m. Le terrain naturel entre le plateau S2 (+27,51 m) et la 2×2 voies "
  "(+22,37 m) forme un talus de 20,2 % qui abrite la conduite hydrocarbures 42\" et l’EAU-DRE. Ce secteur est, par construction, "
  "un couloir de servitudes enterrées — pas un sol d’appui pour une passerelle.",False,9,None,None,4)
p("2. POURQUOI CE TERRAIN EST INADEQUAT",True,9,ORANGE,0)
for x in [
 "• Profondeur de fondation = profondeur des réseaux : une semelle isolée de 2,50 à 3,60 m doit être fichée à −1,50/−2,20 m "
 "pour trouver un sol de portance. Elle occupe donc exactement la tranche des réseaux : 11 semelles sur 15 en collision directe (0,04 à 1,19 m).",
 "• Le cône de diffusion à 45° aggrave le conflit : même un appui décalé charge la conduite voisine (P1 à 0,77 m du 42\"). "
 "La bande de servitude 42\" interdit toute excavation mécanique, indépendamment de la profondeur.",
 "• Aucune « solution par le dessus » : même à > −3,50 m, une semelle 3×3 m transmet encore 67 à 89 kPa au réseau sous-jacent "
 "et scelle l’accès des exploitants pour la réhabilitation du RGG3, de l’UDE RIZ ou du 30 kV.",
 "• Le déplacement des seuls appuis bute sur des obstacles physiques : P5 (BT à 0,35 m dans un TPC de 2,14 m), "
 "P9 (RGG3 à 0,04 m), P13–P14 (30 kV à 0,20/0,22 m), P1/P2 (servitude 42\").",
]:
    p(x,False,8.5,None,None,2)
p("3. LE GRUTAGE TRAVERSE CES MÊMES RÉSEAUX",True,9,ORANGE,0)
p("Le levage de la travée de 38,77 m (45–70 T) impose une grue mobile 300–400 T à stabilisateurs (80–120 T/patin, "
  "emprise 10×10 m). L’audit des six zones G1–G6 conclut à 0 zone conforme :",False,8.5,None,None,2)
t2=doc.add_table(rows=1,cols=3); t2.style="Table Grid"; t2.alignment=WD_TABLE_ALIGNMENT.CENTER
for i,v in enumerate(["ZONE","CONFLIT MESURÉ AU PATIN","VERDICT"]):
    c=t2.rows[0].cells[i]; c.text=""; r=c.paragraphs[0].add_run(v); r.bold=True; r.font.size=Pt(7); r.font.color.rgb=RGBColor(255,255,255); shade(c,"C05010")
zr=[("G1 / G2 — Talus S2","42\" Brut à 0,0 m · EAU-DRE 0,0/0,9 m · pente 20,2 %","IMPOSSIBLE — poinçonnement 42\""),
    ("G3 — 2×2 voies","30 kV à 0,0 m · BT 0,5 m — R=16,9 m mais ferme la 2×2","IMPOSSIBLE — bloque l’axe ZIA"),
    ("G4 / G5 — Rive NE / Rampe U","RGG3 à 0,0 m · fibre 0,1 m · UDE RIZ 0,0 m","IMPOSSIBLE — patins sur gaz/eau"),
    ("G6 — Parking Nord","HT 60/220 kV GRTE à 0,0 m · EAU-DRE 0,0 m · R=56,6 m","IMPOSSIBLE — arc HT + hors portée")]
for a,b,c_ in zr:
    cells=t2.add_row().cells
    for i,v in enumerate([a,b,c_]):
        cells[i].text=""; r=cells[i].paragraphs[0].add_run(v); r.font.size=Pt(7)
        if i==2: r.bold=True; r.font.color.rgb=RED
p("",0,2)
p("Contrainte diffusée (2:1) aux profondeurs réelles : à −1,0 m, une plaque 2×2 m transmet 109–131 kPa (1,1–1,3 bar) sous "
  "100–120 T/patin ; plaque 3×3 m : 61–74 kPa. À −2,0 m : 61–74 kPa (2×2) et 39–47 kPa (3×3). Ces surcharges s’appliquent "
  "directement sur le 42\" Brut, le RGG3 et le 30 kV — avec risque d’ovalisation, d’amorçage et d’arrêt d’urgence ZIA.",False,8.5,None,None,4)
p("4. CONCLUSION — MAUVAIS TERRAIN, MAUVAISE MÉTHODE",True,9,RED,0)
p("Le site S2, avec des réseaux actifs à moins de 2 m de profondeur, n’est pas un terrain de fondation pour une passerelle aérienne. "
  "Les fondations et le grutage traversent les mêmes corridors vitaux : le projet déplace le risque au lieu de le supprimer. "
  "En l’état, aucune validation BPE n’est recevable. La voie conforme à la hiérarchie HSE est l’élimination du danger à la source : "
  "Option 0 (réorganisation des quais de dépose/reprise des bus de part et d’autre du Poste S2, suppression de la traversée) "
  "ou, à défaut, sécurisation au sol asservie (15–35 M DA) — avec gabarit aérien libre 24h/24 et zéro conflit réseaux.",False,9,None,None,4)
p("PRÉALABLES AVANT TOUTE DÉCISION : S0 (corridor 14 m écrit sous 48 h) · S1 (détection 3D + sondages + avis exploitants) · "
  "R-01 à R-12 notifiées formellement · PA-1 à PA-4 maintenus.",True,8,RED,None,4)
p("Établi par (Coordination Travaux / HSE) : ......................................................................",False,7,GREY,None,1)
p("Visa Chef du Département Travaux : ....................................................................................",False,7,GREY,None,1)
doc.save(OUT); print("NOTE GENEREE:",OUT,os.path.getsize(OUT)//1024,"Ko")