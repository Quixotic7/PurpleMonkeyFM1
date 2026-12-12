# SPDX-License-Identifier: GPL-3.0-only
"""Run the panel code against mock controls and paint one screen with the device renderer."""
from pathlib import Path
import subprocess
src=Path("firmware/src/pm_ui.c").read_text()
panel=Path("firmware/src/panel.c").read_text()
gfx=Path("firmware/src/gfx.c").read_text()
out=Path("build/host/jam_panel")
out.parent.mkdir(exist_ok=True,parents=True)
code="""
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include "pm_engine.c"
#define lcd_sync() ((void)0)
#define lcd_blit(...) ((void)0)
#define clamp(x,l,h) ((x)<(l)?(l):(x)>(h)?(h):(x))
""" + gfx[:gfx.index("/* s into d")] + panel[panel.index("enum { B_FX"):panel.index("static const char *const B_NAME")] + """
struct { unsigned buttons,notes; } fm1_in;
struct { int btn[NB]; } panel;
static int enc[NE];
static uint32_t edge, fm1_ms;
static int panel_enc(int k) { int d=enc[k]; enc[k]=0; return d; }
static uint32_t fm1_input_edges(void *p) { unsigned e=edge; edge=0; return e; }
#define fm1_input_note_edges() 0
#define pm_post(...) 1
""" + src[src.index("#define PM_TILE "):src.index("/* ------------------------------------------------------------- colours")] + """
#define PM_C_CREAM PM_RGB(255,244,214)
#define PM_NAME_SETTLE_MS 250
static struct { int undo_ok; } pm_snap;
#define pm_dirty(...) ((void)0)
""" + src[src.index("enum { JAM_MAIN"):src.index("/* ------------------------------------------------------------- the LEDs")] + """
""" + src[src.index("static void pm_knob_turn("):src.index("/* ------------------------------------------------------------ the frame")] + src[src.index("static void pm_tempo_digit"):src.index("/* the changed tiles,")] + """
static void press(unsigned t) {
    fm1_ms=t; fm1_in.buttons=edge=1u<<B_GLO; pm_ui_input();
}
static void release(unsigned t) {
    fm1_ms=t; fm1_in.buttons=0; pm_ui_input();
}
int main(void) {
    for(int i=0;i<NB;i++) panel.btn[i]=i;
    press(100); release(170); press(600); release(735);
    assert(pu.knob[PM_K_SPEED]==16);
    press(1000); release(1500);
    assert(pu.knob[PM_K_SPEED]==16);
    for(int m=0;m<2;m++) for(int st=0;st<3;st++) {
        pu.mode=m; pu.style=st;
        unsigned t=2000+m*1800+st*600;
        press(t); enc[EN_SELECT]=1; pm_ui_input();
        assert(pu.knob[PM_K_SPEED]==17);
        enc[EN_K1]=-1; release(t+80);
        assert(pu.knob[PM_K_SPEED]==12 && !pu.pet && !pu.knob[PM_K_TONE]);
        pu.knob[PM_K_SPEED]=16;
    }
    pu.mode=PM_SYNTH; pu.style=PM_ST_KEYS;
    enc[EN_SELECT]=1; enc[EN_K1]=1; pm_ui_input();
    assert(pu.pet==1 && pu.knob[PM_K_TONE]==1);
    palette_set(NPALETTES-1);
    assert(text_w(&AF_S,"HOLD GLO")<75 && text_w(&AF_M,"220 BPM")<77);
    pu.view_bpm=128; pu.view_dot=1;
    for(int y=0;y<240;y+=16) {
        pm_tempo_paint(0,y,240);
        fwrite(cv_px,2,240*16,stdout);
    }
}
"""
subprocess.run(["cc","-O2","-std=c99","-Ifirmware/src","-Ibuild/gen","-x","c","-","-o",out],input=code,text=True,check=True)
with out.with_suffix(".rgb565").open("wb") as f:
    subprocess.run([out],stdout=f,check=True)
print("PASS GLO press/release, tap, both encoders, six modes, normal controls and screen labels")
