/* Memory callbacks for Musashi's disassembler, reading a flat ROM image. */
#include "m68k.h"
#include <string.h>
static unsigned char rom[0x400000];
void dis_load(const unsigned char *p, unsigned n){ memcpy(rom,p,n); }
unsigned m68k_read_disassembler_8(unsigned a){ return rom[a&0x3fffff]; }
unsigned m68k_read_disassembler_16(unsigned a){ a&=0x3fffff; return rom[a]<<8|rom[a+1]; }
unsigned m68k_read_disassembler_32(unsigned a){ return m68k_read_disassembler_16(a)<<16|m68k_read_disassembler_16(a+2); }
int dis_one(unsigned a, char *out){ return m68k_disassemble(out,a,M68K_CPU_TYPE_68000); }
