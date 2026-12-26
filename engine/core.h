/* Headless engine: memory and operations of the 68000. The program itself is produced from the ROM by translate.py. */
#include <stdint.h>
#include <string.h>
static uint8_t rom[0x100000], ram[0x10000], sram[0x10000];
void eng_rom(const uint8_t *p){ memcpy(rom,p,sizeof rom); }
uint8_t *eng_ram(void){ return ram; }
uint8_t *eng_sram(void){ return sram; }
static inline uint32_t rd8(uint32_t a){ a&=0xffffff; return a>=0xe00000?ram[a&0xffff]:a<0x100000?rom[a]:a>>16==0x20?sram[a&0xffff]:0; }
static inline uint32_t rd16(uint32_t a){ a&=0xffffff; const uint8_t *p; if(a>=0xe00000)p=ram+(a&0xffff); else if(a<0x100000)p=rom+a; else return a>>16==0x20?rd8(a)<<8|rd8(a+1):0; return p[0]<<8|p[1]; }
static inline uint32_t rd32(uint32_t a){ return rd16(a)<<16|rd16(a+2); }
static inline void wr8(uint32_t a,uint32_t v){ a&=0xffffff; if(a>=0xe00000)ram[a&0xffff]=v; else if(a>>16==0x20)sram[a&0xffff]=v; }   /* screen, sound and pads: nothing */
static inline void wr16(uint32_t a,uint32_t v){ a&=0xffffff; if(a>=0xe00000){ram[a&0xffff]=v>>8;ram[(a+1)&0xffff]=v;} else if(a>>16==0x20){wr8(a,v>>8);wr8(a+1,v);} }
static inline void wr32(uint32_t a,uint32_t v){ wr16(a,v>>16); wr16(a+2,v); }
#define SUB(s,d,M,T) {uint32_t _s=(s),_d=(d);r=(_d-_s)&M;c=_s>_d;v=((_s^_d)&(r^_d))>>T&1;n=r>>T&1;z=!r;}
#define ADD(s,d,M,T) {uint32_t _s=(s),_d=(d);r=(_d+_s)&M;c=r<_s;v=((_s^r)&(_d^r))>>T&1;n=r>>T&1;z=!r;}
#define LSL(M,T) v=0;if(!k)c=0;else{c=x=k<=T+1?(uint32_t)((uint64_t)r>>(T+1-k))&1:0;r=k>T?0:r<<k&M;}
#define ASL(M,T) v=0;if(!k)c=0;else for(;k--;){uint32_t o=r;c=x=r>>T&1;r=r<<1&M;v|=(o^r)>>T&1;}
#define LSR(M,T) v=0;if(!k)c=0;else{c=x=k<=T+1?r>>(k-1)&1:0;r=k>T?0:r>>k;}
#define ASR(M,T) v=0;if(!k)c=0;else for(;k--;){c=x=r&1;r=r>>1|(r&(1u<<T));}
#define ROL(M,T) v=0;if(!k)c=0;else{k&=T;if(k)r=(r<<k|r>>(T+1-k))&M;c=r&1;}
#define ROR(M,T) v=0;if(!k)c=0;else{k&=T;if(k)r=(r>>k|r<<(T+1-k))&M;c=r>>T&1;}
#define ROXL(M,T) v=0;if(!k)c=x;else for(;k--;){c=r>>T&1;r=(r<<1|x)&M;x=c;}
#define ROXR(M,T) v=0;if(!k)c=x;else for(;k--;){c=r&1;r=r>>1|x<<T;x=c;}
#define ccr() (x<<4|n<<3|z<<2|v<<1|c)
#define setccr(q) {uint32_t _q=(q);x=_q>>4&1;n=_q>>3&1;z=_q>>2&1;v=_q>>1&1;c=_q&1;}
