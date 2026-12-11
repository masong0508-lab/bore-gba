"""Exercise both offline installers in Chromium with real old and updated ROMs."""
import argparse
from hashlib import sha256
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from contextlib import ExitStack
import tempfile

from playwright.sync_api import sync_playwright


def digest(data):
    return sha256(data).hexdigest()

def open_offline(page, site):
    # Load the single HTML file locally, then disconnect before choosing any ROM.
    page.context.set_offline(False)
    page.goto(site)
    page.context.set_offline(True)


def check(page, site, source, selected, expected, dependency=None):
    open_offline(page, site)
    page.locator('#rom').set_input_files(str(source))
    page.locator('#options').wait_for(state='visible', timeout=12000)
    for number in range(4, 9):
        page.locator(f'#ep{number}').set_checked(number in selected, timeout=2000)
    if dependency:
        assert dependency in page.locator('#dependency').inner_text()
    with page.expect_download() as event:
        page.locator('#build').click()
    result = event.value
    assert not result.failure(), result.failure()
    assert digest(Path(result.path()).read_bytes()) == digest(expected), (source, selected)

def check_selection(page, site, original):
    open_offline(page, site)
    page.locator('#rom').set_input_files(str(original))
    page.locator('#options').wait_for(state='visible', timeout=12000)
    fighter = page.locator('#ep4')
    warehouse = page.locator('#ep5')
    assert warehouse.locator('..').locator('.name').text_content() == "Doin' BorverTime"
    guide = page.locator('details').filter(has=page.locator('summary', has_text="Doin' BorverTime"))
    guide.locator('summary').click()
    screenshot = guide.get_by_role('img', name="Doin' BorverTime selected on the Expansions shelf")
    assert screenshot.count() == 1, 'The EP5 guide must show the shelf selection'
    screenshot.evaluate("(image) => image.decode()")
    assert screenshot.evaluate("(image) => [image.naturalWidth,image.naturalHeight]") == [240,160]
    fighter.set_checked(False)
    warehouse.set_checked(True)
    assert 'Install EP4' in page.locator('#dependency').inner_text()
    fighter.set_checked(True)
    warehouse.set_checked(False)
    assert 'Install EP5' in page.locator('#dependency').inner_text()
    page.locator('#ep8').set_checked(True)
    page.get_by_role('button', name='Select EP4 + EP5').click()
    assert fighter.is_checked() and warehouse.is_checked() and page.locator('#ep8').is_checked()
    assert "Expansions" in page.locator('#dependency').inner_text()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('gba', 'old_packs', 'old_tram', 'new_packs', 'new_tram', 'pack_site', 'tram_site',
                 'overtime_packs', 'overtime_tram'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--browser', default='chromium')
    args = parser.parse_args()
    original = args.gba / 'bore-base.gba'
    old = args.old_tram.read_bytes()
    new = args.new_tram.read_bytes()
    end = 0x1b60000
    with sync_playwright() as playwright, tempfile.TemporaryDirectory() as temp, ExitStack() as servers:
        def serve(path):
            handler = partial(SimpleHTTPRequestHandler, directory=path.resolve().parent)
            server = servers.enter_context(ThreadingHTTPServer(('127.0.0.1', 0), handler))
            Thread(target=server.serve_forever, daemon=True).start()
            servers.callback(server.shutdown)
            return f'http://127.0.0.1:{server.server_port}/{path.name}'
        pack_url, tram_url = serve(args.pack_site), serve(args.tram_site)
        from shutil import which
        browser = playwright.chromium.launch(executable_path=which(args.browser), headless=True)
        page = browser.new_page(accept_downloads=True)
        packs = range(4, 9)
        for site in (pack_url, tram_url):
            check_selection(page, site, original)
        check(page, pack_url, args.old_packs, packs, args.new_packs.read_bytes())
        check(page, tram_url, args.old_tram, packs, new)
        check(page, tram_url, args.new_tram, packs, new)
        check(page, tram_url, args.old_tram, [], new[:0x1800000] + old[0x1800000:end] + new[end:])
        base = original.read_bytes()
        check(page, tram_url, original, [], new[:0x1800000] + base[0x1800000:end] + new[end:])
        # Install the shelf with no packs, and independently add each companion
        # to an empty December 9 base. Unselected bytes must match precisely.
        latest = args.new_packs.read_bytes()
        shelf = latest[:0x1800000] + base[0x1800000:]
        check(page, pack_url, original, [], shelf)
        path = Path(temp) / 'partial.gba'
        for pack,lo,hi in ((4,0x18e0000,0x19eb000),(5,0x19eb000,0x1a20000)):
            single = shelf[:lo] + latest[lo:hi] + shelf[hi:]
            check(page, pack_url, original, [pack], single)
            path.write_bytes(single)
            missing = 5 if pack == 4 else 4
            check(page, tram_url, path, [], new[:0x1800000] + single[0x1800000:end] + new[end:],
                  f'Install EP{missing}')
        check(page, pack_url, args.overtime_packs, packs, latest)
        check(page, tram_url, args.overtime_tram, packs, new)
        overtime = args.overtime_packs.read_bytes()
        check(page, pack_url, args.overtime_packs, [], latest[:0x1800000] + overtime[0x1800000:])
        # Only EP7 selected in a mixed installation, with EP4 absent.
        lo, hi = 0x1a20000, 0x1a60000
        mixed = old[:0x18e0000] + base[0x18e0000:0x19eb000] + old[0x19eb000:]
        path.write_bytes(mixed)
        check(page, tram_url, path, [7], new[:0x1800000] + mixed[0x1800000:lo]
              + new[lo:hi] + mixed[hi:end] + new[end:])
        for location in (0x100, 0x19eb008, end + 16):
            damaged = bytearray(old)
            damaged[location] ^= 1
            path.write_bytes(damaged)
            open_offline(page, tram_url)
            page.locator('#rom').set_input_files(str(path))
            page.locator('#status.bad').wait_for()
            assert page.locator('#build').is_disabled()
        browser.close()
    print('14 offline installer downloads matched expected bytes; both dependency selectors passed; 3 damaged inputs rejected.')


if __name__ == '__main__':
    main()
