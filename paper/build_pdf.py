"""Rebuild paper/corridor-depth.pdf from paper/paper-en.html using PyMuPDF.

This is a convenience for maintainers: it is NOT needed to reproduce the
mathematical verification. Requires PyMuPDF (`pip install pymupdf`).

Usage:  python3 paper/build_pdf.py
"""
import os
import re
import tempfile
import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "paper-en.html")
PDF = os.path.join(HERE, "corridor-depth.pdf")
TMP = os.path.join(tempfile.gettempdir(), "_corridor_depth_build.pdf")

TITLE = ("Exact extinction depths for two families in the "
         "radius-one limited permutation channel")
AUTHOR = ("Xinyi Zhou, School of Intelligent Software and Engineering, "
          "Nanjing University")


def main():
    with open(SRC, encoding="utf-8") as fh:
        html = fh.read()

    # pull the <style> block out for user_css, keep the body for flowable HTML
    style = ""
    m = re.search(r"<style>(.*?)</style>", html, re.S)
    if m:
        style = m.group(1)
    body = html
    if "<body>" in body:
        body = body.split("<body>", 1)[1].split("</body>", 1)[0]

    story = fitz.Story(html=body, user_css=style)
    writer = fitz.DocumentWriter(TMP)

    page = fitz.paper_rect("a4") if hasattr(fitz, "paper_rect") else fitz.Rect(0, 0, 595, 842)
    margin = 56
    where = fitz.Rect(page.x0 + margin, page.y0 + margin,
                      page.x1 - margin, page.y1 - margin)

    more = 1
    while more:
        device = writer.begin_page(page)
        more, _ = story.place(where)
        story.draw(device)
        writer.end_page()
    writer.close()

    doc = fitz.open(TMP)
    doc.set_metadata({
        "title": TITLE,
        "author": AUTHOR,
        "subject": "Extinction depths, limited permutation channel",
        "keywords": "block-concatenation codes; adjacent transpositions; extinction depth",
    })
    try:
        doc.subset_fonts()
    except Exception:
        pass
    doc.save(PDF, garbage=4, deflate=True)
    doc.close()
    try:
        os.remove(TMP)
    except OSError:
        pass
    print("wrote", PDF)


if __name__ == "__main__":
    main()
