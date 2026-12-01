"""Generate a real two-page PDF without reportlab, parse and verify provenance."""
import unittest,tempfile,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from document_parser import parse
from knowledge_graph import Graph
from storage import Store

def make_pdf():
    objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R 5 0 R] /Count 2 >>']
    for content_id,content in [(4,b'BT /F1 12 Tf 40 700 Td (Complex numbers: modulus squared.) Tj ET'),(6,b'BT /F1 12 Tf 40 700 Td (Wavefunction: probability density.) Tj ET')]:
        objects.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 7 0 R >> >> /Contents {content_id} 0 R >>'.encode())
        objects.append(b'<< /Length '+str(len(content)).encode()+b' >>\nstream\n'+content+b'\nendstream')
    objects.append(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
    raw=b'%PDF-1.4\n';offsets=[0]
    for i,obj in enumerate(objects,1):offsets.append(len(raw));raw+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
    start=len(raw);raw+=b'xref\n0 8\n0000000000 65535 f \n'
    raw+=b''.join(f'{o:010} 00000 n \n'.encode() for o in offsets[1:])
    raw+=f'trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF'.encode();return raw

class PDFTests(unittest.TestCase):
    def test_pdf_pages_to_persistent_graph(self):
        try: import pypdf
        except ImportError:self.skipTest('Optional pypdf not installed')
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'教学 source.pdf';raw=make_pdf();path.write_bytes(raw);doc=parse(path)
            self.assertEqual(doc['sha256'],hashlib.sha256(raw).hexdigest());self.assertEqual([c['page'] for c in doc['chunks']],[1,2])
            self.assertIn('Complex',doc['chunks'][0]['text']);self.assertIn('Wavefunction',doc['chunks'][1]['text'])
            # Semantic graph fixture intentionally authored, not claimed automatic semantic extraction.
            graph={'title':'PDF fixture','nodes':[dict(id='wave',name='Wavefunction',description='Probability',prerequisites=[],objectives=['Identify density'],sources=[dict(path=doc['source'],page=2,kind='pdf',sha256=doc['sha256'])],difficulty=2,importance=4,minutes=5)]}
            s=Store(Path(d)/'db');s.put_graph('pdf',graph);s.close();s=Store(Path(d)/'db')
            try:self.assertEqual(s.snapshot('reader','pdf')['nodes'][0]['sources'][0]['page'],2)
            finally:s.close()
