// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// M1a step 2 live binder probe (disposable). Links the platform
// /system/lib64/libbinder_ndk.so directly (no NDK stub): declares the two
// helpers NDK headers omit (startThreadPool/getService) locally.
// Flow: resolve codes once from framework.jar -> getFocusedRootTaskInfo
// (raw reply int-scan) -> registerTaskStackListener ->
// registerTaskFpsCallback -> observe callbacks for SECONDS (default 15s),
// then unregister both. Never caches codes across process starts.
//
// NOTE (measured): AIBinder_prepareTransaction on a *remote* service binder
// returns STATUS_INVALID_OPERATION (-38) because the remote object has no
// NDK class. Standard workaround (android-binder crate): associate a class
// carrying the *service* descriptor with the binder, then prepare works and
// writes the correct interface token. Callbacks host Bn classes with their
// own descriptors; libbinder_ndk strips the token before onTransact.
#define _GNU_SOURCE
#include <android/binder_ibinder.h>
#include <android/binder_parcel.h>
#include <android/binder_status.h>
#include <errno.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

extern void ABinderProcess_startThreadPool(void);
extern AIBinder* AServiceManager_getService(const char*);
extern bool AIBinder_associateClass(AIBinder* binder, const AIBinder_Class* clazz);

extern int fps_resolve_codes(const char *jar, int32_t *codes, int n_codes);

static volatile sig_atomic_t stop_flag;
static void on_sig(int s){(void)s; stop_flag=1;}

enum { I_WIN_REG=0,I_WIN_UNREG=1,I_ATM_REG=2,I_ATM_UNREG=3,I_ATM_FOC=4,I_CB_FPS=5,I_CB_FOCUS=6,I_CB_FRONT=7 };
static int32_t C[8];

static long long now_ms(void){
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC,&ts);
    return (long long)ts.tv_sec*1000+ts.tv_nsec/1000000;
}

// Written on binder threads, read on the main thread: _Atomic (plain
// volatile would be a C data race / UB). The Rust callbacks instead
// use a channel and atomics; see docs/research/fps.md.
static _Atomic int fps_count; static _Atomic float fps_last; static _Atomic long long fps_last_t;
static _Atomic int focus_count; static _Atomic int focus_last_task; static _Atomic int focus_last_val;
static _Atomic int unk_count; static _Atomic int front_count;
static AIBinder_Class* fps_class; static AIBinder_Class* stack_class;
static AIBinder_Class* atm_class; static AIBinder_Class* win_class;

static binder_status_t fps_dummy_on_transact(AIBinder* b, transaction_code_t code, const AParcel* in, AParcel* out){
    (void)b;(void)code;(void)in;(void)out; return STATUS_OK;
}
static binder_status_t fps_on_transact(AIBinder* b, transaction_code_t code, const AParcel* in, AParcel* out){
    (void)b;(void)out;
    if((int32_t)code==C[I_CB_FPS]){
        float f=0; binder_status_t st=AParcel_readFloat(in,&f);
        if(st==STATUS_OK){ long long t=now_ms(); fps_count++; fps_last=f; fps_last_t=t;
            fprintf(stderr,"[cb] onFpsReported fps=%.3f read=%d t=%lld\n",f,(int)st,t); }
        else fprintf(stderr,"[cb] onFpsReported READ FAILED st=%d (not counted)\n",(int)st);
        fflush(stderr);
    } else { unk_count++; fprintf(stderr,"[cb] fpsCb unknown code=%u\n",(unsigned)code); fflush(stderr); }
    return STATUS_OK;
}
static binder_status_t stack_on_transact(AIBinder* b, transaction_code_t code, const AParcel* in, AParcel* out){
    (void)b;(void)out;
    if((int32_t)code==C[I_CB_FOCUS]){
        int32_t tid=0; bool foc=false;
        binder_status_t s1=AParcel_readInt32(in,&tid), s2=AParcel_readBool(in,&foc);
        if(s1==STATUS_OK && s2==STATUS_OK){ focus_count++; focus_last_task=tid; focus_last_val=foc; }
        else fprintf(stderr,"[cb] onTaskFocusChanged READ FAILED st=%d/%d (not counted)\n",(int)s1,(int)s2);
        fprintf(stderr,"[cb] onTaskFocusChanged task=%d focused=%d read=%d/%d t=%lld\n",tid,(int)foc,(int)s1,(int)s2,(long long)now_ms()); fflush(stderr);
    } else if((int32_t)code==C[I_CB_FRONT]){
        front_count++; fprintf(stderr,"[cb] onTaskMovedToFront (payload not parsed) t=%lld\n",(long long)now_ms()); fflush(stderr);
    } else { unk_count++; fprintf(stderr,"[cb] stackCb code=%u (ignored)\n",(unsigned)code); fflush(stderr); }
    return STATUS_OK;
}
static void* noop_create(void* a){(void)a; return NULL;}
static void noop_destroy(void* u){(void)u;}

