from shutil import which
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from playwright.sync_api import sync_playwright
project = Path(__file__).resolve().parents[1]
fixtures = TemporaryDirectory()
root = Path(fixtures.name)
frames = []
for i in [2,10,11]:
    tile = Image.new("RGBA",(4,3))
    tile.putdata([(i,j*17,77,[0,1,128,255][j%4]) for j in range(12)])
    tile.save(root/f"{i}.png")
    frames.append(tile)
atlas = Image.new("RGBA",(12,10))
for tile,pos in zip(frames,[(1,1),(7,1),(1,6)]):
    atlas.paste(tile,pos)
atlas.save(root/"atlas.png")
with TemporaryDirectory() as tmp, sync_playwright() as pw:
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=project))
    Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path=which("chromium"))
    print(browser.version)
    for width in [320,390,1440]:
        p=browser.new_page(viewport=dict(width=width,height=820))
        errors=[]
        p.on('pageerror',lambda err:errors.append(str(err)))
        p.goto(f"http://127.0.0.1:{server.server_port}/index.html")
        p.context.set_offline(True)
        def pick(*names):
            with p.expect_file_chooser() as chooser:
                p.click('#pick')
            chooser.value.set_files([root/name for name in names])
            p.wait_for_selector('#pick:enabled')
        def download(expected):
            with p.expect_download(timeout=4000) as dl:
                p.click('#save')
            dest=Path(tmp)/dl.value.suggested_filename
            dl.value.save_as(dest)
            img=Image.open(dest)
            assert img.size==expected.size and img.tobytes()==expected.tobytes()
        def fits():
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        fits()
        p.fill('#cols','2')
        p.fill('#margin','1')
        pick('10.png','11.png','2.png')
        download(atlas)
        with p.expect_file_chooser() as chooser:
            p.click("#pick")
        chooser.value.set_files(dict(name="bad.png",mimeType="image/png",buffer=b"bad"))
        p.wait_for_selector("#pick:enabled")
        assert "有效 PNG" in p.inner_text("#status")
        pick('2.png','atlas.png')
        assert '不一致' in p.inner_text('#status')
        assert '12 × 10' in p.inner_text('#info')
        p.click('#apply')
        p.click('#cut')
        pick('atlas.png')
        p.fill('#cw','5')
        assert p.is_disabled('#save')
        p.fill('#cw','4')
        p.fill('#num','3')
        p.focus('#apply')
        p.keyboard.press('Enter')
        download(frames[2])
        fits()
        assert not errors,errors
        print(width,'OK')
        p.close()
    browser.close()
    server.shutdown()
fixtures.cleanup()
