"""Preserve a figure's geometry while converting labels to vector outlines.

This is used only for figure PDFs whose Matplotlib OTF/CFF embedding triggers
Poppler's font-type warning. Manuscript pages and native captions are not edited.
No font file is redistributed. Physical figure size is kept in PDF points.
"""
from pathlib import Path
import argparse,subprocess,tempfile
import fitz
from lxml import etree as ET

def outline_pdf(path: Path) -> None:
    path=Path(path)
    with fitz.open(path) as doc:
        if len(doc)!=1: raise ValueError('Expected a one-page figure: '+str(path))
        page=doc[0];w,h=page.rect.width,page.rect.height
        svg=ET.fromstring(page.get_svg_image(text_as_path=True).encode())
        svg.set('width',f'{w}pt');svg.set('height',f'{h}pt')
        raw=ET.tostring(svg)
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'figure.svg';out=Path(tmp)/'figure.pdf';src.write_bytes(raw)
        subprocess.run(['inkscape',str(src),'--export-type=pdf','--export-filename='+str(out)],check=True,capture_output=True)
        with fitz.open(out) as d:
            if abs(d[0].rect.width-w)>.02 or abs(d[0].rect.height-h)>.02:
                raise ValueError('Figure dimensions changed')
        path.write_bytes(out.read_bytes())
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('figures',nargs='+',type=Path)
    for f in parser.parse_args().figures: outline_pdf(f)
