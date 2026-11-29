#!/usr/bin/env python3
"""Play the M36 new-game and Continue paths in an unmodified Snes9x libretro core."""
import argparse
import ctypes as C
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image


BUTTONS = "B Y SELECT START UP DOWN LEFT RIGHT A X L R".split()
FLOW, SELECTED, TOWN = 0x120, 0x121, 0x130
ZOOM, CAMERA_X, CAMERA_Y = 0x15A, 0x15B, 0x15C
BRUSH, LAND = 0x142, 0x800
PX, PY, SCENE, APPEARANCE = 0, 2, 22, 0xFD
HOME, CURRENT_LOT, LOT_COUNT = 0x131, 0x139, 0xAC0
SAVE_RAM, SYSTEM_RAM = 0, 2


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


class GameInfo(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p),
                ("size", C.c_size_t), ("meta", C.c_char_p)]


class Variable(C.Structure):
    _fields_ = [("key", C.c_char_p), ("value", C.c_char_p)]


class Snes9x:
    def __init__(self, args):
        self.core = C.CDLL(str(args.core.resolve()))
        self.region = args.region.encode()
        self.workdir = str(args.output.resolve()).encode()
        self.frame = None
        self.pixel_format = 0
        self.frames = 0
        self.pressed = set()
        self.audio = bytearray()
        self.callbacks = []
        core = self.core
        self.bind("retro_load_game", C.c_bool, C.POINTER(GameInfo))
        self.bind("retro_get_memory_data", C.c_void_p, C.c_uint)
        self.bind("retro_get_memory_size", C.c_size_t, C.c_uint)
        self.bind("retro_get_region", C.c_uint)
        self.bind("retro_serialize_size", C.c_size_t)
        self.bind("retro_serialize", C.c_bool, C.c_void_p, C.c_size_t)
        self.callback("retro_set_environment", self.environment, C.c_bool, C.c_uint, C.c_void_p)
        self.callback("retro_set_video_refresh", self.video, None,
                      C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
        self.callback("retro_set_audio_sample", self.audio_sample, None, C.c_int16, C.c_int16)
        self.callback("retro_set_audio_sample_batch", self.audio_batch, C.c_size_t,
                      C.c_void_p, C.c_size_t)
        self.callback("retro_set_input_poll", lambda: None, None)
        self.callback("retro_set_input_state", self.input_state, C.c_int16,
                      C.c_uint, C.c_uint, C.c_uint, C.c_uint)
        core.retro_init()
        rom = args.rom.read_bytes()
        self.rom_data = C.create_string_buffer(rom)
        game = GameInfo(str(args.rom.resolve()).encode(), C.cast(self.rom_data, C.c_void_p),
                        len(rom), None)
        require(core.retro_load_game(C.byref(game)), "Snes9x could not load the cartridge")
        core.retro_set_controller_port_device(0, 1)
        require(core.retro_get_region() == int(args.region == "pal"),
                f"Snes9x did not select {args.region.upper()}")
        require(core.retro_get_memory_size(SYSTEM_RAM) == 128 * 1024, "Missing SNES work RAM")

    def bind(self, name, result, *arguments):
        func = getattr(self.core, name)
        func.argtypes = list(arguments)
        func.restype = result
        return func

    def callback(self, setter, func, result, *arguments):
        signature = C.CFUNCTYPE(result, *arguments)
        callback = signature(func)
        self.callbacks.append(callback)
        self.bind(setter, None, signature)(callback)

    def environment(self, cmd, data):
        if cmd == 10:  # SET_PIXEL_FORMAT
            self.pixel_format = C.cast(data, C.POINTER(C.c_int))[0]
            return self.pixel_format in (0, 1, 2)
        if cmd in (9, 31):  # GET_SYSTEM_DIRECTORY, GET_SAVE_DIRECTORY
            C.cast(data, C.POINTER(C.c_char_p))[0] = self.workdir
            return True
        if cmd == 15:  # GET_VARIABLE
            variable = C.cast(data, C.POINTER(Variable)).contents
            if variable.key == b"snes9x_region":
                variable.value = self.region
                return True
        return False

    def video(self, data, width, height, pitch):
        if data:  # NULL repeats the previous frame.
            self.frame = (C.string_at(data, pitch * height), width, height, pitch)

    def image(self):
        require(self.frame is not None, "Snes9x has not sent a video frame")
        raw, width, height, pitch = self.frame
        encoding = {0: "BGR;15", 1: "BGRX", 2: "BGR;16"}[self.pixel_format]
        return Image.frombytes("RGB", (width, height), raw, "raw", encoding, pitch, 1)

    def audio_sample(self, left, right):
        self.audio.extend(bytes((C.c_int16 * 2)(left, right)))

    def audio_batch(self, data, frames):
        if frames:
            self.audio.extend(C.string_at(data, frames * 4))
        return frames

    def input_state(self, port, device, index, button):
        return int(port == 0 and device == 1 and index == 0 and button in self.pressed)

    def run(self, frames, *buttons):
        self.pressed = {BUTTONS.index(button) for button in buttons}
        for _ in range(frames):
            self.core.retro_run()
            self.frames += 1
        self.pressed.clear()

    def tap(self, *buttons):
        self.run(4, *buttons)
        self.run(24)

    def address(self, kind):
        pointer = self.core.retro_get_memory_data(kind)
        require(pointer, f"Missing libretro memory area {kind}")
        return pointer

    def byte(self, address):
        return C.c_ubyte.from_address(self.address(SYSTEM_RAM) + address).value

    def life(self):
        return {
            "scene": self.byte(SCENE), "town": self.byte(TOWN),
            "home": self.byte(HOME), "current_lot": self.byte(CURRENT_LOT),
            "appearance": self.byte(APPEARANCE), "lot_count": self.byte(LOT_COUNT),
            "terrain_at_origin": self.byte(LAND), "new_residence_cell": self.byte(LAND + 49),
            "position": [self.byte(PX), self.byte(PY)],
        }

    def save_ram(self):
        return C.string_at(self.address(SAVE_RAM), self.core.retro_get_memory_size(SAVE_RAM))

    def restore_battery(self, save):
        require(len(save) == self.core.retro_get_memory_size(SAVE_RAM), "Battery capacity mismatch")
        # This is the frontend inserting the saved battery before power-on.
        C.memmove(self.address(SAVE_RAM), save, len(save))

    def checkpoint(self, label, flow, report, output):
        observed = self.byte(FLOW)
        require(observed == flow, f"{label}: expected flow {flow}, got {observed}")
        img = self.image()
        img.save(output / f"{label}.png")
        colors = img.getcolors(img.width * img.height)
        varied_pixels = img.width * img.height - max(count for count, _ in colors)
        digest = sha(img.tobytes())
        report["screens"][label] = {"frame": self.frames, "flow": flow, "colors": len(colors),
                                    "varied_pixels": varied_pixels, "rgb_sha256": digest}
        require(len(colors) >= 4 and varied_pixels >= 500,
                f"{label}: blank or incomplete frame (colors={len(colors)}, varied pixels={varied_pixels})")
        return digest

    def audio_report(self):
        samples = np.frombuffer(self.audio, dtype=np.int16).reshape(-1, 2)
        require(len(samples) > 32000, "Less than one second of stereo data")
        peaks = np.abs(samples.astype(np.int32)).max(axis=0).tolist()
        unequal = int(np.count_nonzero(samples[:, 0] != samples[:, 1]))
        require(min(peaks) > 32 and unequal >= 100, f"Native stereo check failed: peaks={peaks}, unequal={unequal}")
        return {"sample_frames": len(samples), "peak_left_right": peaks,
                "unequal_channel_frames": unequal, "pcm_sha256": sha(self.audio)}

    def worker(self):
        # Snes9x exposes SA-1 I-RAM in its read-only snapshot FIL block.
        # Take two observations through gameplay; no snapshot is ever restored.
        size = self.core.retro_serialize_size()
        state = C.create_string_buffer(size)
        require(self.core.retro_serialize(state, size), "Could not observe SA-1 I-RAM")
        payload = state.raw
        marker = b"FIL:032768:"
        require(payload.count(marker) == 1, "Missing Snes9x FillRAM snapshot block")
        start = payload.index(marker) + len(marker) + 0x3400
        mailbox = payload[start:start + 23]
        require(mailbox[0:2] == bytes((0xA5, 0)), "SA-1 worker not ready/idle")
        order = list(mailbox[16:23])
        keys = list(mailbox[8:15])
        require(keys == sorted(keys, reverse=True), "SA-1 worker returned unsorted depth keys")
        require(sorted(order) == list(range(0, 35, 5)) and self.byte(0x105) == 0,
                "SA-1 depth-sort results missing or fallback active")
        return {"sorted_keys": keys, "order": order}

    def close(self):
        self.core.retro_unload_game()
        self.core.retro_deinit()


def play(args, core, report):
    def check(name, flow):
        return core.checkpoint(name, flow, report, args.output)

    battery = args.output / "cartridge.srm"
    if args.resume:
        core.restore_battery(battery.read_bytes())
    core.run(750)
    check("resume-title" if args.resume else "title", 1)
    core.tap("START")
    check("resume-menu" if args.resume else "main-menu", 2)
    core.tap("A")
    if args.resume:
        core.tap("A")
        check("continued-home", 0)
        expected = json.loads((args.output / "saved-life.json").read_text())
        actual = core.life()
        require(actual == expected, f"Continued life differs: {actual} vs {expected}")
        report["restored_life"] = actual
        report["battery_sha256"] = sha(battery.read_bytes())
        # Walk back from the saved position to the doorway without touching WRAM.
        for address, target, direction in ((PX, 15, "LEFT"), (PY, 19, "DOWN")):
            for _ in range(90):
                if core.byte(address) == target:
                    break
                core.run(1, direction)
            require(core.byte(address) == target, f"Could not reach doorway using {direction}")
            core.run(12)
        core.tap("A")
        check("travel-atlas", 14)
        core.tap("X")
        directory = check("venue-directory", 15)
        core.tap("RIGHT")
        require(check("venue-directory-next", 15) != directory, "Venue directory page did not change")
        return

    check("play", 3)
    core.tap("DOWN")
    core.tap("A")
    check("new-player", 4)
    core.tap("DOWN")
    core.tap("A")
    check("town-selector", 13)
    # Premade selects appearance zero. Return to Create Player and choose
    # another of the six art presets so a lost appearance cannot pass Continue.
    core.tap("B")
    check("reopened-new-player", 4)
    core.tap("A")
    check("appearance-presets", 5)
    for _ in range(2):
        core.tap("DOWN")
    core.tap("A")
    check("styled-town-selector", 13)
    require(core.byte(APPEARANCE) == 2, "Appearance preset 2 did not take effect")
    for _ in range(4):
        core.tap("DOWN")
    core.tap("A")
    check("atlas", 14)
    require(core.byte(TOWN) == 4, "Wrong neighborhood")
    core.tap("R")
    zoom_image = check("atlas-closeup", 14)
    def camera():
        return [core.byte(CAMERA_X), core.byte(CAMERA_Y)]

    focus = camera()
    require(core.byte(ZOOM) == 1, "Zoom did not engage")
    selected = core.byte(SELECTED)
    direction = "RIGHT" if focus[0] < 12 else "LEFT"
    core.tap("SELECT", direction)
    pan_image = check("atlas-pan", 14)
    panned = camera()
    require(panned != focus and pan_image != zoom_image and core.byte(SELECTED) == selected,
            "Atlas pan did not move the view independently")
    core.tap("SELECT")
    require(camera() == focus and check("atlas-recenter", 14) == zoom_image, "Recenter changed the focused view")
    core.tap("L")
    require(core.byte(ZOOM) == 0, "Overview did not return")
    report["camera"] = {"focus": focus, "pan": panned}
    core.tap("Y")
    check("land-editor", 17)
    require(core.byte(LAND) == 0, "Expected empty initial terrain")
    for _ in range(5):
        core.tap("R")
    require(core.byte(BRUSH) == 5, "Wrong terrain brush")
    core.tap("A")
    require(core.byte(LAND) == 5, "Terrain did not change")
    # Build another 3x3 residence at (1, 2), then choose that lot for move-in.
    require(core.byte(LOT_COUNT) == 1, "Expected one starter lot")
    core.tap("RIGHT")
    core.tap("DOWN")
    core.tap("DOWN")
    for _ in range(11):
        core.tap("R")
    require(core.byte(BRUSH) == 16, "Residential construction brush did not engage")
    core.tap("A")
    require(core.byte(LOT_COUNT) == 2 and core.byte(LAND + 49) == 81,
            "Second residential lot was not built")
    core.tap("B")
    check("edited-atlas", 14)
    core.tap("DOWN")
    require(core.byte(SELECTED) == 1, "Could not select the newly built lot")
    core.tap("A")
    check("home", 0)
    require((core.byte(SCENE), core.byte(HOME), core.byte(CURRENT_LOT),
             core.byte(APPEARANCE)) == (0, 1, 1, 2), "Moved into the wrong home or appearance reset")
    worker = None
    if args.rom.read_bytes()[0x7FD5] == 0x23:
        worker = core.worker()
    before = [core.byte(PX), core.byte(PY)]
    core.run(20, "RIGHT")
    core.run(20)
    after = [core.byte(PX), core.byte(PY)]
    require(before != after, f"Room movement had no effect at {before}")
    check("home-after-walking", 0)
    if worker:
        after_worker = core.worker()
        require(worker["order"] != after_worker["order"], "SA-1 depth ordering did not respond to movement")
        report["sa1_worker"] = {"before": worker, "after": after_worker}
    core.tap("START")
    check("pause", 10)
    old_battery = core.save_ram()
    core.tap("DOWN")
    core.tap("A")
    save = core.save_ram()
    require(save and save != old_battery, "Save command did not update battery RAM")
    battery.write_bytes(save)
    report["battery_sha256"] = sha(save)
    saved = core.life()
    (args.output / "saved-life.json").write_text(json.dumps(saved) + "\n")
    report["saved_life"] = saved
    report["audio"] = core.audio_report()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--rom", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--region", choices=("ntsc", "pal"), required=True)
    parser.add_argument("--resume", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"passed": False, "region": args.region, "screens": {}}
    path = args.output / ("continue.json" if args.resume else "system.json")
    try:
        report.update(rom_sha256=sha(args.rom.read_bytes()), core_sha256=sha(args.core.read_bytes()))
        core = Snes9x(args)
        try:
            play(args, core, report)
        finally:
            core.close()
        if not args.resume:
            subprocess.run([sys.executable, __file__, *sys.argv[1:], "--resume"], check=True)
            report["fresh_process_continue"] = json.loads((args.output / "continue.json").read_text())
        report["passed"] = True
    except Exception as exc:
        report["error"] = str(exc)
        raise
    finally:
        path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"Snes9x {args.region.upper()} passed: {path}", flush=True)


if __name__ == "__main__":
    main()
