"""Where a PDF page's links go, as 0-based page indexes.

PyMuPDF reports a plain "go to page" link differently between versions (some
give ``kind=LINK_GOTO`` with a 0-based int page, others ``kind=LINK_NAMED``
with a 1-based page *label* string for the same ``/Dest [page /Fit]``), so
read the destination from the link annotation itself."""
import re


def link_targets(doc, page):
    import fitz
    by_xref = {doc[i].xref: i for i in range(len(doc))}
    out = []
    for link in page.get_links():
        if link.get('kind') == fitz.LINK_GOTO and isinstance(link.get('page'), int) and link['page'] >= 0:
            out.append(link['page'])
            continue
        m = re.search(r'/Dest\s*\[\s*(\d+)\s+0\s+R', doc.xref_object(link['xref'])) if link.get('xref') else None
        out.append(by_xref.get(int(m.group(1))) if m else None)
    return out
