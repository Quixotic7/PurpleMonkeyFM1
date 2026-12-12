# SPDX-License-Identifier: GPL-3.0-only
"""Linux headless integration test, using the firmware half of the Mac emulator."""
from pathlib import Path
import subprocess
p=Path('build/host')
p.mkdir(exist_ok=True,parents=True)
code=Path("tools/emu/pm_emu_fw.c").read_text().replace('#include <os/lock.h>',"""
#include <assert.h>
#define os_unfair_lock pthread_mutex_t
#define OS_UNFAIR_LOCK_INIT PTHREAD_MUTEX_INITIALIZER
#define os_unfair_lock_lock pthread_mutex_lock
#define os_unfair_lock_unlock pthread_mutex_unlock
#define os_unfair_lock_trylock(x) (!pthread_mutex_trylock(x))
""")
code+=r"""
static int32_t pcm[2*CTL];
static void frame(void) {
    pm_ui_input(); mix_block(pcm,CTL); pm_ui_frame(); pm_ui_draw();
}
static void btn(int id, unsigned time) {
    host_pressed=fm1_in.buttons=1u<<panel.btn[id]; frame();
    fm1_ms+=time; frame(); fm1_in.buttons=0; frame();
}
static void keypress(int k) {
    host_notes=fm1_in.notes=1u<<k; frame(); fm1_in.notes=0; frame();
}
static void knob(int id, int d) {host_enc[panel.enc[id]]=d; frame();}
static void shot(const char *file) {
    for(int i=0;i<5;i++) frame();
    FILE *f=fopen(file,"wb"); fwrite(emu_hal.lcd,2,240*240,f); fclose(f);
}
int main(void) {
    emu_hal.ready=2; emu_fw_init(0); fm1_ms=2000; frame();
    btn(B_REC,40); assert(pm.beat && pm.recording);
    keypress(0); keypress(2); assert(pm.grid[0][0]==3);
    btn(B_FX,40); keypress(0); assert(pm.grid[1][0]==1);
    btn(B_REC,40); assert(!pm.recording && pm.beat);
    btn(B_SAVE,30); assert(!pm.grid[1][0] && !pm.grid[0][0]);
    btn(B_SAVE,30); assert(pm.grid[1][0]==1 && pm.grid[0][0]==3);
    btn(B_SEQ,400); assert(pu.page==JAM_SEQ);
    knob(EN_K2,-1); assert(pm.no_band);
    for(int i=4;i<16;i+=4) keypress(jam_white[i]);
    assert(pm.grid[1][4] && pm.grid[1][8] && pm.grid[1][12]);
    knob(EN_K1,1); knob(EN_SELECT,2); keypress(26); assert(pm.grid[1][31]==4);
    btn(B_SAVE,1100); assert(!pm.grid[1][31] && pm.grid[0][0]);
    btn(B_SAVE,40); assert(pm.grid[1][31]==4);
    knob(EN_SELECT,-2); knob(EN_K1,-1);
    fm1_ms+=1600; frame(); shot("build/host/seq.rgb565");
    btn(B_SEQ,50); assert(!pu.page);
    btn(B_ARP,50); assert(pu.page==JAM_FX);
    /* A second encoder event arrives during the LCD transfer. pm_ui_input()
     * runs between strips and invalidates the row that just finished. */
    for (unsigned k=0; k<4; k++) {
        unsigned row=2+2*k;
        unsigned full=(1u<<PM_NT)-1u;
        memset(pu.tempo_dirty,0,sizeof pu.tempo_dirty);
        pu.next_row=row;
        pu.tempo_dirty[row]=full;
        host_enc[panel.enc[EN_K1+k]]=1;
        pm_ui_draw();
        assert(pu.chain[k]==4 && pu.tempo_dirty[row]==full);
        frame();
        assert(!pu.tempo_dirty[row]);
        knob(EN_K1+k,-1);
    }
    for(int k=0;k<4;k++) knob(EN_K1+k,6+3*k);
    shot("build/host/fx.rgb565");
    host_pressed=fm1_in.buttons=1u<<panel.btn[B_GLO]; frame();
    knob(EN_SELECT,1); knob(EN_K1,1);
    assert(pm_bpm(&pm)==110 && pu.chain[0]==24 && pu.tempo_view==JAM_TEMPO);
    knob(EN_SELECT,-6); fm1_in.buttons=0; frame();
    assert(pu.tempo_view==JAM_FX);
    btn(B_SEQ,40); assert(pm.step==0 && pm.nplaying==2);
    song.master_q12=2048;
    unsigned energy=0, before=pm.n_step;
    for(int i=0;i<10000;i++) {
        mix_block(pcm,CTL);
        for(int j=0;j<2*CTL;j++) energy |= (unsigned)pcm[j];
    }
    assert(energy && pm.n_step-before>=32 && jam_gain[3] && song.g[G_BPM]==104);
    knob(EN_SELECT,-1); for(int i=0;i<40;i++) mix_block(pcm,CTL);
    assert(!jam_gain[0] && !jam_gain[1] && !jam_gain[2] && !jam_gain[3]);
    btn(B_PLAY,40); assert(!pm.beat && !pm.nplaying && !pm.recording);
    btn(B_ARP,40); btn(B_SCL,40); host_notes=fm1_in.notes=1; frame();
    btn(B_SEQ,400); fm1_in.notes=0; frame(); assert(!pm.held);
    assert(!pm_evq_lost);
    btn(B_SEQ,50); btn(B_REC,50);
    fm1_ms+=1100; frame();
    shot("build/host/rec.rgb565");
    assert(pm.recording && pm.beat);
    unsigned count0 = pm.grid[0][0];
    pm.pos = PM_STEP_UNITS*3/4;
    keypress(9);
    assert(pm.grid[0][1] & (1u<<5));
    btn(B_REC,30); btn(B_SAVE,30);
    assert(pm.grid[0][0]==count0 && !pm.grid[0][1]);
    for(unsigned n=0;n<16;n++) jam_change(&pm,0,15,n);
    assert(pm_count(pm.grid[0][15])==4);
    jam_clear(&pm,0); jam_clear(&pm,1);
    pm_panic(&pm); assert(!pm_notes_on(&pm));
    for(int k=0;k<4;k++) {
        int32_t l[CTL]={16000},r[CTL]={16000},c[CTL]={0},d[CTL]={0},v[CTL]={0};
        jam_target[4]=1;
        for(int j=0;j<4;j++) { jam_target[j]=(j==k)?100:0; jam_gain[j]=0; }
        jam_pre(l,r,c,d,v,CTL);
        assert(k==0?l[0]>16000:k==1?c[0]>0:k==2?d[0]>0:v[0]>0);
    }
    puts("PASS record, overdub buffer, undo/redo, pages, gate release, effects and audio playback");
}
"""
subprocess.run(['cc','-w','-O1','-fsanitize=shift-exponent','-fno-sanitize-recover=all','-ffunction-sections','-Wl,--gc-sections','-Ibuild/gen','-Ifirmware/src','-Itools/emu','-x','c','-','-o',p/'jam_live','-lm','-pthread'],input=code,text=True,check=True)
subprocess.run([p/'jam_live'],check=True,timeout=20)