static int transact2(AIBinder* svc, uint32_t code, int32_t tid, AIBinder* binder_arg, const char* what){
    AParcel* in=NULL; binder_status_t st=AIBinder_prepareTransaction(svc,&in);
    if(st!=STATUS_OK||!in){ fprintf(stderr,"[probe] %s prepare st=%d\n",what,(int)st); return -1; }
    if(tid!=INT32_MIN){ st=AParcel_writeInt32(in,tid); if(st!=STATUS_OK){ fprintf(stderr,"[probe] %s writeInt st=%d\n",what,(int)st); AParcel_delete(in); return -1; } }
    if(binder_arg){ st=AParcel_writeStrongBinder(in,binder_arg); if(st!=STATUS_OK){ fprintf(stderr,"[probe] %s writeBinder st=%d\n",what,(int)st); AParcel_delete(in); return -1; } }
    AParcel* out=NULL; st=AIBinder_transact(svc,code,&in,&out,0);
    int ex=-999, exc=-999;
    if(st!=STATUS_OK){ fprintf(stderr,"[probe] %s transact st=%d\n",what,(int)st); if(out) AParcel_delete(out); return -2; }
    if(out){
        AStatus* s=NULL; binder_status_t rst=AParcel_readStatusHeader(out,&s);
        if(rst==STATUS_OK&&s){ ex=AStatus_getExceptionCode(s); exc=AStatus_isOk(s)?0:1; fprintf(stderr,"[probe] %s status=%d ex=%d msg=%s\n",what,(int)rst,ex,AStatus_getMessage(s)); AStatus_delete(s); }
        else fprintf(stderr,"[probe] %s no-status-header rst=%d\n",what,(int)rst);
        AParcel_delete(out);
    }
    fprintf(stderr,"[probe] %s ex=%d ok=%d\n",what,ex,exc==0); fflush(stderr);
    return exc==0?0:-3;
}

static int focus_probe(AIBinder* atm, int32_t* out_task){
    AParcel* in=NULL; binder_status_t st=AIBinder_prepareTransaction(atm,&in);
    if(st!=STATUS_OK||!in){ fprintf(stderr,"[probe] getFocused prepare st=%d\n",(int)st); return -1; }
    AParcel* out=NULL; st=AIBinder_transact(atm,(uint32_t)C[I_ATM_FOC],&in,&out,0);
    if(st!=STATUS_OK||!out){ fprintf(stderr,"[probe] getFocused transact st=%d\n",(int)st); if(out)AParcel_delete(out); return -1; }
    AStatus* s=NULL; binder_status_t rst=AParcel_readStatusHeader(out,&s);
    int ex=s?AStatus_getExceptionCode(s):-999;
    fprintf(stderr,"[probe] getFocused statusHeader=%d ex=%d msg=%s\n",(int)rst,ex,s?AStatus_getMessage(s):"?");
    if(s) AStatus_delete(s);
    if(rst!=STATUS_OK||ex!=0){ AParcel_delete(out); return -2; }
    int32_t pos=AParcel_getDataPosition(out), size=AParcel_getDataSize(out);
    int32_t avail=size-pos;
    fprintf(stderr,"[probe] getFocused reply pos=%d size=%d avail=%d\n",pos,size,avail); fflush(stderr);
    int nints=avail/4; if(nints>64) nints=64;
    int32_t vals[64]; int got=0;
    AParcel_setDataPosition(out,pos);
    for(int i=0;i<nints;i++){ int32_t v=0; if(AParcel_readInt32(out,&v)!=STATUS_OK) break; vals[got++]=v; }
    fprintf(stderr,"[probe] getFocused ints:");
    for(int i=0;i<got;i++) fprintf(stderr," [%d]=%d",i,vals[i]);
    fprintf(stderr,"\n"); fflush(stderr);
    /* RootTaskInfo layout (A16 Java writeToParcel): presence(1), then
       super=TaskInfo begins with taskId in the *second* parcelable block.
       Observed ints: [0]=1 presence, [1]=1,[2]=0,[3]=0,[4]=1224,[5]=2176 Rect,
       [6]=1 childTaskIds present, [7]=taskId (14965), [8]=1 childTaskNames...,
       then nested dup, then TaskInfo proper [42]=taskId [43]=uid.
       Robust seed: value that occurs twice in first 48 ints (both blocks). */
    *out_task=-1;
    for(int i=6;i<got&&i<48;i++){
        int c=0; for(int j=0;j<got&&j<48;j++) if(vals[j]==vals[i]) c++;
        if(c>=2 && vals[i]>1){ *out_task=vals[i]; break; }
    }
    if(*out_task<0) for(int i=0;i<got;i++) if(vals[i]>1&&vals[i]<100000){ *out_task=vals[i]; break; }
    AParcel_delete(out);
    return 0;
}

