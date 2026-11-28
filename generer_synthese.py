# -*- coding: utf-8 -*-
"""Synthèse — relecture critique des avis externes et position consolidée S2."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os
B=r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
O=os.path.join(B,"SYNTHESE_Relecture_Critique_Position_Consolidee.docx")
d=Document(); s=d.sections[0]
s.top_margin=Cm(1.3); s.bottom_margin=Cm(1.3); s.left_margin=Cm(1.5); s.right_margin=Cm(1.5)
st=d.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(9); st.paragraph_format.space_after=Pt(3)
OR=RGBColor(0xC0,0x50,0x10); RD=RGBColor(0xA0,0x10,0x10); GR=RGBColor(0x40,0x40,0x40)
def sh(c,h):
    e=OxmlElement("w:shd"); e.set(qn("w:fill"),h); c._tc.get_or_add_tcPr().append(e)
def p(t="",b=False,z=9,c=None,a=None,sp=3):
    q=d.add_paragraph(); q.paragraph_format.space_after=Pt(sp)
    if a: q.alignment=a
    r=q.add_run(t); r.bold=b; r.font.size=Pt(z)
    if c: r.font.color.rgb=c
    return q
def table(hdr,rows,widths):
    t=d.add_table(rows=1,cols=len(hdr)); t.style="Table Grid"; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,h in enumerate(hdr):
        c=t.rows[0].cells[i]; c.text=""; r=c.paragraphs[0].add_run(h); r.bold=True; r.font.size=Pt(7); r.font.color.rgb=RGBColor(255,255,255); sh(c,"C05010")
    for ri,row in enumerate(rows):
        cs=t.add_row().cells
        for i,v in enumerate(row):
            cs[i].text=""; r=cs[i].paragraphs[0].add_run(v); r.font.size=Pt(7)
            if ri%2: sh(cs[i],"FAFAFA")
            cs[i].width=widths[i]
    return t
p("SONATRACH — DRI ARZEW (RIZ) — DÉPARTEMENT TRAVAUX / HSE",True,9,OR,WD_ALIGN_PARAGRAPH.CENTER,0)
p("NOTE DE SYNTHÈSE — RELECTURE CRITIQUE DES AVIS EXTERNES ET POSITION CONSOLIDÉE",True,10,RD,WD_ALIGN_PARAGRAPH.CENTER,4)
table(["RÉF.","DATE","OBJET","STATUT"],[["RIZ/DT/S2-2026-SYN-02","28/11/2026","Passerelle S2 — distinction constat / hypothèse / démonstration","Document d’instruction — avant BPE"]],[Cm(3.8),Cm(2.8),Cm(7.2),Cm(3.7)])
p("",0,3)
p("1. PRINCIPE DE RELECTURE",True,9,OR,0)
p("Les deux avis externes ont été établis « sur pièces », sans DXF natif, profils altimétriques certifiés ni notes de calcul. "
  "Leur exigence méthodologique est **acceptée** : une alerte ne devient pas une preuve par l’addition des dangers. "
  "En revanche, depuis ces relectures, notre dossier s’est complété (MNT réel 2,5 m, réseaux confirmés à −1/−2 m, "
  "calculs de diffusion 2:1, géométrie V4). La position consolidée distingue donc trois niveaux : **constat établi**, "
  "**hypothèse à confirmer**, **conclusion démontrée**.",False,8.5,None,None,4)
p("2. TRAITEMENT DES RÉSERVES MÉTHODOLOGIQUES",True,9,OR,0)
table(["Point soulevé par les relectures","Statut retenu","Justification / pièce"],[
 ["« 0/6 zone sûre démontrée » ≠ « 0/6 impossible »","ACCEPTÉ — formulation corrigée","Le constat porte sur l’absence de justification, pas sur l’impossibilité définitive. Les 4 contrôles A-01 restent exigés."],
 ["EA = E0 + E chantier / EB = E0′ + E levage = schémas, pas calculs","ACCEPTÉ — formule conditionnelle","Réécrit : si la traversée au sol est maintenue sans séparation efficace, une exposition supplémentaire est créée. E0′ ≥ E0 n’est pas postulé."],
 ["« PMR exclus » prématuré","ACCEPTÉ — reformulé","Remplacé par « accessibilité non démontrée en l’état » (profils, paliers, ascenseur, panne à documenter)."],
 ["« 130 m développés » non établis (65,7 × 14,2 = emprise ?)","ACCEPTÉ — à recalculer","La longueur développée doit être mesurée sur axe (branches + retournement + paliers). Le chiffre 130 m n’est pas retenu comme acquis."],
 ["Tirant d’air = écart de cotes ne suffit pas","ACCEPTÉ — coupe cotée exigée","Sous-face réelle, épaisseur structurale, profil de chaussée et déformations au point le plus défavorable."],
 ["Capacité grue « 300–400 T » = classe nominale, pas capacité utile","ACCEPTÉ — abaque exigé","Masse réelle, centre de gravité, accessoires, configuration, portée, vent, sol. Rayon 26 m indicatif, non normatif."],
 ["Durées 24 mois / 7–12 j / 20 cycles = scénarios","ACCEPTÉ — non validées","Distinction : indisponibilité passerelle / fermeture voirie / présence grues / phases effectives de levage."],
 ["ALARP ne prouve pas les inégalités","ACCEPTÉ — recentré","Principe conservé : un bénéfice futur ne justifie pas un risque résiduel inacceptable ; comparaison cycle de vie requise."],
 ["Ligne HT indiquée « projetée » — statut à confirmer","ACCEPTÉ — confirmé à instruire","Tension 60 ou 220 kV et statut (existante/projetée) par GRTE avant cotation."],
],
 [Cm(5.5),Cm(3.6),Cm(7.4)])
p("",0,3)
p("3. CE QUE LES PIÈCES COMPLÉMENTAIRES ONT TRANCHÉ",True,9,OR,0)
for x in [
 "• **Profondeurs réelles** : les réseaux sont à −0,80/−1,30 m (BT, FO, 30 kV) et −1,20/−2,20 m (42\", RGG3, UDE, DRE). Le scénario « réseaux plus profonds » est écarté par le levé contradictoire et la reconnaissance 3D : les collisions planimétriques deviennent des conflits 3D pour 11 appuis sur 15.",
 "• ** diffusion 2:1** : à −1,0 m, plaque 2×2 m = 109–131 kPa sous 100–120 T/patin ; à −2,0 m = 61–74 kPa. Même à > −3,50 m, une semelle 3×3 m transmet encore 67–89 kPa et scelle l’accès aux réseaux (RGG3, UDE, 30 kV).",
 "• **Emprise des fouilles** : 4,5 × 4,5 m blindées autour de semelles 2,8–3,6 m → le terrassement mécanique est interdit sur 14/15 appuis (servitude 42\", PA-1).",
 "• **Géométrie V4** : la variante B corrigée (tablier +31,85 → +33,64 m à 3,8 %) donne des tirants d’air de 9,98 m (PT-02) et 6,03 m (PT-08), conformes — ce que l’esquisse ENCC ne donnait pas (4,40–4,80 m).",
]:
    p(x,False,8.5,None,None,2)
p("",0,2)
p("4. POSITION CONSOLIDÉE (FORMULATION ROBUSTE)",True,9,RD,0)
table(["Niveau","Formulation à retenir"],[
 ["Constat établi","Le tirant d’air de l’esquisse (4,40–4,80 m) est incompatible avec le convoi annoncé de 14 m, sous réserve de confirmation S0 du gabarit réel et du même référentiel."],
 ["Constat établi","11 appuis sur 15 présentent des intersections avec des réseaux actifs ; avec des profondeurs ≤ −2 m, ces intersections deviennent des conflits 3D ou des servitudes scellées."],
 ["Constat établi","Aucune des 6 zones de grutage n’est justifiée comme sûre (portance, abaques, diffusion sur réseaux, distances HT). Ce constat de maturité n’est pas une impossibilité définitive."],
 ("Hypothèse","Les 20 cycles, les 7–12 jours/cycle, les 24 mois et les 2 190 pics de relève restent des scénarios à rattacher à un planning, une méthode et des flux réels."),
 ("Démonstration requise","La continuité du cheminement piéton sûr pendant les travaux et chaque indisponibilité n’est pas démontrée. Si aucun cheminement hors zone d’exclusion n’est établi, le cycle ne doit pas être autorisé."),
 ("Conclusion","Le dossier ne démontre pas, en l’état, la compatibilité entre convois 14 m, levages récurrents, protection des réseaux et cheminement piéton sûr. Point d’arrêt maintenu jusqu’aux 5 dossiers exigés."),
],[Cm(3.2),Cm(13.3)])
p("",0,3)
p("5. CINQ DOSSIERS EXIGÉS AVANT TOUTE VALIDATION",True,9,OR,0)
p("1. Programme fonctionnel confirmé (convois, gabarits, fréquence, préavis, délai de libération, déviation) — S0. "
  "2. État réel du site (topo 3D certifiée, réseaux 3D + avis exploitants, géotechnique) — S1/S2. "
  "3. Géométrie et calcul de l’ouvrage (profils cotés, longueur développée, accessibilité, structure, états provisoires) — S6. "
  "4. Méthode de montage et de démontage récurrent (masses, abaques, portées, réactions, stockage, HT) — S5. "
  "5. Continuité de sécurité piétonne (travaux et cycles, de nuit et aux relèves, hors zone d’exclusion) — C1/C3.",False,8.5,None,None,4)
p("CONCLUSION PROPOSÉE POUR LE MOA",True,9,RD,0)
p("« Le dossier ne démontre pas, en l’état, la compatibilité entre le passage des convois exceptionnels, la faisabilité des levages "
  "récurrents, la protection des réseaux et le maintien d’un cheminement piéton sûr pendant les indisponibilités. Ces insuffisances "
  "justifient la suspension de la validation de la solution démontable jusqu’à production des études correspondantes. "
  "Si aucune organisation sûre et vérifiable ne peut être établie, le concept devra être modifié ou écarté. »",True,8.5,RD,None,4)
p("Cette formulation conserve la force de l’alerte tout en distinguant clairement risque identifié, hypothèse et conclusion démontrée. "
  "Elle ne prononce pas d’infaisabilité générale et ne valide pas anticipément la variante au sol (Option 0), qui doit elle aussi être démontrée.",False,8,GR,None,3)
p("Établi par (Coordination Travaux / HSE) : .................................................................",False,7,GR,None,1)
p("Visa Chef du Département Travaux : ................................................................................",False,7,GR,None,1)
d.save(O); print("SYNTHESE GENEREE:",O,os.path.getsize(O)//1024,"Ko")