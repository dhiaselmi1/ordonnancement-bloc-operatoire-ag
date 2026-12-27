import os
import win32com.client as win32

dossier = os.path.abspath(os.path.dirname(__file__))
docx_path = os.path.join(dossier, "rapport.docx")
pdf_path = os.path.join(dossier, "rapport.pdf")

word = win32.gencache.EnsureDispatch("Word.Application")
word.Visible = False
try:
    doc = word.Documents.Open(docx_path)
    # Mettre a jour les champs (table des matieres) avant export
    doc.Fields.Update()
    doc.SaveAs(pdf_path, FileFormat=17)  # wdFormatPDF
    doc.Close(False)
finally:
    word.Quit()

print("PDF genere :", pdf_path)
