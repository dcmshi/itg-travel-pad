"""Makes build-guide.pdf from BUILD.md with Chrome. Usage: guide_pdf.py [CHROME]   (needs the Markdown package)"""
import sys, os, re, pathlib, subprocess, tempfile
import markdown
root = pathlib.Path(__file__).resolve().parent.parent; chrome = sys.argv[1] if len(sys.argv) > 1 else r'C:\Program Files\Google\Chrome\Application\chrome.exe'
body = markdown.markdown((root/'BUILD.md').read_text('utf8'), extensions=['tables', 'toc', 'sane_lists'])
body = re.sub(r'(<h3[^>]*>Step .*?)(?=<h[23]|\Z)', r'<section>\1</section>', body, flags=re.S)       # keep each step on one page
css = """@page{size:Letter;margin:14mm 15mm}body{font:10.5pt/1.42 'Segoe UI',Arial,sans-serif;color:#1b1f23}h1{font-size:22pt;margin:0 0 4mm}h2{font-size:15pt;margin:7mm 0 2mm;border-bottom:1.5px solid #3b82d0;padding-bottom:1mm;break-after:avoid}
h3{font-size:12.5pt;margin:5mm 0 1.5mm;break-after:avoid}img{display:block;margin:2mm auto;max-width:100%;max-height:112mm;break-inside:avoid}img[src$='sources.png']{max-height:135mm}img[src$='wiring.svg']{height:88mm}section{break-inside:avoid}section:has(p:nth-of-type(2)>img) img{max-height:75mm}section:has(p:nth-of-type(2)>img) img[src$='wiring.svg']{height:74mm}p:has(+table){break-after:avoid}
table{border-collapse:collapse;width:100%;margin:2mm 0;break-inside:avoid;font-size:9.5pt}th,td{border:1px solid #c9ced4;padding:1.1mm 2mm;text-align:left;vertical-align:top}th{background:#eef3f9}blockquote{margin:2mm 0;padding:1.5mm 4mm;border-left:4px solid #e8590c;background:#fff5ef;break-inside:avoid}blockquote p{margin:0}
code{font:9pt Consolas,monospace;background:#f1f3f5;padding:0 1mm}ol,ul{margin:1.5mm 0;padding-left:6mm}li{margin:.6mm 0}a{color:#1864ab;text-decoration:none}p{margin:1.8mm 0}"""
page = root/'_guide.html'; page.write_text(f'<!doctype html><meta charset="utf8"><title>ITG travel pad build guide</title><style>{css}</style>{body}', 'utf8')
try:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        subprocess.run([chrome, '--headless=new', '--disable-gpu', f'--user-data-dir={t}', '--no-pdf-header-footer', f'--print-to-pdf={root/"build-guide.pdf"}', page.as_uri()], check=True, capture_output=True, timeout=90)
finally: page.unlink()
print('build-guide.pdf', round((root/'build-guide.pdf').stat().st_size/1e6, 1), 'MB')
