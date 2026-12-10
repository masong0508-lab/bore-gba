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


def check(page, site, source, selected, expected):
    page.goto(site)
    page.locator('#rom').set_input_files(str(source))
    page.locator('#options').wait_for(state='visible', timeout=12000)
    for number in range(4, 9):
        page.locator(f'#ep{number}').set_checked(number in selected, timeout=2000)
    with page.expect_download() as event:
        page.locator('#build').click()
    result = event.value
    assert not result.failure(), result.failure()
    assert digest(Path(result.path()).read_bytes()) == digest(expected), (source, selected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('gba', 'old_packs', 'old_tram', 'new_packs', 'new_tram', 'pack_site', 'tram_site'):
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
        check(page, pack_url, args.old_packs, packs, args.new_packs.read_bytes())
        check(page, tram_url, args.old_tram, packs, new)
        check(page, tram_url, args.new_tram, packs, new)
        check(page, tram_url, args.old_tram, [], new[:0x1800000] + old[0x1800000:end] + new[end:])
        base = original.read_bytes()
        check(page, tram_url, original, [], new[:0x1800000] + base[0x1800000:end] + new[end:])
        # Only EP7 selected in a mixed installation, with EP4 absent.
        lo, hi = 0x1a20000, 0x1a60000
        mixed = old[:0x18e0000] + base[0x18e0000:0x19eb000] + old[0x19eb000:]
        path = Path(temp) / 'partial.gba'
        path.write_bytes(mixed)
        check(page, tram_url, path, [7], new[:0x1800000] + mixed[0x1800000:lo]
              + new[lo:hi] + mixed[hi:end] + new[end:])
        for location in (0x100, 0x19eb008, end + 16):
            damaged = bytearray(old)
            damaged[location] ^= 1
            path.write_bytes(damaged)
            page.goto(tram_url)
            page.locator('#rom').set_input_files(str(path))
            page.locator('#status.bad').wait_for()
            assert page.locator('#build').is_disabled()
        browser.close()
    print('6 offline installer downloads matched expected bytes; 3 damaged inputs rejected.')


if __name__ == '__main__':
    main()
