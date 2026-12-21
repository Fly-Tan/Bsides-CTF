#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>
#include <time.h>
#include "md5fast.h"

typedef struct { uint32_t k[4]; } Key;
static Key LO, HI;
static void parse_key(const char *s, Key *k){
    char part[9];
    for(int i=0;i<4;i++){ memcpy(part,s+i*8,8); part[8]=0; k->k[i]=(uint32_t)strtoul(part,NULL,16); }
}
static int key_in(const Key *x){
    for(int i=0;i<4;i++){ if(x->k[i] < LO.k[i]) return 0; if(x->k[i] > LO.k[i]) break; if(i==3) return 0; }
    for(int i=0;i<4;i++){ if(x->k[i] > HI.k[i]) return 0; if(x->k[i] < HI.k[i]) break; if(i==3) return 0; }
    return 1;
}
typedef struct { int tid; uint64_t start; uint64_t count; } Arg;
static pthread_mutex_t outlock = PTHREAD_MUTEX_INITIALIZER;
static long total_found=0;
static void *worker(void *vp){
    Arg *a=(Arg*)vp;
    uint8_t buf[13]; memcpy(buf,"EMP-",4);
    uint64_t v=a->start;
    for(int i=12;i>=4;i--){ buf[i]='0'+v%10; v/=10; }
    Key k;
    for(uint64_t i=0;i<a->count;i++){
        md5_13(buf,k.k);
        if(key_in(&k)){
            pthread_mutex_lock(&outlock);
            char pw[16]; memcpy(pw,buf,13); pw[13]=0;
            printf("%s %08x%08x%08x%08x\n",pw, k.k[0],k.k[1],k.k[2],k.k[3]);
            fflush(stdout);
            total_found++;
            pthread_mutex_unlock(&outlock);
        }
        // increment 9 digits buf[4..12]
        for(int j=12;j>=4;j--){ if(buf[j]<'9'){buf[j]++;break;} buf[j]='0'; }
    }
    return NULL;
}
int main(int argc,char**argv){
    if(argc<3){fprintf(stderr,"usage: %s lo_hex hi_hex\n",argv[0]);return 1;}
    parse_key(argv[1],&LO); parse_key(argv[2],&HI);
    // fix bug: worker output line replace with proper
    uint64_t N=1000000000ULL; if(argc>3) N=strtoull(argv[3],NULL,10);
    pthread_t th[4]; Arg args[4];
    struct timespec t0,t1; clock_gettime(CLOCK_MONOTONIC,&t0);
    for(int t=0;t<4;t++){
        args[t].tid=t; args[t].start=(N/4)*t; args[t].count=N/4;
        pthread_create(&th[t],NULL,worker,&args[t]);
    }
    for(int t=0;t<4;t++) pthread_join(th[t],NULL);
    clock_gettime(CLOCK_MONOTONIC,&t1);
    double dt=(t1.tv_sec-t0.tv_sec)+(t1.tv_nsec-t0.tv_nsec)/1e9;
    fprintf(stderr,"done %.2fs found=%ld\n",dt,total_found);
    return 0;
}
