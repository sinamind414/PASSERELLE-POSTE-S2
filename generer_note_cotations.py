# -*- coding: utf-8 -*-
"""Note — Pourquoi les cotes du plan sont correctes ET l'implantation fausse."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os
B=r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
OUT=os.path.join(B,"NOTE_COTATIONS_vs_IMPLANTATION.docx")
d=Document(); s=d.sections[0]
s.top_margin=Cm(1.6); s.bottom_margin=Cm(1.6); s.left_margin=Cm(1.9); s.right_margin=Cm(1.9)
st=d.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(10); st.paragraph_format.space_after=Pt(4)
OR=RGBColor(0xC0,0x50,0x10); RD=RGBColor(0xA0,0x10,0x10); GR=RGBColor(0x40,0x40,0x40)
def sh(c,h):
    e=OxmlElement("w:shd"); e.set(qn("w:fill"),h); c._tc.get_or_add_tcPr().append(e)
def p(t="",b=False,z=10,c=None,a=None,sp=4):
    q=d.add_paragraph(); q.paragraph_format.space_after=Pt(sp)
    if a: q.alignment=a
    r=q.add_run(t); r.bold=b; r.font.size=Pt(z)
    if c:r.font.color.rgb=c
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
            if ri%2:sh(cs[i],"FAFAFA")
    return t

p("SONATRACH — DRI ARZEW (RIZ) — DÉPARTEMENT TRAVAUX",True,9,OR,WD_ALIGN_PARAGRAPH.CENTER,0)
p("NOTE EXPLICATIVE — COTATIONS DU PLAN ENCC ET IMPLANTATION DES FONDATIONS",True,11,RD,WD_ALIGN_PARAGRAPH.CENTER,8)

p("LA QUESTION",True,11,OR,0)
p("« Pourquoi les distances inscrites sur le plan sont-elles correctes avec cotation, alors que l’implantation est fausse ? »",True,10,GR,None,8)

p("RÉPONSE EN UNE PHRASE",True,11,OR,0)
p("Les cotes mesurent le PLAN LUI-MÊME (géométrie interne de l’ouvrage). Elles ne mesurent PAS la distance aux réseaux. "
  "Un plan peut donc être parfaitement coté et correctement calé, tout en étant impossible à construire.",True,10,RD,None,8)

p("1. CE QUE LES COTATIONS MESURENT VRAIMENT",True,10,OR,0)
p("J’ai décodé les 51 entités DIMENSION du plan d’implantation. Leurs valeurs sont exactes :",False,10,None,None,3)
tab(["Cotation relevée", "Valeur calculée", "Nature"],
    [["*D152", "38,771 m", "Travée principale — conforme aux 38,77 m annoncés"],
     ["*D153", "25,004 m", "Galerie de départ — conforme aux 25,00 m"],
     ["*D157", "8,313 m", "Chaussée NE — conforme aux 8,31 m"],
     ["*D161", "12,662 m", "Chaussée SO — conforme aux 12,66 m"],
     ["*D173 à *D178", "6,000 m × 6", "Entraxes des semelles — conformes"],
     ["*D200", "5,500 m", "Longueur semelle filante — conforme"],
     ["*D199 / *D206", "1,500 m", "Largeur semelle / isolée — conforme"]])
p("",0,4)
p("Ces cotes décrivent la géométrie de l’ouvrage dessiné : longueurs de tablier, largeurs de chaussées, dimensions et entraxes "
  "des semelles. Elles sont **internes au projet** et correctes.",False,10,None,None,4)
p("Mais aucune d’elles ne dit : « cette semelle est à X mètre du gaz RGG3 » ou « celle-ci est à 0,00 m du 30 kV ». "
  "Les distances aux réseaux ne sont PAS cotées dans le plan ENCC — c’est précisément le manque relevé en RT-02.",True,10,RD,None,8)

p("2. POURQUOI LES CHIFFRES DES RAPPORTS SONT DIFFÉRENTS",True,10,OR,0)
p("Les distances de 0,00 m / 0,24 m / 0,62 m citées dans le PV et la lettre de rejet ne viennent pas des cotations du plan. "
  "Elles résultent d’une **mesure croisée** faite par le MOA :",False,10,None,None,3)
tab(["Étape", "Ce qui est fait", "Résultat"],
    [["1", "Superposer le plan ENCC au fond SONATRACH RIZ (calage 0,00 mm)", "Les deux plans coïncident parfaitement"],
     ["2", "Mesurer bord de semelle → paroi du réseau le plus proche", "11 semelles à 0,00 m, 6 à ≤ 1,00 m"],
     ["3", "Comparer à la règle site « 0 réseau déplaçable »", "Inconstructibilité"]])
p("",0,4)
p("Autrement dit : la cote « 6,00 m » du plan est juste — c’est bien l’entraxe entre deux semelles. Le problème est que "
  "ces semelles, bien espacées de 6 m, sont posées sur le 30 kV, le Ø900 et le TPC.",False,10,None,None,8)

p("3. ANALOGIE SIMPLE",True,10,OR,0)
p("C’est comme un plan de maison parfaitement coté — 4,20 m par 3,10 m, portes à 0,90 m — mais construit au milieu d’une "
  "conduite de gaz. Les cotes sont justes ; l’emplacement est faux. Corriger les cotes ne changerait rien : il faut déplacer "
  "la maison.",False,10,None,None,8)

p("4. CONSÉQUENCE POUR LA REVUE DU 11/12",True,10,OR,0)
p("Ne pas confondre :",False,10,None,None,3)
tab(["Ce qui est correct", "Ce qui est faux"],
    [["Les cotes internes (38,77 / 25,00 / 12,66 / 8,31 / 6,00 / 5,50 / 1,50 m)",
      "L’implantation : 11 semelles sur réseaux, T05 sur chaussée"],
     ["Le calage sur le fond RIZ (0,00 mm)", "L’absence de cotation des distances aux réseaux"],
     ["Le repère et la rotation (−26,30°)", "Les profondeurs Z non certifiées (33 calques à 0,000 m)"]])
p("",0,4)
p("Ce que l’ENCC doit produire : non pas de nouvelles cotes de semelles, mais un tableau des distances bord-de-fouille / "
  "parole-de-réseau, ouvrage par ouvrage, avec profondeurs certifiées et une implantation sans appui dans la 2×2 ni sur le "
  "faisceau Nord-Est.",True,10,RD,None,4)

d.save(OUT)
print("NOTE GENEREE:",OUT,os.path.getsize(OUT)//1024,"Ko")