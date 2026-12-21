#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <pthread.h>
#include <stdatomic.h>
#include <time.h>
#include "md5fast.h"

typedef struct { uint32_t k[4]; } Key;
static Key LO, HI;
static atomic_int found = 0;
static char found_pw[32];
static Key found_hash;

static int parse_key(const char *s, Key *k){
    char part[9];
    for(int i=0;i<4;i++){ memcpy(part,s+i*8,8); part[8]=0; k->k[i]=(uint32_t)strtoul(part,NULL,16); }
    return 0;
}
static int key_in(const Key *x){ // strict between LO and HI
    for(int i=0;i<4;i++){
        if(x->k[i] < LO.k[i]) return 0;
        if(x->k[i] > LO.k[i]) break;
        if(i==3) return 0; // equal LO
    }
    for(int i=0;i<4;i++){
        if(x->k[i] > HI.k[i]) return 0;
        if(x->k[i] < HI.k[i]) break;
        if(i==3) return 0; // equal HI
    }
    return 1;
}
static void digits_from_u64(uint8_t *d, uint64_t v){ // 12 digits at d[2..13]
    for(int i=13;i>=2;i--){ d[i]='0'+v%10; v/=10; }
}
static int inc12(uint8_t *d){ // increment d[2..13], return 0 on overflow
    for(int i=13;i>=2;i--){ if(d[i]<'9'){d[i]++; return 1;} d[i]='0'; }
    return 0;
}
typedef struct { uint8_t buf[14]; uint64_t start; uint64_t count; long tries; } Arg;
static void *worker(void *vp){
    Arg *a=(Arg*)vp;
    a->buf[0]='A'; a->buf[1]='1';
    digits_from_u64(a->buf,a->start);
    Key k;
    uint32_t M[16]={0};
    for(uint64_t i=0;i<a->count;i++){
        if((i & 0x3ff)==0 && atomic_load_explicit(&found,memory_order_relaxed)) break;
        // compute md5_14
        md5_14(a->buf,k.k);
        if(key_in(&k)){
            if(!atomic_exchange(&found,1)){
                memcpy(found_pw,a->buf,14); found_pw[14]=0; found_hash=k;
            }
            break;
        }
        a->tries++;
        if(!inc12(a->buf)) break;
    }
    return NULL;
}
int main(int argc,char**argv){
    if(argc<3){fprintf(stderr,"usage: %s lo_hex hi_hex\n",argv[0]);return 1;}
    parse_key(argv[1],&LO); parse_key(argv[2],&HI);
    uint64_t total=1000000000000ULL; // 10^12
    pthread_t th[4]; Arg args[4];
    for(int t=0;t<4;t++){
        args[t].start=(total/4)*t;
        args[t].count=total/4;
        args[t].tries=0;
        pthread_create(&th[t],NULL,worker,&args[t]);
    }
    for(int t=0;t<4;t++) pthread_join(th[t],NULL);
    if(found){
        printf("%.*s %08x%08x%08x%08x\n",14,found_pw,found_hash.k[0],found_hash.k[1],found_hash.k[2],found_hash.k[3]);
    } else {
        fprintf(stderr,"not found\n"); return 2;
    }
    return 0;
}
