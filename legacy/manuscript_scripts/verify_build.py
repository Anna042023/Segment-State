"""Check the regenerated manuscript, not a PDF overlay. Requires PyMuPDF."""
from pathlib import Path
import re,json,hashlib,subprocess
import fitz
ROOT=Path(__file__).resolve().parents[1]; PKG=ROOT.parent
freeze=json.loads((PKG/'qa/title_abstract_freeze.json').read_text()); result={}
def sha(x):return hashlib.sha256(x.encode()).hexdigest()
def display_blocks(text):
 pattern=r'\\begin\{(equation\*?|align\*?|gather\*?|multline\*?|displaymath)\}(.*?)\\end\{\1\}'
 return [re.sub(r'\s+','',body) for _,body in re.findall(pattern,text,re.S)]
for k in 'ABC':
 tex=next((ROOT/k).glob('*.tex'));t=tex.read_text();old=(PKG/'source_diff'/f'{k}_recovered_original.tex').read_text();p=tex.with_suffix('.pdf');d=fitz.open(p)
 title=re.search(r'\\title\{([^\n]+)\}',t).group(1);a=re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}',t,re.S).group(1)
 assert title==freeze[k]['title'] and a==freeze[k]['abstract'],(k,'front matter changed')
 assert display_blocks(t)==display_blocks(old),(k,'displayed formula changed')
 assert len(d)==13,(k,'page count')
 assert 'References' in d[12].get_text() and all('References' not in x.get_text() for x in d[:12]),(k,'reference boundary')
 assert not re.search(r'\\(?:vspace|looseness|enlargethispage|linespread)\b',t),(k,'manual text spacing found')
 log=tex.with_suffix('.log').read_text();assert 'Overfull' not in log and 'undefined' not in log,(k,'LaTeX warnings')
 fontcheck=subprocess.run(['pdffonts',str(p)],text=True,capture_output=True,check=True);assert not fontcheck.stderr,(k,fontcheck.stderr);fonts=fontcheck.stdout;assert not re.search(r'Type\s*3',fonts),(k,'Type 3 font')
 (PKG/'qa'/f'{k}_pdffonts.txt').write_text(fonts)
 txt='\n'.join(x.get_text() for x in d); fs=re.findall(r'Figure\s+(\d+):',txt);ts=re.findall(r'Table\s+(\d+):',txt)
 expected_fig={'A':11,'B':11,'C':9}[k];expected_tab={'A':10,'B':11,'C':15}[k]
 assert sorted(map(int,fs))==list(range(1,expected_fig+1)),(k,fs)
 assert sorted(map(int,ts))==list(range(1,expected_tab+1)),(k,ts)
 links=[l.get('uri','') for pg in d for l in pg.get_links() if 'anonymous.4open.science' in l.get('uri','')]
 assert links,(k,'anonymous link absent')
 bib_count=tex.with_suffix('.bbl').read_text().count('\\bibitem');assert bib_count=={'A':42,'B':40,'C':41}[k]
 result[k]={'pages':len(d),'reference_pages':[13],'title_sha256':sha(title),'abstract_sha256':sha(a),'title_abstract_exact':True,'display_math_exact':True,'display_math_blocks':len(display_blocks(t)),'figure_captions':len(fs),'table_captions':len(ts),'reference_entries':bib_count,'manual_vspace':0,'paragraph_looseness':0,'overfull':0,'undefined':0,'type3_fonts':0,'bytes':p.stat().st_size,'anonymous_links':sorted(set(links)),'pdf_author':d.metadata.get('author'),'abstract_heading_count':len(re.findall(r'\bAbstract\b',txt)),'class':re.search(r'Document Class: acmart (.*)',log).group(1)}
(PKG/'qa/final_verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
