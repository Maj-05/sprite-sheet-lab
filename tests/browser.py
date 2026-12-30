import json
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
    tile.save(root/f"花 {i}.png")
    frames.append(tile)
atlas = Image.new("RGBA",(12,10))
for tile,pos in zip(frames,[(1,1),(7,1),(1,6)]):
    atlas.paste(tile,pos)
atlas.save(root/"图 集.png")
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
        def mapping(name,count):
            with p.expect_download(timeout=4000) as dl:
                p.click('#json')
            assert dl.value.suggested_filename=='spritesheet.json'
            data=json.loads(dl.value.path().read_text(encoding='utf8'))
            assert data['atlas']==dict(name=name,width=12,height=10)
            assert data['grid']==dict(columns=2,rows=2,margin=1,gap=2)
            assert len(data['frames'])==data['frameCount']==count
            for i,f in enumerate(data['frames']):
                x,y,w,h=[f[k] for k in ('x','y','width','height')]
                assert f['sourceSize']==dict(width=4,height=3)
                assert 0<=x<=12-w and 0<=y<=10-h
                assert (x,y)==[(1,1),(7,1),(1,6),(7,6)][i]
                if i<3:
                    assert atlas.crop((x,y,x+w,y+h)).tobytes()==frames[i].tobytes()
            return [f['name'] for f in data['frames']]
        def fits():
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        fits()
        p.fill('#cols','2')
        p.fill('#margin','1')
        pick('花 10.png','花 11.png','花 2.png')
        names=['花 2.png','花 10.png','花 11.png']
        assert mapping('spritesheet.png',3)==names
        download(atlas)
        with p.expect_file_chooser() as chooser:
            p.click("#pick")
        chooser.value.set_files(dict(name="bad.png",mimeType="image/png",buffer=b"bad"))
        p.wait_for_selector("#pick:enabled")
        assert "有效 PNG" in p.inner_text("#status")
        pick('花 2.png','图 集.png')
        assert '不一致' in p.inner_text('#status')
        assert '12 × 10' in p.inner_text('#info')
        p.click('#apply')
        p.click('#cut')
        assert mapping('spritesheet.png',3)==names
        pick('图 集.png')
        assert mapping('图 集.png',4)[-1]=='frame-4.png'
        p.fill('#count','5')
        p.click('#json')
        assert p.inner_text('#mapError')
        p.fill('#count','3')
        assert mapping('图 集.png',3)[-1]=='frame-3.png'
        p.fill('#cw','5')
        assert p.is_disabled('#save') and p.is_disabled('#json')
        p.fill('#cw','4')
        p.fill('#num','3')
        p.focus('#apply')
        p.keyboard.press('Enter')
        download(frames[2])
        tile=Image.new('RGBA',(4,3))
        tile.putpixel((1,1),(11,22,33,1))
        tile.putpixel((3,2),(91,92,93,255))
        sheet=Image.new('RGBA',(12,10))
        sheet.paste(tile,(1,6))
        sheet.save(root/'trim.png')
        pick('trim.png')
        p.fill('#num','3')
        download(tile)
        p.check('#trim')
        with p.expect_download() as meta:
            p.click('#json')
        entries=json.loads(meta.value.path().read_text())['frames']
        t=entries[2]['trim']
        assert t==dict(x=1,y=1,width=3,height=2,empty=False)
        assert entries[2]['sourceSize']==dict(width=4,height=3)
        assert entries[3]['trim']==dict(x=0,y=0,width=1,height=1,empty=True)
        with p.expect_download() as cropped:
            p.click('#save')
        piece=Image.open(cropped.value.path())
        assert piece.size==(3,2)
        restored=Image.new('RGBA',tile.size)
        restored.paste(piece,(t['x'],t['y']))
        assert restored.tobytes()==tile.tobytes()
        p.fill('#num','4')
        download(Image.new('RGBA',(1,1)))
        p.uncheck('#trim')
        download(Image.new('RGBA',(4,3)))
        fits()
        assert not errors,errors
        print(width,'OK')
        p.close()
    browser.close()
    server.shutdown()
fixtures.cleanup()
