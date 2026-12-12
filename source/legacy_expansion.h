/* BORE 1 expansion history companion, scope 3. Separate from resident
 * and household cards. This is archival game/player progress, never
 * automatic sequel rewards. No native save-layout changes. */
#ifndef BORE_LEGACY_EXPANSION_H
#define BORE_LEGACY_EXPANSION_H
#include "legacy_transfer.h"
#include "night_record.h"
#include "ep9_passport.h"
#include "watch_record.h"
enum { LA_SCOPE=3, LA_MISSIONS=8, LA_PET=1, LA_NIGHT=2, LA_TRAM=4, LA_WATCH=8, LA_PET_BYTES=20 };
/* Stable order: base, EP1, EP2, EP3, EP4, EP6, EP7, EP8.
 * Mission completion is cartridge-wide; other fields are player-file
 * records. The active card CRC associates the snapshot, not ownership. */
static const uint8_t la_chapters[LA_MISSIONS]={10,5,5,10,5,16,15,20};
typedef struct {
    uint32_t active_card,done[LA_MISSIONS];
    uint16_t installed;
    uint8_t fighter_wins,fighter_champ,present;
    uint8_t pet[LA_PET_BYTES];
    NightProgress night;
    char tram[9];
    uint8_t watch[WATCH_BOARDS];
} LaArchive;
static inline int la_pet_valid(const uint8_t*p){
    if(p[0]!='G'||p[1]!='O'||p[2]>4||p[3]>(p[2]==4?2:p[2]==3?1:0)
       ||p[6]>4||p[7]>4||p[8]>100||p[9]>99||p[10]>3
       ||!(p[11]&32)||(p[11]&~63)||p[16]>7||p[18])return 0;
    uint8_t sum=0x47;
    for(int i=2;i<19;i++)sum=(uint8_t)(sum*5+p[i]);
    return sum==p[19];
}
static inline int la_valid(const LaArchive*a){
    if(a->installed&~511u||a->present&~15u||a->fighter_wins>250||a->fighter_champ>1)return 0;
    for(int i=0;i<LA_MISSIONS;i++)if(a->done[i]>>la_chapters[i])return 0;
    if((a->present&LA_PET)&&!la_pet_valid(a->pet))return 0;
    if((a->present&LA_NIGHT)&&!nightProgressValid(&a->night))return 0;
    if((a->present&LA_TRAM)&&(!ep9CardValid(a->tram)||a->tram[8]))return 0;
    if((a->present&LA_WATCH)&&!watchBestValid(a->watch))return 0;
    return 1;
}
static inline size_t la_size(unsigned flags){
    return flags<=15?51u+((flags&LA_PET)?20u:0u)+((flags&LA_NIGHT)?69u:0u)+((flags&LA_TRAM)?8u:0u)+((flags&LA_WATCH)?WATCH_RECORD_BYTES:0u):0u;
}
static inline int la_encode(const LaArchive*a,uint8_t*out,size_t cap){
    if(!la_valid(a))return 0;
    size_t n=la_size(a->present),p=6;
    if(n>cap||n>LT_MAX)return 0;
    uint8_t b[LT_MAX]={0};b[0]='B';b[1]='L';b[2]=1;b[3]=LA_SCOPE;lt_put16(b+4,(uint16_t)n);
    lt_put32(b+p,a->active_card);p+=4;lt_put16(b+p,a->installed);p+=2;
    for(int i=0;i<LA_MISSIONS;i++,p+=4)lt_put32(b+p,a->done[i]);
    b[p++]=a->fighter_wins;b[p++]=a->fighter_champ;b[p++]=a->present;
    if(a->present&LA_PET){memcpy(b+p,a->pet,20);p+=20;}
    if(a->present&LA_NIGHT){for(int i=0;i<NIGHT_RECORD_BYTES;i++)b[p++]=nightRecordByte(&a->night,i);}
    if(a->present&LA_TRAM){memcpy(b+p,a->tram,8);p+=8;}
    if(a->present&LA_WATCH){b[p++]=1;memcpy(b+p,a->watch,WATCH_BOARDS);p+=WATCH_BOARDS;}
    if(p+4!=n)return 0;
    lt_put32(b+p,lt_crc(b,p));memcpy(out,b,n);return (int)n;
}
static inline int la_decode(const uint8_t*b,size_t n,LaArchive*out){
    LaArchive a={0};
    if(n<51||n>LT_MAX||b[0]!='B'||b[1]!='L'||b[2]!=1||b[3]!=LA_SCOPE
       ||lt_get16(b+4)!=n||lt_get32(b+n-4)!=lt_crc(b,n-4))return 0;
    size_t p=6;a.active_card=lt_get32(b+p);p+=4;a.installed=lt_get16(b+p);p+=2;
    for(int i=0;i<LA_MISSIONS;i++,p+=4)a.done[i]=lt_get32(b+p);
    a.fighter_wins=b[p++];a.fighter_champ=b[p++];a.present=b[p++];
    if(la_size(a.present)!=n)return 0;
    if(a.present&LA_PET){memcpy(a.pet,b+p,20);p+=20;}
    if(a.present&LA_NIGHT){
        NightRecord r={0};r.owner=1;
        if(!nightRecordChunk(&r,b+p,NIGHT_RECORD_BYTES,1))return 0;
        a.night=r.progress;p+=NIGHT_RECORD_BYTES;
    }
    if(a.present&LA_TRAM){memcpy(a.tram,b+p,8);p+=8;}
    if(a.present&LA_WATCH){
        WatchRecord r={0};r.owner=1;
        if(!watchRecordChunk(&r,b+p,WATCH_RECORD_BYTES,1))return 0;
        memcpy(a.watch,r.best,WATCH_BOARDS);p+=WATCH_RECORD_BYTES;
    }
    if(p+4!=n||!la_valid(&a))return 0;
    *out=a;return 1;
}
static inline int la_complete(const LtPages*s,LaArchive*out){
    if(!s->total||s->total>LT_PAGES||s->seen!=(1u<<s->total)-1u)return 0;
    size_t n=lt_get16(s->data+4);
    if(lt_page_count(n)!=s->total||(lt_crc(s->data,n-4)&0xfffffu)!=s->group)return 0;
    for(size_t i=n;i<(size_t)s->total*LT_PAYLOAD;i++)if(s->data[i])return 0;
    return la_decode(s->data,n,out);
}
static inline int la_matches(const LaArchive*a,const LtRecord*r){
    uint8_t b[LT_MAX];int n=lt_encode(r,b,sizeof b);
    return n&&lt_get32(b+n-4)==a->active_card;
}
#endif
