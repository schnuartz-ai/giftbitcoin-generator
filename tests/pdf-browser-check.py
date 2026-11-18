from pathlib import Path
import base64, json, tempfile, re
import cv2, fitz
from playwright.sync_api import sync_playwright
out=Path(__file__).resolve().parent.parent/'qa';out.mkdir(exist_ok=True)
urls=[f'https://blitzwalletapp.com/gift/11111111-1111-4111-8111-11111111111{i}#testSecret{i}' for i in range(1,4)]
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 page=browser.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
 requests=[]
 def respond(route):
  data=route.request.post_data_json;requests.append(data)
  i=int(data['id'][-1]);route.fulfill(status=200,content_type='application/json',body=json.dumps({'amount':i*1000,'denomination':'BTC','expireTime':1800000000000+i*86400000}))
 page.route('**/api/giftbitcoin',respond)
 page.goto('http://localhost:3109/de/bitcoin-lightning-verschenken/generator',wait_until='networkidle',timeout=90000)
 page.get_by_role('button',name='Alle ablehnen').click(timeout=5000)
 field=page.get_by_placeholder('Einen Link oder Token pro Zeile einfügen')
 field.fill(urls[0]);page.get_by_text('1.000 Sats',exact=False).wait_for(timeout=30000)
 button=page.get_by_role('button',name='Druck-PDF herunterladen');button.wait_for(state='visible');page.wait_for_function("!Array.from(document.querySelectorAll('button')).find(b=>b.textContent.includes('Druck-PDF herunterladen')).disabled")
 with page.expect_download(timeout=60000) as dl: button.click()
 single=out/'single.pdf';dl.value.save_as(single)
 doc=fitz.open(single);assert len(doc)==1;assert abs(doc[0].rect.width-595.28)<1 and abs(doc[0].rect.height-841.89)<1
 pix=doc[0].get_pixmap(matrix=fitz.Matrix(3,3));pix.save(str(out/'pdf-single.png'))
 img=cv2.imread(str(out/'pdf-single.png'));value,_,_=cv2.QRCodeDetector().detectAndDecode(img);assert value==urls[0],('single QR',value)
 doc.close()
 field.fill('\n'.join(urls));page.get_by_text('3.000 Sats',exact=False).wait_for(timeout=30000)
 page.get_by_label('Gutschein in der Vorschau').select_option('2')
 page.wait_for_function("!Array.from(document.querySelectorAll('button')).find(b=>b.textContent.includes('Druck-PDF herunterladen')).disabled")
 with page.expect_download(timeout=60000) as dl: button.click()
 multi=out/'batch.pdf';dl.value.save_as(multi)
 doc=fitz.open(multi);assert len(doc)==2
 for i in range(2):
  pix=doc[i].get_pixmap(matrix=fitz.Matrix(3,3));pix.save(str(out/f'pdf-page-{i+1}.png'))
  img=cv2.imread(str(out/f'pdf-page-{i+1}.png'))
  if i==0:
   top=img[:img.shape[0]//2,:];bottom=img[img.shape[0]//2:,:]
   for image, expected in [(top,urls[0]),(bottom,urls[1])]:
    value,_,_=cv2.QRCodeDetector().detectAndDecode(image);assert value==expected,('batch QR',value,expected)
  else:
   top=img[:img.shape[0]//2,:];value,_,_=cv2.QRCodeDetector().detectAndDecode(top);assert value==urls[2],('batch page 2',value)
 doc.close()
 field.fill(urls[0]+'\n'+urls[0]);assert page.get_by_text('Derselbe Link steht mehrfach',exact=False).count()==1;assert button.is_disabled()
 assert all(list(x)==['id'] for x in requests)
 field.fill('https://example.com/test-gift')
 print_button=page.get_by_role('button',name='PDF öffnen und drucken')
 page.wait_for_function("!Array.from(document.querySelectorAll('button')).find(b=>b.textContent.includes('PDF öffnen und drucken')).disabled")
 page.evaluate("""() => { window.__printBlob=null; const create=URL.createObjectURL.bind(URL); URL.createObjectURL=(blob)=>{window.__printBlob=blob;return create(blob)}; window.open=()=>({document:{write:()=>{}},location:{set href(value){window.__printUrl=value;}},close:()=>{}}); }""")
 print_button.click();page.wait_for_function('window.__printUrl && window.__printBlob',timeout=60000)
 pdfbytes=page.evaluate("""async () => Array.from(new Uint8Array(await window.__printBlob.arrayBuffer()))""")
 printdoc=fitz.open(stream=bytes(pdfbytes),filetype='pdf');assert len(printdoc)==1;assert printdoc.xref_get_key(printdoc.pdf_catalog(),'OpenAction')[0]!='null';printdoc.close()
 print('single and batch A4 PDFs, distinct QR decoding, duplicate rejection, private lookup passed',flush=True)
 page.close()
 mobile=browser.new_page(viewport={'width':390,'height':844});mobile.goto('http://localhost:3109/de/bitcoin-lightning-verschenken/generator',wait_until='networkidle',timeout=60000);assert not mobile.evaluate('document.documentElement.scrollWidth>innerWidth');print('mobile layout passed',flush=True);mobile.close();browser.close()
