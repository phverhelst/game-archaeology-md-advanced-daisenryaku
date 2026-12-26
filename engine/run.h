/* Runs from pc until one of the requested stops, a return to the starting point (0xFFFFFE) or the end of the budget. */
uint32_t eng_run(uint32_t *R, uint32_t pc, uint32_t stop, uint64_t budget){
  uint32_t D0=R[0],D1=R[1],D2=R[2],D3=R[3],D4=R[4],D5=R[5],D6=R[6],D7=R[7],A0=R[8],A1=R[9],A2=R[10],A3=R[11],A4=R[12],A5=R[13],A6=R[14],A7=R[15];
  uint32_t x=0,n=0,z=0,v=0,c=0,r=0,e=0,f=0; uint64_t steps=0; int bad=0; const uint32_t start=pc&0xffffff; (void)start;
dispatch:
  pc&=0xffffff; if(pc==0xfffffe) goto out; if(++steps>budget){bad=1;goto out;} { uint32_t at=pc>>1; int i=at<0x12000?IX[at]:0; if(!i) goto lost;
  switch(i){
/*CASES*/
  }}
lost: bad=2;
out:
  R[0]=D0;R[1]=D1;R[2]=D2;R[3]=D3;R[4]=D4;R[5]=D5;R[6]=D6;R[7]=D7;R[8]=A0;R[9]=A1;R[10]=A2;R[11]=A3;R[12]=A4;R[13]=A5;R[14]=A6;R[15]=A7;R[16]=bad;R[17]=ccr();
  return pc;
/*BODY*/
}
