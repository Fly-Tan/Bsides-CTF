#ifndef MD5FAST_H
#define MD5FAST_H
#include <stdint.h>
#include <string.h>

#define F(x,y,z) (((x)&(y)) | ((~x)&(z)))
#define G(x,y,z) (((x)&(z)) | ((y)&(~z)))
#define H(x,y,z) ((x)^(y)^(z))
#define I(x,y,z) ((y)^((x)|(~z)))
#define ROTL(x,n) (((x)<<(n))|((x)>>(32-(n))))
#define STEP(f,a,b,c,d,x,t,s) do{ (a)+=f(b,c,d)+x+(uint32_t)(t); (a)=ROTL(a,s); (a)+=(b);}while(0)

static inline void md5_block(const uint32_t M[16], uint32_t out[4]){
    uint32_t a=0x67452301,b=0xefcdab89,c=0x98badcfe,d=0x10325476;
    STEP(F,a,b,c,d,M[0],0xd76aa478,7);
    STEP(F,d,a,b,c,M[1],0xe8c7b756,12);
    STEP(F,c,d,a,b,M[2],0x242070db,17);
    STEP(F,b,c,d,a,M[3],0xc1bdceee,22);
    STEP(F,a,b,c,d,M[4],0xf57c0faf,7);
    STEP(F,d,a,b,c,M[5],0x4787c62a,12);
    STEP(F,c,d,a,b,M[6],0xa8304613,17);
    STEP(F,b,c,d,a,M[7],0xfd469501,22);
    STEP(F,a,b,c,d,M[8],0x698098d8,7);
    STEP(F,d,a,b,c,M[9],0x8b44f7af,12);
    STEP(F,c,d,a,b,M[10],0xffff5bb1,17);
    STEP(F,b,c,d,a,M[11],0x895cd7be,22);
    STEP(F,a,b,c,d,M[12],0x6b901122,7);
    STEP(F,d,a,b,c,M[13],0xfd987193,12);
    STEP(F,c,d,a,b,M[14],0xa679438e,17);
    STEP(F,b,c,d,a,M[15],0x49b40821,22);
    STEP(G,a,b,c,d,M[1],0xf61e2562,5);
    STEP(G,d,a,b,c,M[6],0xc040b340,9);
    STEP(G,c,d,a,b,M[11],0x265e5a51,14);
    STEP(G,b,c,d,a,M[0],0xe9b6c7aa,20);
    STEP(G,a,b,c,d,M[5],0xd62f105d,5);
    STEP(G,d,a,b,c,M[10],0x02441453,9);
    STEP(G,c,d,a,b,M[15],0xd8a1e681,14);
    STEP(G,b,c,d,a,M[4],0xe7d3fbc8,20);
    STEP(G,a,b,c,d,M[9],0x21e1cde6,5);
    STEP(G,d,a,b,c,M[14],0xc33707d6,9);
    STEP(G,c,d,a,b,M[3],0xf4d50d87,14);
    STEP(G,b,c,d,a,M[8],0x455a14ed,20);
    STEP(G,a,b,c,d,M[13],0xa9e3e905,5);
    STEP(G,d,a,b,c,M[2],0xfcefa3f8,9);
    STEP(G,c,d,a,b,M[7],0x676f02d9,14);
    STEP(G,b,c,d,a,M[12],0x8d2a4c8a,20);
    STEP(H,a,b,c,d,M[5],0xfffa3942,4);
    STEP(H,d,a,b,c,M[8],0x8771f681,11);
    STEP(H,c,d,a,b,M[11],0x6d9d6122,16);
    STEP(H,b,c,d,a,M[14],0xfde5380c,23);
    STEP(H,a,b,c,d,M[1],0xa4beea44,4);
    STEP(H,d,a,b,c,M[4],0x4bdecfa9,11);
    STEP(H,c,d,a,b,M[7],0xf6bb4b60,16);
    STEP(H,b,c,d,a,M[10],0xbebfbc70,23);
    STEP(H,a,b,c,d,M[13],0x289b7ec6,4);
    STEP(H,d,a,b,c,M[0],0xeaa127fa,11);
    STEP(H,c,d,a,b,M[3],0xd4ef3085,16);
    STEP(H,b,c,d,a,M[6],0x04881d05,23);
    STEP(H,a,b,c,d,M[9],0xd9d4d039,4);
    STEP(H,d,a,b,c,M[12],0xe6db99e5,11);
    STEP(H,c,d,a,b,M[15],0x1fa27cf8,16);
    STEP(H,b,c,d,a,M[2],0xc4ac5665,23);
    STEP(I,a,b,c,d,M[0],0xf4292244,6);
    STEP(I,d,a,b,c,M[7],0x432aff97,10);
    STEP(I,c,d,a,b,M[14],0xab9423a7,15);
    STEP(I,b,c,d,a,M[5],0xfc93a039,21);
    STEP(I,a,b,c,d,M[12],0x655b59c3,6);
    STEP(I,d,a,b,c,M[3],0x8f0ccc92,10);
    STEP(I,c,d,a,b,M[10],0xffeff47d,15);
    STEP(I,b,c,d,a,M[1],0x85845dd1,21);
    STEP(I,a,b,c,d,M[8],0x6fa87e4f,6);
    STEP(I,d,a,b,c,M[15],0xfe2ce6e0,10);
    STEP(I,c,d,a,b,M[6],0xa3014314,15);
    STEP(I,b,c,d,a,M[13],0x4e0811a1,21);
    STEP(I,a,b,c,d,M[4],0xf7537e82,6);
    STEP(I,d,a,b,c,M[11],0xbd3af235,10);
    STEP(I,c,d,a,b,M[2],0x2ad7d2bb,15);
    STEP(I,b,c,d,a,M[9],0xeb86d391,21);
    out[0]=a+0x67452301; out[1]=b+0xefcdab89; out[2]=c+0x98badcfe; out[3]=d+0x10325476;
}

static inline void md5_13(const uint8_t *buf, uint32_t key[4]){
    uint32_t M[16]={0};
    memcpy(&M[0],buf,4); memcpy(&M[1],buf+4,4); memcpy(&M[2],buf+8,4);
    M[3]=(uint32_t)buf[12] | 0x8000u;
    M[14]=104;
    uint32_t o[4]; md5_block(M,o);
    key[0]=__builtin_bswap32(o[0]); key[1]=__builtin_bswap32(o[1]);
    key[2]=__builtin_bswap32(o[2]); key[3]=__builtin_bswap32(o[3]);
}

static inline void md5_14(const uint8_t *buf, uint32_t key[4]){
    uint32_t M[16]={0};
    memcpy(&M[0],buf,4); memcpy(&M[1],buf+4,4); memcpy(&M[2],buf+8,4);
    M[3]=(uint32_t)buf[12] | ((uint32_t)buf[13]<<8) | 0x800000u;
    M[14]=112;
    uint32_t o[4]; md5_block(M,o);
    key[0]=__builtin_bswap32(o[0]); key[1]=__builtin_bswap32(o[1]);
    key[2]=__builtin_bswap32(o[2]); key[3]=__builtin_bswap32(o[3]);
}
#endif
