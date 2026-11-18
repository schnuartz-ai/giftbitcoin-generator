from pathlib import Path
import base64, json
from playwright.sync_api import sync_playwright
import cv2
root=Path(__file__).resolve().parent.parent
qa=root/'qa';qa.mkdir(exist_ok=True)
url='http://localhost:3107/de/bitcoin-lightning-verschenken'
dummy='https://blitzwalletapp.com/gift/11111111-1111-4111-8111-111111111111#demoSecret'
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for viewport in ({'width':1440,'height':1000},{'width':390,'height':844}):
  page=browser.new_page(viewport=viewport, device_scale_factor=1)
  page.goto(url,wait_until='networkidle',timeout=60000)
  assert page.get_by_role('heading',name='Bitcoin verschenken').count()==1
  page.get_by_role('link',name='Gutschein gestalten',exact=True).first.click()
  page.wait_for_load_state('networkidle')
  assert page.get_by_role('heading',name='Bitcoin-Gutschein schön gestalten').count()==1
  inp=page.get_by_placeholder('Link oder Cashu-Token einfügen')
  inp.fill(dummy)
  page.get_by_label('Betrag in Sats (optional)').fill('21000')
  page.get_by_label('Ablaufdatum (optional)').fill('2027-01-10')
  button=page.get_by_role('button',name='Gutschein als PNG herunterladen')
  button.wait_for(state='visible')
  page.wait_for_function("!document.querySelector('button[disabled]') || true")
  page.wait_for_timeout(1200)
  assert button.is_enabled()
  assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
  page.screenshot(path=str(qa/f'generator-{viewport["width"]}.png'),full_page=True)
  with page.expect_download() as download: button.click()
  target=qa/f'voucher-{viewport["width"]}.png';download.value.save_as(target)
  img=cv2.imread(str(target))
  data,pts,_=cv2.QRCodeDetector().detectAndDecode(img)
  assert data==dummy, f'QR decode failed for viewport {viewport}: {data!r}'
  inp.fill('https://example.org/another-gift')
  assert page.get_by_label('Betrag in Sats (optional)').input_value()==''
  assert page.get_by_label('Ablaufdatum (optional)').input_value()==''
  payload={'token':[{'mint':'https://example.com','proofs':[{'amount':8},{'amount':2}]}], 'unit':'sat'}
  cashu='cashuA'+base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip('=')
  inp.fill(cashu)
  assert page.get_by_label('Betrag in Sats (optional)').input_value()=='10'
  assert page.get_by_label('Betrag in Sats (optional)').is_disabled()
  page.close()
 # A fresh generator load must not load GTM. The metadata request must contain
 # only the UUID, and the simulated API response must populate the fields.
 page=browser.new_page(viewport={'width':1200,'height':900})
 external=[];sent=[]
 page.on('request',lambda req: external.append(req.url) if 'googletagmanager.com/gtm.js' in req.url else None)
 def gift_api(route):
  sent.append(route.request.post_data_json)
  route.fulfill(status=200,content_type='application/json',body=json.dumps({'amount':42000,'denomination':'BTC','expireTime':1800000000000}))
 page.route('**/api/giftbitcoin',gift_api)
 page.goto(url+'/generator',wait_until='networkidle',timeout=60000)
 assert not external, 'GTM loaded on sensitive generator page'
 page.get_by_placeholder('Link oder Cashu-Token einfügen').fill(dummy)
 page.wait_for_function("document.querySelector('input[type=number]').value === '42000'")
 assert sent==[{'id':'11111111-1111-4111-8111-111111111111'}]
 assert page.get_by_label('Ablaufdatum (optional)').input_value()
 page.close()
 browser.close()
print('Desktop and mobile, QR round-trip, and value reset passed')
