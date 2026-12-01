# -*- coding: utf-8 -*-
"""Note de calage — réponse à la question : l'implantation ENCC est-elle correcte ?"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

B = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
OUT = os.path.join(B, "NOTE_CALAGE_ENCC_vs_SONATRACH_RIZ.docx")
d = Document(); s = d.sections[0]
s.top_margin=Cm(1.6); s.bottom_margin=Cm(1.6); s.left_margin=Cm(1.9); s.right_margin=Cm(1.9)
st=d.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(10); st.paragraph_format.space_after=Pt(4)
OR=RGBColor(0xC0,0x50,0x10); RD=RGBColor(0xA0,0x10,0x10); GR=RGBColor(0x40,0x40,0x40)
def sh(c,h):
    e=OxmlElement("w:shd"); e.set(qn("w:fill"),h); c._tc.get_or_add_tcPr().append(e)
def p(t="",b=False,z=10,c=None,a=None,sp=4):
    q=d.add_paragraph(); q.paragraph_format.space_after=Pt(sp)
    if a: q.alignment=a
    r=q.add_run(t); r.bold=b; r.font.size=Pt(z)
    if c: r.font.color.rgb=c
    return q
def tab(hdr,rows):
    t=d.add_table(rows=1,cols=len(hdr)); t.style="Table Grid"
    for i,h in enumerate(hdr):
        c=t.rows[0].cells[i]; c.text=""; r=c.paragraphs[0].add_run(h)
        r.bold=True; r.font.size=Pt(8.5); r.font.color.rgb=RGBColor(255,255,255); sh(c,"C05010")
    for ri,row in enumerate(rows):
        cs=t.add_row().cells
        for i,v in enumerate(row):
            cs[i].text=""; r=cs[i].paragraphs[0].add_run(v); r.font.size=Pt(8.5)
            if ri%2: sh(cs[i],"FAFAFA")
    return t

p("SONATRACH — DRI ARZEW (RIZ) — DÉPARTEMENT TRAVAUX",True,9,OR,WD_ALIGN_PARAGRAPH.CENTER,0)
p("NOTE TECHNIQUE DE CALAGE — RÉPONSE À LA QUESTION DU 01/12/2026",True,11,RD,WD_ALIGN_PARAGRAPH.CENTER,6)
p("L’implantation ENCC est-elle correcte par rapport au plan SONATRACH calé ?",True,10,GR,WD_ALIGN_PARAGRAPH.CENTER,8)

p("RÉPONSE COURTE",True,11,OR,0)
p("Le CALAGE est correct. L’IMPLANTATION est fausse.",True,11,RD,0)
p("Ce sont deux questions différentes, et c’est là que réside la confusion.",False,10,None,None,8)

p("1. LE CALAGE EST CORRECT — PREUVE MÉTRIQUE",True,10,OR,0)
p("Les deux fichiers — le plan d’implantation ENCC du 01/12/2026 et le levé SONATRACH « calé ZI-ENCC + Ouvrages "
  "souterrains » du 26/11/2026 — utilisent exactement le même repère :",False,10,None,None,3)
tab(["Paramètre", "Valeur vérifiée"],
    [["Origine (BATM.1)", "X = 732 659,0 · Y = 782 644,2"],
     ["Rotation", "−26,30°"],
     ["Emprise", "X 732 534 → 732 908 · Y 782 556 → 782 802"],
     ["Méthode", "Superposition 1:1 des calques réseaux, distances en planimétrie"]])
p("",0,4)
p("Vérification directe sur 5 réseaux identiques dans les deux DXF (écart résiduel mesuré) :",False,10,None,None,3)
tab(["Réseau", "Plan ENCC", "Levé SONATRACH", "Écart"],
    [["HY-_42P-BRUT_SPM (42\" Brut)", "116 sommets", "58 sommets", "0,000 m"],
     ["EAU-FERGOUG_-900 (Ø 900)", "32 sommets", "16 sommets", "0,000 m"],
     ["CONDUITE_GAZ_PROJETEE_RGG3", "18 sommets", "9 sommets", "0,000 m"],
     ["E_30KV_HORS_SERVICE", "40 sommets", "20 sommets", "0,000 m"],
     ["EAU_CHELEF_D800", "présent", "16 sommets", "même tracé (nom de calque différent)"]])
p("",0,4)
p("Conclusion du §1 : le plan ENCC est bien calé sur le fond SONATRACH. Il n’y a AUCUN décalage de coordonnées, "
  "AUCUNE rotation erronée et AUCUN déplacement de réseau. Les tracés se superposent au millimètre près.",True,10,GR,None,8)

p("2. L’IMPLANTATION EST FAUSSE — PREUVE PAR LES CHIFFRES",True,10,OR,0)
p("Le défaut n’est pas le calage : c’est la position des 26 semelles elles-mêmes, qui ont été posées SUR les réseaux "
  "correctement calés. Extraction automatique et mesure bord-de-semelle / paroi-de-réseau :",False,10,None,None,3)
tab(["Diagnostic", "Nombre", "Semelles concernées"],
    [["Coupure physique directe (0,00 m)", "11 / 26", "T06, RS01 à RS08, RN06, RN07"],
     ["Fouille en collision (≤ 1,00 m)", "6 / 26", "T07, T08, T09, DT01, RN04, RN05"],
     ["Semelle en pleine chaussée 2×2", "1 / 26", "T05 (s = +41,0 m)"],
     ["Servitude 42\" / rail / HT / Ø900", "6 / 26", "T01, T02, T03, DT02, RN02, RN03"],
     ["Libre (> 2,5 m)", "2 / 26", "T04, RN01"]])
p("",0,4)
p("Exemples mesurés : T06 coupe les 2 feeders d’éclairage du TPC à 0,00 m ; les 8 semelles RS01–RS08 coupent la liaison "
  "30 kV à 0,00 m ; RN06 et RN07 coupent l’EAU-FERGOUG Ø 900 à 0,00 m ; T07 est à 0,24 m de deux liaisons 30 kV actives ; "
  "T08 à 0,62 m du gaz RGG3 ; T05 est posée entre la bordure de chaussée (39,4 m) et le TPC (51,6 m).",False,10,None,None,4)
p("Ce ne sont pas des erreurs de superposition : ce sont des conflits réels entre l’ouvrage proposé et des réseaux actifs "
  "non déplaçables, mesurés sur un fond géoréférencé correct.",True,10,RD,None,8)

p("3. POURQUOI LA CONFUSION EST FRÉQUENTE",True,10,OR,0)
p("Un concepteur peut presenter un plan parfaitement calé géométriquement et livrer malgré tout une implantation "
  "inconstructible. Le calage répond à la question « où sommes-nous ? ». L’implantation répond à la question "
  "« peut-on construire ici ? ». La première est vérifiée ; la seconde ne l’est pas.",False,10,None,None,4)
p("S’y ajoute l’absence de profondeurs certifiées : 36 calques du levé SONATRACH sont à Z = 0,000 m et 4 portent des cotes "
  "aberrantes (jusqu’à + 2 524,29 m). Même avec un calage parfait, il manque la troisième dimension (Z) pour dimensionner "
  "les fondations. C’est l’objet de la réserve R-02 / condition S1.",False,10,None,None,8)

p("4. CONCLUSION OPÉRATIONNELLE",True,10,OR,0)
p("Le plan ENCC est CALÉ CORRECTEMENT sur le plan SONATRACH — la lettre de rejet REJ-01 ne reproche pas un défaut de calage, "
  "elle reproche une implantation physiquement impossible sur un fond pourtant bien calé.",True,10,RD,None,4)
p("Ce qui doit être revu, ce n’est donc pas le repère, mais l’implantation : aucun appui intermédiaire dans la 2×2 voies, "
  "le TPC, la voie ferrée et le faisceau Nord-Est ; profondeurs certifiées par détection 3D ; deux variantes comparées "
  "à l’échelle 1:1 avec tableau des distances. À défaut, l’Option 0 (réorganisation des quais bus) reste la seule voie "
  "qui élimine le risque à la source.",False,10,None,None,8)

tab(["Établi par — Coordination Travaux", "Vu — Chef du Département Travaux / DTEC"],
    [["Nom : KHELIL S. Z.\n\nSignature :\n\nDate :", "Nom :\n\nVisa :\n\nDate :"]])

d.save(OUT)
print("NOTE GENEREE:", OUT, os.path.getsize(OUT)//1024, "Ko")