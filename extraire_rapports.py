# -*- coding: utf-8 -*-
"""Extrait le texte de tous les rapports du dossier S2."""
import os, re, zipfile, html

BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
EXTRA = r"C:\Users\zakaria\Downloads\DOSSIER PASERRELLE S2"
OUT = os.path.join(BASE, "_TOUS_RAPPORTS.txt")

def docx_text(p):
    try:
        import docx
        d = docx.Document(p)
        parts = [x.text for x in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts.append(" | ".join(c.text for c in row.cells))
        return "\n".join(parts)
    except Exception:
        with zipfile.ZipFile(p) as z:
            xml = z.read("word/document.xml").decode("utf-8", "replace")
        xml = re.sub(r"</w:p>", "\n", xml)
        xml = re.sub(r"<w:tab[^>]*/>", "\t", xml)
        txt = re.sub(r"<[^>]+>", "", xml)
        return html.unescape(txt)

def pdf_text(p):
    try:
        import fitz
        d = fitz.open(p)
        return "\n".join(page.get_text() for page in d)
    except Exception as e:
        return "[PDF ERREUR %s]" % e

files = []
for d in (BASE, EXTRA):
    for f in sorted(os.listdir(d)):
        if f.lower().endswith((".docx", ".pdf", ".md", ".txt")) and not f.startswith("_"):
            files.append(os.path.join(d, f))

chunks = []
for p in files:
    ext = os.path.splitext(p)[1].lower()
    if ext == ".docx": txt = docx_text(p)
    elif ext == ".pdf": txt = pdf_text(p)
    else: txt = open(p, encoding="utf-8", errors="replace").read()
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    head = "\n" + "="*90 + "\n### " + os.path.basename(p) + " (" + str(len(txt)) + " chars)\n" + "="*90 + "\n"
    chunks.append(head + txt[:60000])

open(OUT, "w", encoding="utf-8").write("\n".join(chunks))
print("Fichiers:", len(files))
for p in files:
    print("  -", os.path.basename(p))
print("Ecrit:", OUT, os.path.getsize(OUT)//1024, "Ko")