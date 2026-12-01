# -*- coding: utf-8 -*-
"""Rapport technique RT-S2-01 — style rapport 1 + rendus Blender pro."""
import docx, os
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

B = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
OUT = os.path.join(B, "RAPPORT_TECHNIQUE_RT-S2-01_IMPLANTATION_01-12-2026_ILLUSTRE.docx")
IMG1 = os.path.join(B, "rendu_final_ENCC", "vue_globale_v2.png")
IMG2 = os.path.join(B, "rendu_RIZ_V53", "coupe_longitudinale_P1_P6.png")
IMG3 = os.path.join(B, "rendu_haubanee", "vue_globale.png")

d = docx.Document()
s = d.sections[0]
s.top_margin = Cm(1.6); s.bottom_margin = Cm(1.6); s.left_margin = Cm(1.9); s.right_margin = Cm(1.9)
st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10)
st.paragraph_format.space_after = Pt(4); st.paragraph_format.line_spacing = 1.08

OR = RGBColor(0xC0, 0x50, 0x10); RD = RGBColor(0xA0, 0x10, 0x10); GR = RGBColor(0x40, 0x40, 0x40)

def shade(c, h):
    e = OxmlElement("w:shd"); e.set(qn("w:fill"), h); c._tc.get_or_add_tcPr().append(e)

def p(t="", b=False, z=10, c=None, a=None, sp=4, italic=False):
    q = d.add_paragraph(); q.paragraph_format.space_after = Pt(sp)
    if a: q.alignment = a
    r = q.add_run(t); r.bold = b; r.italic = italic; r.font.size = Pt(z)
    if c: r.font.color.rgb = c
    return q

def h(t, z=12):
    q = d.add_paragraph(); q.paragraph_format.space_before = Pt(8); q.paragraph_format.space_after = Pt(3)
    r = q.add_run(t); r.bold = True; r.font.size = Pt(z); r.font.color.rgb = OR
    return q

def bullet(t, z=10):
    q = d.add_paragraph(style="List Bullet"); q.paragraph_format.space_after = Pt(2)
    r = q.add_run(t); r.font.size = Pt(z)
    return q

def numbered(t, z=10):
    q = d.add_paragraph(style="List Number"); q.paragraph_format.space_after = Pt(2)
    r = q.add_run(t); r.font.size = Pt(z)
    return q

def figure(path, caption, width=Cm(16.5)):
    if not os.path.exists(path): return
    d.add_picture(path, width=width)
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    q = d.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
    q.paragraph_format.space_after = Pt(6)
    r = q.add_run(caption); r.italic = True; r.font.size = Pt(8); r.font.color.rgb = GR

