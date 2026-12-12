# SPDX-License-Identifier: GPL-3.0-only
"""Exercise the actual UI tap code with a simulated encoder and millisecond clock."""
from pathlib import Path
import subprocess
src = Path("firmware/src/pm_ui.c").read_text()
tap = src[src.index("static void pm_tap("):src.index("static void pm_ui_input(void)\n{")]
harness = """
#include <assert.h>
#include "pm_engine.c"
static pm_t pu;
static void pm_knob_turn(uint32_t id, int32_t d) {
    pm_set_knob(&pu, id, pu.knob[id] + d);
}
""" + tap + """
int main(void) {
    uint32_t t = UINT32_MAX - 200;
    pm_tap(t);
    pm_tap(t + 30u);
    assert(pm_bpm(&pu) == 104);
    pm_tap(t += 500u);
    assert(pm_bpm(&pu) == 120);
    pm_tap(t += 495u);
    pm_tap(t += 505u);
    assert(pm_bpm(&pu) == 120);
    for (uint32_t i = 0; i < 5; i++) pm_tap(t += 600u);
    assert(pm_bpm(&pu) == 100);
    pm_tap(t += 2000u);
    assert(pm_bpm(&pu) == 100);
    pm_tap(t += 1500u);
    assert(pm_bpm(&pu) == 40);
    pm_tap(t += 2000u);
    pm_tap(t += 250u);
    assert(pm_bpm(&pu) == 220);
}
"""
out = Path("build/host/tap_test")
out.parent.mkdir(exist_ok=True, parents=True)
subprocess.run(["cc", "-std=c99", "-Ifirmware/src", "-x", "c", "-", "-o", out], input=harness, text=True, check=True)
subprocess.run([out], check=True)
print("PASS tap tempo, debounce, averaging, timeout, limits and clock wrap")
