#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct {char name[64],uuid[64];unsigned bus,arch,disp,mem,util,temp,nenc,dead;} C; static C c[8]; static int n;
static void rd(void){FILE*f=fopen(getenv("VS_NVML_CARDS"),"r");n=0;if(!f)return;char l[512];while(n<8&&fgets(l,512,f)){C*x=&c[n];memset(x,0,sizeof*x);if(sscanf(l,"%63[^|]|%63[^|]|%u|%u|%u|%u|%u|%u|%u|%u",x->name,x->uuid,&x->bus,&x->arch,&x->disp,&x->mem,&x->util,&x->temp,&x->nenc,&x->dead)==10)n++;}fclose(f);}
#define I(h) ((int)(intptr_t)(h)-1)
#define E(h) if(I(h)<0||I(h)>=n||c[I(h)].dead)return 15;
int nvmlInit_v2(){rd();return 0;}
int nvmlDeviceGetCount_v2(unsigned*p){rd();*p=n;return 0;}
int nvmlSystemGetDriverVersion(char*s,unsigned l){char*d=getenv("VS_NVML_DRV");strcpy(s,d?d:"580.88");return 0;}
int nvmlDeviceGetHandleByIndex_v2(unsigned i,void**h){if(i>=n)return 2;*h=(void*)(intptr_t)(i+1);return 0;}
int nvmlDeviceGetName(void*h,char*s,unsigned l){strcpy(s,c[I(h)].name);return 0;}
int nvmlDeviceGetUUID(void*h,char*s,unsigned l){strcpy(s,c[I(h)].uuid);return 0;}
typedef struct{char a[16];unsigned dom,bus,dev,id,sub;char b[32];}P;
int nvmlDeviceGetPciInfo_v3(void*h,P*p){memset(p,0,sizeof*p);p->bus=c[I(h)].bus;return 0;}
int nvmlDeviceGetArchitecture(void*h,unsigned*p){*p=c[I(h)].arch;return 0;}
int nvmlDeviceGetDisplayActive(void*h,unsigned*p){*p=c[I(h)].disp;return 0;}
typedef struct{unsigned long long t,f,u;}M;
int nvmlDeviceGetMemoryInfo(void*h,M*m){E(h);m->t=(unsigned long long)c[I(h)].mem<<20;m->u=m->t/4;m->f=m->t-m->u;return 0;}
int nvmlDeviceGetUtilizationRates(void*h,unsigned*u){E(h);u[0]=c[I(h)].util;u[1]=1;return 0;}
int nvmlDeviceGetEncoderUtilization(void*h,unsigned*a,unsigned*b){E(h);*a=c[I(h)].util/2;return 0;}
int nvmlDeviceGetDecoderUtilization(void*h,unsigned*a,unsigned*b){E(h);*a=c[I(h)].util/3;return 0;}
int nvmlDeviceGetTemperature(void*h,unsigned k,unsigned*a){E(h);*a=c[I(h)].temp;return 0;}
int nvmlDeviceGetEncoderStats(void*h,unsigned*a,unsigned*b,unsigned*d){E(h);*a=c[I(h)].nenc;return 0;}
