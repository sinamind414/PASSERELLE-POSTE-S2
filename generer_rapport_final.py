# -*- coding: utf-8 -*-
"""RAPPORT FINAL CORRIGE — consolidation de tous les audits Passerelle S2 (01/12/2026)."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

B = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
OUT = os.path.join(B, "RAPPORT_FINAL_CORRIGE_Passerelle_S2_Implantation.docx")
FIG1 = os.path.join(B, "rendu_final_ENCC", "vue_globale_v2.png")
FIG2 = os.path.join(B, "rendu_RIZ_V53", "coupe_longitudinale_P1_P6.png")
FIG3 = os.path.join(B, "rendu_final_ENCC", "planche_audit_26semelles.png")
FIG4 = os.path.join(B, "rendu_haubanee", "vue_globale.png")

d = Document(); s = d.sections[0]
s.top_margin=Cm(1.5); s.bottom_margin=Cm(1.5); s.left_margin=Cm(1.8); s.right_margin=Cm(1.8)
st=d.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(9.5)
st.paragraph_format.space_after=Pt(3); st.paragraph_format.line_spacing=1.05
OR=RGBColor(0xC0,0x50,0x10); RD=RGBColor(0xA0,0x10,0x10); GR=RGBColor(0x40,0x40,0x40); BL=RGBColor(0x10,0x35,0x70)
def sh(c,h):
    e=OxmlElement("w:shd"); e.set(qn("w:fill"),h); c._tc.get_or_add_tcPr().append(e)
def p(t="",b=False,z=9.5,c=None,a=None,sp=3):
    q=d.add_paragraph(); q.paragraph_format.space_after=Pt(sp)
    if a:q.alignment=a
    r=q.add_run(t); r.bold=b; r.font.size=Pt(z)
    if c:r.font.color.rgb=c
    return q
def h(t,z=11.5,c=OR):
    q=d.add_paragraph(); q.paragraph_format.space_before=Pt(7); q.paragraph_format.space_after=Pt(3)
    r=q.add_run(t); r.bold=True; r.font.size=Pt(z); r.font.color.rgb=c
    return q
def bul(t,z=9.5):
    q=d.add_paragraph(style="List Bullet"); q.paragraph_format.space_after=Pt(2)
    r=q.add_run(t); r.font.size=Pt(z); return q
def num(t,z=9.5):
    q=d.add_paragraph(style="List Number"); q.paragraph_format.space_after=Pt(2)
    r=q.add_run(t); r.font.size=Pt(z); return q
def tab(hdr,rows,widths=None):
    t=d.add_table(rows=1,cols=len(hdr)); t.style="Table Grid"; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,hh in enumerate(hdr):
        c=t.rows[0].cells[i]; c.text=""; r=c.paragraphs[0].add_run(hh)
        r.bold=True; r.font.size=Pt(8); r.font.color.rgb=RGBColor(255,255,255); sh(c,"C05010")
    for ri,row in enumerate(rows):
        cs=t.add_row().cells
        for i,v in enumerate(row):
            cs[i].text=""; r=cs[i].paragraphs[0].add_run(v); r.font.size=Pt(8)
            if ri%2:sh(cs[i],"FAFAFA")
        if widths:
            for i,w in enumerate(widths): cs[i].width=w
    return t
def fig(path,caption,width=Cm(16.0)):
    if not os.path.exists(path):return
    d.add_picture(path,width=width); d.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
    q=d.add_paragraph(); q.alignment=WD_ALIGN_PARAGRAPH.CENTER; q.paragraph_format.space_after=Pt(5)
    r=q.add_run(caption); r.italic=True; r.font.size=Pt(7.5); r.font.color.rgb=GR

# ==================== PAGE DE GARDE ====================
p("SONATRACH — ACTIVITÉ LIQUÉFACTION & SÉPARATION",True,9,OR,WD_ALIGN_PARAGRAPH.CENTER,0)
p("Direction Régionale Zone Industrielle d’Arzew (RIZ)",True,8.5,GR,WD_ALIGN_PARAGRAPH.CENTER,12)
p("RAPPORT TECHNIQUE FINAL CORRIGÉ",True,16,RD,WD_ALIGN_PARAGRAPH.CENTER,4)
p("AUDIT D’IMPLANTATION — PASSERELLE PIÉTONNE POSTE S2",True,12,BL,WD_ALIGN_PARAGRAPH.CENTER,4)
p("Fondations · Réseaux souterrains · Calage · Cotations · Verdict",True,10,GR,WD_ALIGN_PARAGRAPH.CENTER,16)
tab(["Référence", "Date", "Statut"],
    [["RIZ/DT/S2-2026-RAPP-FINAL", "01/12/2026", "AVIS DÉFAVORABLE — BPE REFUSÉ"]],
    [Cm(5.0),Cm(4.0),Cm(7.0)])
p("",0,8)
p("Pièces analysées : plan d’implantation des fondations (26 semelles) et profil en long, Ind. A, remis le 01/12/2026 · "
  "leué topographique SONATRACH RIZ calé (55 calques, 26/11/2026) · PV d’audit LQS/RIZ/DT/S2-PV-IMP-01 · "
  "lettre de rejet LQS/RIZ/DT/S2-2026-REJ-01 · avis technique V5.1 du 27/11/2026.",False,8.5,GR,WD_ALIGN_PARAGRAPH.CENTER,6)
p("Coordination Travaux — KHELIL S. Z.    |    Visa Chef du Département Travaux / DTEC",True,8.5,GR,WD_ALIGN_PARAGRAPH.CENTER,0)

d.add_page_break()

# ==================== SYNTHÈSE ====================
h("SYNTHÈSE EXÉCUTIVE — LES TROIS CORRECTIONS ESSENTIELLES")
p("Ce rapport corrige trois confusions qui ont obscuri le dossier. Elles sont désormais tranchées :",False,9.5,None,None,4)
tab(["Question posée", "Réponse corrigée", "Preuve"],
    [["L’implantation ENCC est-elle calée sur le plan SONATRACH ?",
      "OUI — calage exact à 0,00 mm. Mais l’ancien plan de masse du 24/11 utilisait un fond obsolète.",
      "5 réseaux identiques superposés : écart 0,000 m ; PV § traçabilité"],
     ["Les distances cotées sur le plan sont-elles fausses ?",
      "NON — les cotes internes sont exactes. Mais elles ne mesurent PAS les distances aux réseaux.",
      "51 DIMENSION décodées : 38,771 / 25,004 / 12,662 / 8,313 / 6,000 m"],
     ["L’implantation est-elle constructible ?",
      "NON — 11 semelles coupent un réseau à 0,00 m, 6 sont en fouille ≤ 1 m, T05 est sur la chaussée.",
      "Mesure croisée bord semelle → paroi réseau, fond RIZ"]],
    [Cm(5.2),Cm(6.5),Cm(4.7)])
p("",0,4)
p("VERDICT : le plan est calé correctement et coté correctement — mais il est impossible à construire en l’état. "
  "Le défaut est l’EMPLACEMENT des appuis, pas le repère ni les cotes.",True,10,RD,None,6)

# ==================== 1. CALAGE ====================
h("1. CALAGE — DEUX FONDS, DEUX VÉRITÉS")
p("Le PV d’audit du 01/12/2026 établit une distinction décisive :",False,9.5,None,None,3)
tab(["Plan", "Calage", "Fond utilisé", "Verdict"],
    [["passerelle -Plan Masse2.dxf (24/11)", "0,0000 m sur 192 points communs",
      "FOND OBSOLETE : 43 réseaux absents, RGG3 décalé de 5,33 à 6,91 m", "Écarté"],
     ["Plan d’implantation 26 semelles (01/12)", "0,00 mm sur le RIZ",
      "FOND SONATRACH CORRECT (55 calques / 48 dans le corridor)", "Calé mais inconstructible"]])
p("",0,3)
tab(["Réseau (calque RIZ)", "Plan 01/12", "Levé 26/11", "Écart"],
    [["HY-42P-BRUT_SPM (42\")", "116 sommets", "58 sommets", "0,000 m"],
     ["EAU-FERGOUG_-900 (Ø 900)", "32 sommets", "16 sommets", "0,000 m"],
     ["CONDUITE_GAZ_PROJETEE_RGG3", "18 sommets", "9 sommets", "0,000 m"],
     ["E_30KV_HORS_SERVICE", "40 sommets", "20 sommets", "0,000 m"]])
p("",0,3)
p("Conclusion §1 : aucun décalage de coordonnées ni de rotation (−26,30°) dans le plan des 26 semelles. "
  "Les conflits mesurés sont donc réels, et non un artefact de superposition.",True,9.5,GR,None,5)

# ==================== 2. COTATIONS ====================
h("2. COTATIONS — ELLES SONT JUSTES, MAIS ELLES NE MESURENT PAS LES RÉSEAUX")
p("Les 51 entités DIMENSION du plan ont été décodées. Toutes les valeurs sont conformes à la géométrie annoncée :",False,9.5,None,None,3)
tab(["Cotation", "Valeur", "Nature"],
    [["*D152", "38,771 m", "Travée principale"],
     ["*D153", "25,004 m", "Galerie de départ"],
     ["*D157 / *D161", "8,313 / 12,662 m", "Chaussées NE / SO"],
     ["*D173 à *D178", "6,000 m × 6", "Entraxes des semelles"],
     ["*D200 / *D199", "5,500 / 1,500 m", "Semelle filante / isolée"]])
p("",0,3)
p("Mais aucune cote n’indique : « cette semelle est à X m du gaz RGG3 ». Les distances de 0,00 m / 0,24 m / 0,62 m "
  "citées dans le rejet proviennent d’une MESURE CROISÉE du MOA (superposition + mesure bord semelle → paroi réseau), "
  "pas des cotations du plan. L’absence de ces distances est précisément la réserve RT-02.",True,9.5,RD,None,5)
p("Analogie : un plan de maison parfaitement coté mais construit au milieu d’une conduite de gaz — les cotes sont justes, "
  "l’emplacement est faux. Corriger les cotes ne changerait rien ; il faut déplacer l’ouvrage.",False,9.5,GR,None,5)

# ==================== 3. CONFLITS ====================
h("3. ÉTAT DES 26 SEMELLES — PREUVE PAR LES CHIFFRES")
tab(["Diagnostic", "Nombre", "Semelles"],
    [["Coupure directe (0,00 m)", "11 / 26", "T06, RS01–RS08, RN06, RN07"],
     ["Fouille blindée ≤ 1,00 m", "6 / 26", "T07, T08, T09, DT01, RN04, RN05"],
     ["Pleine chaussée 2×2", "1 / 26", "T05 (s = +41,0 m)"],
     ["Servitude 42\" / rail / HT / Ø900", "6 / 26", "T01, T02, T03, DT02, RN02, RN03"],
     ["Libre (> 2,5 m)", "2 / 26", "T04, RN01"]])
p("",0,3)
tab(["Appui", "Conflit mesuré (bord semelle → réseau)", "Risque"],
    [["T06", "2 feeders TPC éclairage à 0,00 m", "Sectionnement + coupure 2×2"],
     ["RS01–RS08", "Liaison 30 kV HS à 0,00 m ; UDE 20\" à 0,32–0,53 m", "Tranchée 50 m sur 30 kV"],
     ["RN06–RN07", "EAU-FERGOUG Ø 900 à 0,00 m", "Massif sur conduite maîtresse"],
     ["T07", "30 kV actif à 0,24 m ; 13 réseaux ≤ 2,5 m", "Amorçage mortel"],
     ["T08", "Gaz RGG3 à 0,62 m ; UDE 20\" à 0,92 m", "Fouille sur gaz"],
     ["T05", "Chaussée SO circulée (bordure 39,4 / TPC 51,6)", "Choc poids lourds"]])
fig(FIG1,"Figure 1 — Maquette d’audit 1:1 : 26 semelles colorées par diagnostic sur le fond RIZ à 48 réseaux.")

# ==================== 4. RÉSERVES ====================
h("4. RÉSERVES BLOQUANTES (PV RT-01 À RT-05)")
tab(["Réserve", "Constat", "Exigence"],
    [["RT-01", "33 calques à Z = 0,000 m ; 18 à TN ; 4 aberrants (+2 524,29 m)", "Détection 3D + sondages XYZ sous permis"],
     ["RT-02", "17 semelles ≤ 1 m, dont 11 à 0,00 m", "Garde ≥ 5 m hydro/gaz ; hors fouille pour eau/30 kV/FO"],
     ["RT-03", "T05 sur chaussée, T06 dans le TPC, T03/T04 à 2,32–2,63 m du rail", "Supprimer T05, dégager T06, note ferroviaire"],
     ["RT-04", "0 plan de grutage ; talus/NE sur réseaux ; sous HT GRTE", "Abaques, ponts de charge, visa GRTE écrit"],
     ["RT-05", "Profil arrêté à 82,86 m ; Rampe U omise (~103 m, −6,10 m, 7,5–8,5 %)", "Profil complet, MNT purgé, ascenseur/tapis clarifié"]])
fig(FIG2,"Figure 2 — Coupe longitudinale : tablier, semelles et réseaux RIZ à découvert sous l’ouvrage.")

# ==================== 5. PROFIL ====================
h("5. PROFIL EN LONG — INCOMPLÉTITUDE")
tab(["Abscisse", "Z projet", "Constat"],
    [["0,00 m", "+27,46", "Départ Poste S2, rampe +2,88 %"],
     ["37,94 m", "+28,55", "Début palier horizontal"],
     ["50,24–60,78 m", "+28,55", "2×2 voies : tirant d’air libre ~4,7–5,0 m → déficit 9,0–9,3 m vs 14 m"],
     ["82,86 m", "+28,55", "ARRÊT BRUTAL de la ligne rouge"],
     ["93,68 m", "ABSENT", "Rampe U omise + 2 anomalies MNT"]])
p("",0,3)
p("Même à +28,55 m, le gabarit 14,00 m n’est pas respecté. Et la rampe de sortie — qui porte RS01–RS08 et RN01–RN07 "
  "— n’est pas représentée. Le profil ne peut donc pas servir de base à un dimensionnement.",True,9.5,RD,None,4)

# ==================== 6. ORIENTATION ====================
h("6. ORIENTATION MOA — LA SEULE VOIE TECHNIQUE")
p("Le PV du 01/12/2026 confirme qu’un ouvrage à appuis rapprochés est physiquement incompatible avec les 48 réseaux "
  "non déplaçables. Dans l’attente de S0 (substances : gabarit réel des convois, historique, délai de libération), "
  "le MOA privilégie :",False,9.5,None,None,3)
num("Option 0 — réorganisation des quais de dépose/reprise des bus côté S2, suppression de la traversée (seule solution qui élimine le risque à la source) ;")
num("Si S0 admet un ouvrage fixe à tirant d’air ≤ 7,00 m — examen d’un franchissement sans appui intermédiaire de la 2×2 voies, du TPC, du rail CHF et du faisceau Nord-Est.")
p("",0,3)
p("Une étude de faisabilité d’une passerelle haubanée à 3 appuis (C1–P1–C2, portée 37 + 75 m, axe décalé de +21 m, "
  "bord de semelle ≥ 6,37 m de tout réseau) a été produite et versée au dossier à titre de variante à instruire.",False,9.5,GR,None,3)
fig(FIG4,"Figure 3 — Variante haubanée 3 appuis (fantôme rouge de l’ancienne emprise ENCC superposée).")

# ==================== 7. CONCLUSION ====================
h("7. CONCLUSION — DÉCISION")
tab(["Élément", "État"],
    [["Calage sur le fond SONATRACH RIZ", "CORRECT (0,00 mm) — ancien fond 24/11 écarté (obsolète)"],
     ["Cotations internes du plan", "CORRECTES (38,771 / 25,004 / 12,662 / 8,313 / 6,000 m)"],
     ["Distances aux réseaux", "NON COTÉES — mesurées par le MOA : 11 coupures 0 m"],
     ["Implantation des 26 semelles", "INCONSTRUCTIBLE — avis défavorable"],
     ["Réserves R-01 à R-12 / PA-1 à PA-4", "MAINTENUES intégralement"],
     ["BPE", "REFUSÉ — aucune approbation tacite"]])
p("",0,4)
p("« Le dossier ne démontre pas, en l’état, la compatibilité entre le passage des convois exceptionnels, la faisabilité des "
  "levages récurrents, la protection des 48 réseaux actifs et le maintien d’un cheminement piéton sûr. Ces insuffisances "
  "justifient le refus de visa et la suspension de la solution démontable jusqu’à production des études correspondantes. "
  "Si aucune organisation sûre et vérifiable ne peut être établie, le concept devra être modifié ou écarté. »",True,9.5,RD,None,5)

p("ANNEXES : planche d’audit 1:1 26 semelles (Figure 4) · note de calage V2 · note cotations vs implantation · "
  "PV REJ-IMP-01 · lettre REJ-01 · avis V5.1 · maquettes Blender de audit.",False,8.5,GR,None,4)
fig(FIG3,"Figure 4 — Planche d’audit 1:1 : 26 semelles sur 55 calques SONATRACH RIZ.",Cm(15.5))

tab(["Établi par — Coordination Travaux", "Vu — Chef Département Travaux / DTEC", "Décision Directeur RIZ"],
    [["KHELIL S. Z.\nVisa : ______\nDate : ______", "Nom : ______\nVisa : ______\nDate : ______",
      "Visa & instructions :\n\nCachet & signature :\nDate : ______"]])

d.save(OUT)
print("RAPPORT FINAL GENERE:",OUT,os.path.getsize(OUT)//1024,"Ko")