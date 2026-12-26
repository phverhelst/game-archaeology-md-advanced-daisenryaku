/* Execution and data coverage, plus break counters, for the emulator core.
   Linked into Genesis Plus GX (built with HOOK_CPU=1) by tools/setup.sh. */
#include <stdint.h>
#include <string.h>
#include "cpuhook.h"
#include "m68k.h"
uint8_t  tr_exec[0x200000], tr_read[0x200000];   /* ROM addresses only */
uint32_t tr_watch_lo, tr_watch_hi, tr_nlog;      /* RAM write watch */
uint32_t tr_log[65536][4];                       /* pc, address, width, value */
uint32_t tr_brk[16], tr_nbrk, tr_regs[4096][18], tr_nregs;
uint32_t tr_jump_at, tr_jump_to, tr_jump_d0;      /* detour: when PC reaches _at, go to _to with D0 set, once */
uint32_t tr_call_at, tr_call_to, tr_call_ret, tr_call_mask, tr_call_regs[15], tr_call_seed;   /* call a routine with chosen registers */
uint32_t tr_stop[4], tr_nstop, tr_stopped, tr_stop_regs[16]; uint8_t tr_snap[0x10000]; extern uint8_t work_ram[0x10000];
uint32_t tr_edge[1<<16][2], tr_nedge; static uint8_t seen[0x200000]; static uint32_t prev;
static void hook(hook_type_t t, int w, unsigned a, unsigned v)
{
  if (t == HOOK_M68K_E) {
    a &= 0xffffff;
    if (tr_jump_at && a == tr_jump_at) { tr_jump_at = 0; m68k_set_reg(M68K_REG_D0, tr_jump_d0); m68k_set_reg(M68K_REG_PC, tr_jump_to); a = tr_jump_to; }
    if (tr_call_at && a == tr_call_at) {
      tr_call_at = 0; tr_call_seed = 0; for (int i=0;i<4;i++) tr_call_seed = tr_call_seed<<8 | work_ram[(0x20+i)^1];
      uint32_t sp = m68k_get_reg(M68K_REG_A7) - 4;
      for (int i=0;i<4;i++) work_ram[((sp+i)&0xffff)^1] = tr_call_ret >> (24-8*i);
      for (int r=0;r<15;r++) if (tr_call_mask>>r&1) m68k_set_reg((m68k_register_t)(M68K_REG_D0+r), tr_call_regs[r]);
      m68k_set_reg(M68K_REG_SR, 0x2700); m68k_set_reg(M68K_REG_A7, sp); m68k_set_reg(M68K_REG_PC, tr_call_to); a = tr_call_to;   /* interrupts off: the display handler draws random numbers too */
    }
    if (!tr_stopped) for (uint32_t i=0;i<tr_nstop;i++) if (a == tr_stop[i]) {   /* first stop reached: keep registers and RAM as they are */
      tr_stopped = a; memcpy(tr_snap, work_ram, 0x10000); for (int r=0;r<16;r++) tr_stop_regs[r]=m68k_get_reg((m68k_register_t)(M68K_REG_D0+r)); }
    if (a < 0x200000) {
      tr_exec[a] = 1;
      /* first arrival at each address that is not the next instruction: jump or call target */
      if ((a - prev) > 10 && !seen[a] && tr_nedge < (1<<16)) { seen[a]=1; tr_edge[tr_nedge][0]=prev; tr_edge[tr_nedge++][1]=a; }
    }
    prev = a;
    for (uint32_t i=0;i<tr_nbrk;i++) if (a==tr_brk[i] && tr_nregs<4096) {
      for (int r=0;r<16;r++) tr_regs[tr_nregs][r]=m68k_get_reg((m68k_register_t)(M68K_REG_D0+r));
      tr_regs[tr_nregs][16]=a; tr_regs[tr_nregs++][17]=m68k_get_reg(M68K_REG_SR);
    }
  } else if (t == HOOK_M68K_R) {
    a &= 0xffffff;
    if (a < 0x200000) for (int i=0;i<w;i++) tr_read[(a+i)&0x1fffff]=1;
  } else if (t == HOOK_M68K_W) {
    a &= 0xffffff;
    if (tr_watch_hi && a>=tr_watch_lo && a<tr_watch_hi && tr_nlog<65536) {
      uint32_t *l=tr_log[tr_nlog++]; l[0]=prev; l[1]=a; l[2]=w; l[3]=v; }
  }
}
void tr_on(int on){ set_cpu_hook(on ? hook : 0); }
void tr_clear(void){ memset(tr_exec,0,sizeof tr_exec); memset(tr_read,0,sizeof tr_read); memset(seen,0,sizeof seen); tr_nedge=tr_nlog=tr_nregs=0; }
/* sound log: every write the Z80 makes to the two sound chips: { port 0-3 (FM) or 4 (PSG), value, run number set by the caller } */
extern void (*z80_writemem)(unsigned int, unsigned char); static void (*snd_old)(unsigned int, unsigned char);
uint32_t snd_log[1<<20][3], snd_n, snd_tag;
static void snd_write(unsigned int a, unsigned char v) {
  if (snd_n < (1<<20)) {
    if ((a & 0xE000) == 0x4000) { uint32_t *l = snd_log[snd_n++]; l[0] = a & 3; l[1] = v; l[2] = snd_tag; }
    else if ((a & 0xFFF9) == 0x7F11) { uint32_t *l = snd_log[snd_n++]; l[0] = 4; l[1] = v; l[2] = snd_tag; }
  }
  snd_old(a, v);
}
void snd_on(int on) { if (on && z80_writemem != snd_write) { snd_old = z80_writemem; z80_writemem = snd_write; } else if (!on && z80_writemem == snd_write) z80_writemem = snd_old; snd_n = 0; }

/* profiler: 68000 time per address, outside and inside the display interrupt, plus time per step of one chosen routine */
uint64_t pf_cyc[0x80000], pf_irq, pf_tag[0x2000]; uint32_t pf_cnt[0x80000], pf_lo, pf_hi; static uint32_t pf_prev, pf_last, pf_t; static int pf_in;
static void prof(hook_type_t t, int w, unsigned a, unsigned v)
{
  if (t != HOOK_M68K_E) return;
  a &= 0xfffff; uint32_t c = m68k.cycles, d = c - pf_last; pf_last = c;
  if ((int32_t)d < 0) d += 3420*262;   /* the counter restarts at each picture */
  if (d < 3420*262) { if (pf_in) pf_irq += d; else { pf_cyc[pf_prev>>1] += d; if (pf_t) pf_tag[pf_t] += d; } }
  if (a == 0x518c) pf_in = 1; else if (pf_prev == 0x523c) pf_in = 0;
  if (!pf_in) { if (a >= pf_lo && a < pf_hi) pf_t = (a - pf_lo)/2 + 1; pf_cnt[a>>1]++; }
  pf_prev = a;
}
void pf_on(int on) { memset(pf_cyc,0,sizeof pf_cyc); memset(pf_tag,0,sizeof pf_tag); memset(pf_cnt,0,sizeof pf_cnt); pf_irq = 0; pf_t = 0; pf_in = 0; pf_last = m68k.cycles; set_cpu_hook(on ? prof : 0); }