int main(int argc,char**argv){
    int seconds = argc>1?atoi(argv[1]):15;
    if(seconds<1) seconds=15;
    C[0]=C[1]=C[2]=C[3]=C[4]=C[5]=C[6]=C[7]=-1;
    int rc=fps_resolve_codes("/system/framework/framework.jar",C,8);
    if(rc!=0){ fprintf(stderr,"[probe] resolve rc=%d\n",rc); return 1; }
    fprintf(stderr,"[probe] codes winReg=%d winUnreg=%d atmReg=%d atmUnreg=%d atmFoc=%d cbFps=%d cbFocus=%d cbFront=%d\n",
      C[0],C[1],C[2],C[3],C[4],C[5],C[6],C[7]); fflush(stderr);

    ABinderProcess_startThreadPool();
    fprintf(stderr,"[probe] binder thread pool started\n");

    AIBinder* atm=AServiceManager_getService("activity_task");
    AIBinder* win=AServiceManager_getService("window");
    fprintf(stderr,"[probe] atm=%p win=%p\n",(void*)atm,(void*)win);
    if(!atm||!win) return 2;

    atm_class=AIBinder_Class_define("android.app.IActivityTaskManager",noop_create,noop_destroy,fps_dummy_on_transact);
    win_class=AIBinder_Class_define("android.view.IWindowManager",noop_create,noop_destroy,fps_dummy_on_transact);
    bool a1=AIBinder_associateClass(atm,atm_class);
    bool a2=AIBinder_associateClass(win,win_class);
    fprintf(stderr,"[probe] associate atm=%d win=%d\n",(int)a1,(int)a2); fflush(stderr);

    int32_t seed=-1;
    int frc=focus_probe(atm,&seed);
    fprintf(stderr,"[probe] getFocused rc=%d seedCandidate=%d\n",frc,(int)seed); fflush(stderr);

    struct sigaction sa; memset(&sa,0,sizeof(sa)); sa.sa_handler=on_sig; sigaction(SIGINT,&sa,NULL); sigaction(SIGTERM,&sa,NULL);

    fps_class=AIBinder_Class_define("android.window.ITaskFpsCallback",noop_create,noop_destroy,fps_on_transact);
    stack_class=AIBinder_Class_define("android.app.ITaskStackListener",noop_create,noop_destroy,stack_on_transact);
    AIBinder* fps_cb=AIBinder_new(fps_class,NULL);
    AIBinder* stack_cb=AIBinder_new(stack_class,NULL);
    fprintf(stderr,"[probe] cb fps=%p stack=%p\n",(void*)fps_cb,(void*)stack_cb);

    int r1=transact2(atm,(uint32_t)C[I_ATM_REG],INT32_MIN,stack_cb,"registerTaskStackListener");
    fprintf(stderr,"[probe] registerStack rc=%d\n",r1); fflush(stderr);

    int r2=-99;
    if(seed>0) r2=transact2(win,(uint32_t)C[I_WIN_REG],seed,fps_cb,"registerTaskFpsCallback(seed)");
    else fprintf(stderr,"[probe] NO seed task: skipping fps register\n");
    fprintf(stderr,"[probe] registerFps rc=%d\n",r2); fflush(stderr);

    long long t0=now_ms();
    int cur_task = seed;
    while(!stop_flag && now_ms()-t0 < (long long)seconds*1000){
        struct timespec ts={0,200*1000*1000}; nanosleep(&ts,NULL);
        int fc=atomic_load(&focus_count), flv=atomic_load(&focus_last_val), flt=atomic_load(&focus_last_task);
        if(fc>0 && flv==1 && flt!=cur_task && flt>0){
            int nt=flt;
            fprintf(stderr,"[probe] focus switch %d -> %d; re-register fps\n",cur_task,nt); fflush(stderr);
            transact2(win,(uint32_t)C[I_WIN_UNREG],INT32_MIN,fps_cb,"unregisterTaskFpsCallback(switch)");
            transact2(win,(uint32_t)C[I_WIN_REG],nt,fps_cb,"registerTaskFpsCallback(switch)");
            cur_task=nt;
        }
    }
    fprintf(stderr,"[probe] observe done fpsCount=%d last=%f focusCount=%d unk=%d front=%d\n",
      atomic_load(&fps_count),(double)atomic_load(&fps_last),atomic_load(&focus_count),atomic_load(&unk_count),atomic_load(&front_count)); fflush(stderr);

    if(seed>0) transact2(win,(uint32_t)C[I_WIN_UNREG],INT32_MIN,fps_cb,"unregisterTaskFpsCallback");
    transact2(atm,(uint32_t)C[I_ATM_UNREG],INT32_MIN,stack_cb,"unregisterTaskStackListener");
    {
        AIBinder* bad=AIBinder_new(fps_class,NULL);
        int rb=transact2(win,(uint32_t)C[I_WIN_REG],2147483647,bad,"registerTaskFpsCallback(invalid)");
        fprintf(stderr,"[probe] invalidTask rc=%d (expect ex=-3 IllegalArgument)\n",rb); fflush(stderr);
    }
    fprintf(stderr,"[probe] DONE sec=%d\n",seconds); fflush(stderr);
    return 0;
}
