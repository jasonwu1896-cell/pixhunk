"""Offline browser checks. Run with Python, Playwright and Chromium."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
import base64

root = Path(__file__).resolve().parents[1]
with sync_playwright() as api:
    browser = api.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
    page = browser.new_page(viewport={'width': 1220, 'height': 950})
    errors, network = [], []
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('request', lambda req: network.append(req.url) if req.url.startswith('http') else None)
    page.set_default_timeout(4000)
    page.goto((root / 'index.html').as_uri())
    get = page.locator
    assert get('#regions button').count() == 3
    get('#regions button').nth(1).click()
    assert get('#regions button').nth(1).get_attribute('aria-pressed') == 'true'
    get('#overlay').uncheck()
    get('#overlay').check()

    def png(points, width=64):
        raw = page.evaluate("""([pts,w])=>{
            const g=surface(w,64)
            g.fillStyle='white'
            g.fillRect(0,0,w,64)
            for(const [x,y,color] of pts){
              g.fillStyle=color
              g.fillRect(x,y,1,1)
            }
            return g.canvas.toDataURL().split(',')[1]
        }""", [points, width])
        return dict(name='private.png', mimeType='image/png', buffer=base64.b64decode(raw))

    def choose(slot, file):
        get('#'+slot).set_input_files(file)
        page.wait_for_function("() => !document.querySelector('#status').textContent.includes('Reading')")

    baseline = png([])
    repeat = png([[0, 0, 'red'], [22, 22, 'blue']])
    edit = png([[0, 0, 'black'], [63, 63, '#fafafa'], [62, 62, 'black']])
    choose('a', baseline)
    assert get('#results').is_hidden()
    choose('b', edit)
    assert get('#total').inner_text() == '3' and get('#both').inner_text() == '—'
    choose('c', repeat)
    assert get('#new').inner_text() == '2' and get('#both').inner_text() == '1'
    get('#copy').click()
    report = get('#report').input_value()
    assert '| 1 | Edit only | 62 | 62 | 2 | 2 | 2 |' in report and 'private' not in report
    with page.expect_download() as download:
        get('#save').click()
    assert download.value.path().read_bytes().startswith(b'\x89PNG')
    get('#threshold').press('Home')
    for _ in range(5):
        get('#threshold').press('ArrowRight')
    assert get('#total').inner_text() == '2'
    choose('b', baseline)
    assert get('#total').inner_text() == '0'
    choose('b', png([], 65))
    assert 'Sizes differ' in get('#status').inner_text() and get('#results').is_hidden()
    choose('b', dict(name='bad.png', mimeType='image/png', buffer=b'bad'))
    assert 'valid PNG' in get('#status').inner_text()
    choose('b', {**baseline, 'buffer': baseline['buffer'][:24]})
    assert 'Cannot decode' in get('#status').inner_text()
    choose('b', {**baseline, 'buffer': baseline['buffer'][:16]+(20000).to_bytes(4,'big')+baseline['buffer'][20:]})
    assert 'megapixels' in get('#status').inner_text()
    get('#clear').click()
    assert get('#results').is_hidden() and get('#c').input_value() == ''
    get('#demo').click()
    page.set_viewport_size({'width':375,'height':812})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not errors and not network, (errors, network)
    print('PASS Chromium', browser.version, 'example, files, overlap, bounds, Markdown, PNG, threshold, identical, errors, reset, mobile width, no HTTP')
    browser.close()
