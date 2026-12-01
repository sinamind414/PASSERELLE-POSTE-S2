# -*- coding: utf-8 -*-
"""Note de calage V2 — distingue fond obsolète (24/11) et fond RIZ correct (26/11 + 01/12)."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

B = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
OUT = os.path.join(B, "NOTE_CALAGE_ENCC_vs_SONATRACH_RIZ_V2.docx")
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
p("NOTE TECHNIQUE DE CALAGE (V2) — RÉPONSE À LA QUESTION DU 01/12/2026",True,11,RD,WD_ALIGN_PARAGRAPH.CENTER,6)
p("L’implantation ENCC est-elle correcte par rapport au plan SONATRACH calé ?",True,10,GR,WD_ALIGN_PARAGRAPH.CENTER,8)
p("Réf. : LQS/RIZ/DT/S2-PV-IMP-01 (PV d’audit) · LQS/RIZ/DT/S2-2026-REJ-01 (rejet) · fond RIZ 26/11/2026",False,8,GR,WD_ALIGN_PARAGRAPH.CENTER,8)

p("RÉPONSE COURTE",True,11,OR,0)
p("Le CALAGE du plan des 26 semelles est correct. L’IMPLANTATION est fausse.",True,11,RD,0)
p("Mais attention : l’ancien plan de masse ENCC du 24/11 était, lui, calé sur un FOND OBSOLETE. "
  "Ce sont deux dossiers différents, souvent confondus.",False,10,None,None,8)

p("1. LES DEUX FONDS — DISTINCTION ESSENTIELLE (PV § Traçabilité)",True,10,OR,0)
tab(["Plan", "Date", "Calage géométrique", "Fond utilisé", "Verdict"],
    [["passerelle -Plan Masse2.dxf", "24/11/2026", "Recalé à 0,0000 m sur 192 points communs",
      "FOND OBSOLETE : 43 réseaux absents, RGG3 décalé de 5,33 m (jusqu’à 6,91 m)", "❌ Fond périmé"],
     ["Plan d’implantation 26 semelles", "01/12/2026", "Intégré SANS décalage (0,00 mm) sur le RIZ",
      "FOND SONATRACH CORRECT (55 calques, 48 dans le corridor)", "✅ Calé, ❌ inconstructible"]])
p("",0,4)
p("Le PV d’audit du 01/12/2026 est explicite : le fond RIZ est intégré sans décalage (0,00 mm) dans le plan des 26 semelles ; "
  "en revanche la comparaison avec le plan de masse précédent confirme que celui-ci utilisait un fond obsolète. "
  "Empreinte MD5 du levé SONATRACH vérifiée.",False,10,None,None,8)

p("2. PREUVE MÉTRIQUE DU CALAGE CORRECT (26 semelles)",True,10,OR,0)
tab(["Réseau", "Plan 01/12", "Levé RIZ 26/11", "Écart"],
    [["HY-42P-BRUT_SPM (42\" Brut)", "116 sommets", "58 sommets", "0,000 m"],
     ["EAU-FERGOUG_-900 (Ø 900)", "32 sommets", "16 sommets", "0,000 m"],
     ["CONDUITE_GAZ_PROJETEE_RGG3", "18 sommets", "9 sommets", "0,000 m"],
     ["E_30KV_HORS_SERVICE", "40 sommets", "20 sommets", "0,000 m"]])
p("",0,4)
p("Conclusion : pour le plan des 26 semelles, AUCUN décalage de coordonnées, AUCUNE rotation erronée. "
  "Les tracés se superposent au millimètre près.",True,10,GR,None,8)

p("3. L’IMPLANTATION EST FAUSSE — PREUVE PAR LES CHIFFRES",True,10,OR,0)
tab(["Diagnostic", "Nombre", "Semelles concernées"],
    [["Coupure physique directe (0,00 m)", "11 / 26", "T06, RS01 à RS08, RN06, RN07"],
     ["Fouille en collision (≤ 1,00 m)", "6 / 26", "T07, T08, T09, DT01, RN04, RN05"],
     ["Semelle en pleine chaussée 2×2", "1 / 26", "T05 (s = +41,0 m)"],
     ["Servitude 42\" / rail / HT / Ø900", "6 / 26", "T01, T02, T03, DT02, RN02, RN03"],
     ["Libre (> 2,5 m)", "2 / 26", "T04, RN01"]])
p("",0,4)
p("Mesures : T06 coupe les 2 feeders du TPC à 0,00 m ; RS01–RS08 coupent le 30 kV HS à 0,00 m ; RN06–07 coupent l’Ø900 à "
  "0,00 m ; T07 à 0,24 m du 30 kV actif ; T08 à 0,62 m du RGG3. Ce sont des conflits réels sur un fond correctement calé.",False,10,None,None,4)
p("S’y ajoute l’absence de Z certifié (RT-01) : 33 calques à 0,000 m, 18 à TN, 4 aberrants jusqu’à + 2 524,29 m. "
  "Même avec un calage parfait, la troisième dimension manque pour dimensionner les fondations.",False,10,None,None,8)

p("4. CONCLUSION OPÉRATIONNELLE",True,10,OR,0)
p("La lettre REJ-01 et le PV REJ-IMP-01 ne reprochent PAS un défaut de calage du plan des 26 semelles : ils reprochent une "
  "implantation physiquement impossible sur un fond pourtant bien calé. Le vice de fond (43 réseaux absents, RGG3 décalé) "
  "concernait l’ANCIEN plan de masse du 24/11, désormais écarté.",True,10,RD,None,4)
p("Ce qui doit être revu : aucun appui intermédiaire dans la 2×2 voies, le TPC, la voie ferrée et le faisceau Nord-Est ; "
  "profondeurs certifiées (S1) ; deux variantes comparées à l’échelle 1:1 avec tableau des distances. À défaut, "
  "l’Option 0 (réorganisation des quais bus) reste la seule voie qui élimine le risque à la source.",False,10,None,None,8)

tab(["Établi par — Coordination Travaux", "Vu — Chef du Département Travaux / DTEC"],
    [["Nom : KHELIL S. Z.\n\nSignature :\n\nDate :", "Nom :\n\nVisa :\n\nDate :"]])

d.save(OUT)
print("NOTE V2 GENEREE:", OUT, os.path.getsize(OUT)//1024, "Ko")