def table(hdr, rows, widths=None):
    t = d.add_table(rows=1, cols=len(hdr)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hh in enumerate(hdr):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(hh)
        r.bold = True; r.font.size = Pt(8.5); r.font.color.rgb = RGBColor(255, 255, 255); shade(c, "C05010")
    for ri, row in enumerate(rows):
        cs = t.add_row().cells
        for i, v in enumerate(row):
            cs[i].text = ""; r = cs[i].paragraphs[0].add_run(v); r.font.size = Pt(8.5)
            if ri % 2: shade(cs[i], "FAFAFA")
    return t

# ============================ EN-TÊTE ============================
p("SONATRACH — ACTIVITÉ LIQUÉFACTION & SÉPARATION", True, 9, OR, WD_ALIGN_PARAGRAPH.CENTER, 0)
p("Direction Régionale Zone Industrielle d’Arzew (RIZ) — Département Travaux", True, 8.5, GR, WD_ALIGN_PARAGRAPH.CENTER, 6)
p("RAPPORT TECHNIQUE N° RT-S2-01", True, 15, RD, WD_ALIGN_PARAGRAPH.CENTER, 2)
p("Passerelle piétonne du Poste S2 — Implantation des fondations", True, 11, GR, WD_ALIGN_PARAGRAPH.CENTER, 2)
p("Constat : implantation non réalisable en l’état des contraintes du site — implantation à revoir",
  True, 9.5, RD, WD_ALIGN_PARAGRAPH.CENTER, 8)

table(["Date", "Établi par", "Visa", "Documents examinés"],
      [["01/12/2026", "Coordination Travaux — KHELIL S. Z.", "Chef du Département Travaux / DTEC",
        "Plan d’implantation (26 semelles) et profil en long, Ind. A"]],
      )
p("", 0, 4)

# ============================ 1. CONSTAT ============================
h("1. CONSTAT")
p("L’implantation remise le 01/12/2026, fondée sur 26 semelles, n’est pas réalisable en l’état : "
  "11 semelles sur 26 coupent directement un ouvrage tracé au plan, 6 autres ouvrent une fouille en collision "
  "avec un ouvrage, et une semelle est implantée dans une chaussée circulée.")
p("Ce constat est le second du même type : l’implantation précédente, à 15 appuis, présentait déjà 11 appuis en conflit "
  "et aucune zone de grutage utilisable. Le passage de 15 à 26 appuis n’a supprimé aucune interférence : il les a déplacées, "
  "des conduites d’hydrocarbures vers les conduites d’eau de grand diamètre, et il a découpé la grande travée de franchissement "
  "en neuf travées de 7,50 à 12,19 m.")
p("L’implantation doit être revue.", True, 10, RD)
figure(IMG1, "Figure 1 — Maquette d’audit 1:1 des 26 semelles ENCC sur le fond géoréférencé RIZ (48 réseaux) : "
            "rouge = coupure 0,00 m, orange = fouille ≤ 1 m, magenta = T05 sur chaussée, jaune = servitude, vert = libre.")

# ============================ 2. RÉSERVES ============================
h("2. RÉSERVES TECHNIQUES")
p("RT-1 — Interférences frontales : 11 semelles sur 26 coupent un ouvrage (distance 0,00 m)", True, 10, RD)
p("Aucune de ces onze semelles n’est constructible : l’ouvrage est dans l’emprise de la semelle elle-même.")
table(["Semelles", "Ouvrage coupé"],
      [["T06", "Les deux feeders d’éclairage du terre-plein central (0,00 m)"],
       ["RS01 à RS08 (8 semelles)", "Liaison 30 kV (0,00 m sur les huit)"],
       ["RN06, RN07", "Conduite d’eau Ø 900 (0,00 m sur les deux)"]])

p("RT-2 — Fouilles en collision : 6 semelles à moins de 1,00 m d’un ouvrage", True, 10, RD)
p("L’enveloppe de fouille (4,50 × 4,50 m en plan, profondeur 1,90 à 2,20 m) recoupe ces ouvrages quelle que soit leur "
  "profondeur réelle, celle-ci étant comprise dans la plage d’enfouissement usuelle. L’incertitude altimétrique (RT-5) ne peut "
  "donc qu’aggraver ces conflits, jamais les supprimer.")
table(["Semelle", "Ouvrages mesurés (bord de semelle)"],
      [["T07", "Deux liaisons 30 kV actives à 0,24 m et 0,29 m ; 13 ouvrages à moins de 2,50 m"],
       ["T09", "Liaison 30 kV à 0,21 m ; conduite d’eau Ø 900 à 0,60 m"],
       ["T08", "Conduite de gaz à 0,62 m ; conduite d’eau 20″ à 0,92 m"],
       ["RS01–RS08", "Conduite d’eau 20″ à 0,32–0,53 m ; conduite d’eau 30″ à 1,28–1,49 m"],
       ["RN05 / RN04", "Conduite d’eau Ø 900 à 0,30 m / 0,88 m"],
       ["DT01", "Conduite d’eau 20″ à 0,60 m"]])
figure(IMG2, "Figure 2 — Coupe longitudinale suivant l’axe des poteaux : tablier, semelles et faisceau des réseaux RIZ "
            "à découvert sous l’ouvrage (42″ Brut, 30 kV, fibre, eau).")

p("RT-3 — Semelle implantée dans une chaussée circulée", True, 10, RD)
p("T05 (abscisse + 41,0 m) est posée dans l’emprise circulée de la chaussée Sud-Ouest de la 2×2 voies : bordure de chaussée "
  "à 39,4 m, terre-plein central à 51,6 m. Exposition directe au choc de poids lourds, sans protection possible sans réduction "
  "de voie ni déviation de circulation.")

p("RT-4 — Servitudes et ouvrages à risque majeur non respectés", True, 10, RD)
bullet("T01 à 3,87 m et T02 à 3,47 m du pipe 42″ d’hydrocarbures — servitude de 5 m non respectée ;")
bullet("T03 à 2,32 m et T04 à 2,63 m de la voie ferrée ;")
bullet("DT02 à 2,00 m de la ligne haute tension aérienne ;")
bullet("T02 sur un talus à 20,2 %.")

p("RT-5 — Profondeurs des ouvrages non établies", True, 10, RD)
p("Aucun des 55 calques ne porte une profondeur d’enfouissement exploitable :")
bullet("36 calques à Z = 0,000 m sur l’ensemble de leurs sommets, dont 30 parmi les 48 ouvrages situés dans l’emprise ;")
bullet("les autres calques portent des cotes de l’ordre du terrain naturel (20,3 à 27,8 m) ou aberrantes — au moins 4, "
       "dont une à + 2 524,29 m ;")
bullet("aucun réseau n’est représenté en coupe verticale.")
p("Toute conception de fondation, de blindage de fouille ou de zone d’appui de grue est, à ce stade, sans base altimétrique.")

p("RT-6 — Profil en long incomplet", True, 10, RD)
p("La ligne rouge s’arrête brutalement à l’abscisse 82,86 m. La rampe de sortie en U — environ 103 m développés pour descendre "
  "de 6,10 m — est absente du profil, alors qu’elle porte les semelles RS01 à RS08 et RN01 à RN07. Deux cercles "
  "« MNT erreurs – points doubles » subsistent dans le modèle de terrain, non purgés.")

p("RT-7 — Pentes incompatibles avec un cheminement piéton accessible", True, 10, RD)
p("Pente moyenne de 6,3 % hors paliers, et 7,5 à 8,5 % réels avec paliers sur la rampe, pour une limite usuelle de 4 à 5 % "
  "sur un cheminement piéton accessible de plain-pied.")

p("RT-8 — Zone de connexion au Poste S2 non traitée", True, 10, RD)
p("Cinq ouvrages sont implantés à abscisse négative, c’est-à-dire dans la zone de raccordement au poste :")
table(["Ouvrage", "Abscisse"],
      [["Alimentation en eau du Poste S2", "−10,8 m"], ["Liaison 30 kV", "−1,3 m"],
       ["Câble d’éclairage", "−12,8 m"], ["Éclairage périmétrique", "−12,8 m"],
       ["Mise à la terre du poste", "−10,5 m"]])
p("Le raccordement, le sas et les aménagements d’attente côté poste doivent être superposés à ces cinq ouvrages. Toute fouille "
  "à proximité du réseau de terre engage la continuité de la prise de terre et les potentiels de pas et de toucher.")

p("RT-9 — Statut de trois ouvrages non attesté", True, 10, RD)
bullet("la liaison 30 kV dite « hors service », coupée par huit semelles, est un statut déclaré au plan, non attesté : "
       "aucune consignation, aucun programme de dépose, aucun accord du propriétaire. Une fondation pérenne sur cet ouvrage est "
       "inacceptable quel que soit son statut (accès de dépose, remise en service possible) ;")
bullet("la ligne haute tension est déclarée « projetée » : son tracé et son fuseau restent à confirmer par l’exploitant ;")
bullet("un câble figure au plan sous la mention « non identifié » : ni nature, ni tension, ni propriétaire. Il doit être "
       "identifié avant tout travaux.")

p("RT-10 — Qualité géométrique du livrable", True, 10, RD)
p("361 entités de longueur nulle, deux poteaux dupliqués à l’identique, cartouche erroné. Le livrable n’a pas fait l’objet "
  "d’un contrôle interne avant remise.")

# ============================ 3. CONTRAINTES ============================
h("3. CONTRAINTES DU SITE — NON DISPONIBLES")
numbered("55 calques d’ouvrages au plan géoréférencé, dont 48 ont au moins un tronçon dans l’emprise des travaux "
         "(poste S2, traversée 2×2, rampe) et 7 en périphérie immédiate.")
numbered("Tous les ouvrages à enjeu majeur sont dans l’emprise : hydrocarbures et gaz 3/3, eau et anti-incendie 8/8, "
         "liaisons 30 kV 6/6, ligne haute tension 1/1, assainissement 1/1. Les 7 ouvrages périphériques sont des liaisons "
         "télécom et un câble non identifié.")
numbered("Concentration en rive Nord-Est : 10 liaisons télécom empilées entre + 63,4 et + 64,5 m ; deux liaisons 30 kV à "
         "+ 62,7 m ; trois conduites d’eau entre + 75,0 et + 76,8 m ; conduite Ø 900 à + 88,5 m. Cette nappe interdit tout "
         "appui intermédiaire dans ce secteur.")
numbered("Traversée : chaussée 2×2 voies circulée (bordure à 39,4 m, terre-plein central à 51,6 m), voie ferrée, talus Sud à 20,2 %.")
numbered("Le réseau anti-incendie est à + 101,2 m, dans la zone de la rampe : son intégrité et son accès doivent rester libres en permanence.")
numbered("Les ouvrages d’hydrocarbures et de gaz ne peuvent être ni déplacés ni modifiés. Pour les autres ouvrages, aucun accord "
         "de déplacement n’est obtenu à ce jour : ils doivent être considérés comme non déplaçables tant que cet accord n’existe pas.")
numbered("Les profondeurs ne sont pas connues (RT-5) : la marge de conception est nulle tant que la détection et les reconnaissances "
         "de terrain ne sont pas réalisées.")

# ============================ 4. CONCLUSION ============================
h("4. CONCLUSION — IMPLANTATION À REVOIR")
p("À ce jour, aucune des deux implantations examinées (15 appuis, puis 26 semelles) n’évite les ouvrages du corridor. "
  "La preuve d’une implantation réalisable reste à établir. Une nouvelle implantation ne pourra être examinée que si elle "
  "satisfait toutes les conditions techniques suivantes :")
numbered("Aucun appui, aucune fouille, aucune zone d’appui de grue, aucune piste de chantier dans l’emprise des 48 ouvrages — "
         "avec publication, ouvrage par ouvrage, de la distance minimale à l’emprise réelle des travaux.")
numbered("Franchissement sans appui intermédiaire de la 2×2 voies, du terre-plein central, de la voie ferrée et du faisceau "
         "Nord-Est, compte tenu des concentrations mesurées au §3.")
numbered("Profondeurs certifiées par détection et reconnaissances de terrain avant tout dimensionnement de fondation ; "
         "représentation des réseaux en coupe verticale.")
numbered("Profil en long complet, purgé des erreurs du modèle de terrain, incluant la totalité du cheminement et la rampe de "
         "sortie, avec pentes et paliers compatibles avec un cheminement piéton accessible.")
numbered("Statut attesté des ouvrages déclarés hors service ou projetés, et identification du câble non identifié.")
numbered("Deux implantations comparées — avec et sans appuis intermédiaires — superposées à l’échelle 1:1 sur le fond "
         "géoréférencé, avec le tableau des distances.")
numbered("Emprise de chantier tracée : zones de grutage avec diffusion des charges d’appui, circulation des piétons et des bus "
         "pendant les travaux, accès permanent au réseau anti-incendie.")
p("Jusqu’à la satisfaction de ces sept conditions, aucune fouille, aucun terrassement et aucun positionnement d’appui ne "
  "peuvent être engagés sur le site.", True, 10, RD)

# ============================ SIGNATURES ============================
p("", 0, 6)
table(["Établi par — Coordination Travaux", "Vu — Chef du Département Travaux / DTEC"],
      [["Nom : KHELIL S. Z.\n\nSignature :\n\nDate :", "Nom :\n\nVisa :\n\nDate :"]])

d.save(OUT)
print("RAPPORT GENERE:", OUT, os.path.getsize(OUT)//1024, "Ko")