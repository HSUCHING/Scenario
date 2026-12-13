#pragma once
#include "scene.h"
int W,H,F,S;
bool upper;
float timeS;
struct Cam{
    V o,x,y,z;
    float foc,shift,focus,fstop;
    V dir(float u,float v)const{
        return unit(z*foc+x*(u/W-.5f)+y*((H*.5f-v)/W+shift));
    }
    V project(V p)const{
        V r=p-o;
        float d=dot(r,z),s=foc*W/d;
        return V(W*.5f+dot(r,x)*s,H*.5f+shift*W-dot(r,y)*s,d);
    }
    float blur(float d)const{
        return W*.018f*foc*foc/fstop*fabsf(1/d-1/focus);
    }
} cam;
struct Domain{V p,r;};
vector<Domain> boxes=load<Domain>("clouds");
vector<Cam> cams=load<Cam>("cameras");
V sun=unit(V(.715,.462,.525));
float table[64][64][64];
inline float noise(V p){
    int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);
    float dx=p.x-x,dy=p.y-y,dz=p.z-z;
    dx=dx*dx*(3-2*dx);dy=dy*dy*(3-2*dy);dz=dz*dz*(3-2*dz);
    int x1=(x+1)&63,y1=(y+1)&63,z1=(z+1)&63;
    x&=63;y&=63;z&=63;
    auto tap=[&](int k,int j){return mix(table[k][j][x],table[k][j][x1],dx);};
    return mix(mix(tap(z,y),tap(z,y1),dy),mix(tap(z1,y),tap(z1,y1),dy),dz);
}
float clouds(V p){
    return noise(p)*.55f+noise(p*2.09f)*.26f+noise(p*4.35f)*.13f+noise(p*8.6f)*.06f;
}
inline V sky(V d){
    float z=sat(d.z);
    V c=upper?mix({1.55f,1.46f,1.37f},{.076f,.25f,.534f},sqrtf(z)):
              mix({1.7f,1.84f,1.96f},{.27f,.51f,.81f},sqrtf(z));
    V p=d*(3.1f/(z+.14f))+V(timeS*-.062f,0,2.6f);
    float v=clouds(p*1.7f);
    float l=sat(dot(sun,d));
    float back=sat(dot(d,unit(V(.07f,.72f,.71f))));
    V haze=upper?V(1.8f,1.65f,1.43f):V(1.3f,1.42f,1.58f);
    c=mix(c,haze*(.6f+v),sat(4.5f*(v-.476f)));
    if(upper)c+=V(1,.735f,.415f)*(1.43f*powf(back,52.f)+powf(l,15.f)*1.2f+powf(l,125.f)*6.f);
    return c;
}
// Build cumulative scattering on camera rays. A surface samples this field
// at its true hit distance, so it can pass in front of or through the fog.
struct Mist{V add;float trans;};
constexpr int STEPS=76;
int GW,GH,stride=4;
vector<Mist> fog;
float ds[STEPS];
float metric(float f){return (upper?0.066f:.016f)*f*f;}
void buildAir(){
    GW=(W+stride-1)/stride+1;GH=(H+stride-1)/stride+1;
    fog.resize(GW*GH*STEPS);
    for(int i=0;i<STEPS;i++) ds[i]=metric(i);
    vector<Domain> dom;
    for(auto b:boxes)if((b.p.y>85)==upper){
        b.r=V(1/b.r.x,1/b.r.y,1/b.r.z);
        dom.push_back(b);
    }
    #pragma omp parallel for schedule(dynamic,1)
    for(int y=0;y<GH;y++)for(int x=0;x<GW;x++){
        auto base=&fog[(y*GW+x)*STEPS];
        V d=cam.dir(x*stride,y*stride);
        float lum=sat(dot(sun,d));
        V scatter=upper?mix(V(.38f,.49f,.68f),V(1.22f,.98f,.86f),lum*lum):V(.40f,.52f,.68f);
        V sum(0);
        float a=1;
        base[0]={sum,a};
        int lo[40],hi[40],num=0;Domain active[40];
        for(auto b:dom){
            V q=(cam.o-b.p)*b.r,w=d*b.r;
            float A=dot(w,w),B=dot(q,w),C=dot(q,q)-1,delta=B*B-A*C;
            if(delta<=0||-B+sqrtf(delta)<=0)continue;
            float t1=(-B-sqrtf(delta))/A,t2=(-B+sqrtf(delta))/A;
            lo[num]=lower_bound(ds,ds+STEPS,t1)-ds;
            hi[num]=lower_bound(ds,ds+STEPS,t2)-ds;
            active[num++]=b;
        }
        for(int i=1;i<STEPS;i++){
            float dd=ds[i]-ds[i-1],t=ds[i]-dd*.5f;
            V p=cam.o+d*t;
            float envelope=0;
            for(int b=0;b<num;b++)if(i>=lo[b]&&i<=hi[b]){
                V u=(p-active[b].p)*active[b].r;
                envelope=max(envelope,1-dot(u,u));
            }
            float rho=upper?.00072f:.0052f;
            V col=scatter;
            if(envelope>.001f){
                float speed=upper?2.85f:1.08f;
                V u=(p-V(timeS*speed,timeS*.42f,0))*(upper?.089f:.31f);
                u.z*=1.46f;
                float f=clouds(u);
                float m=sat((f-.545f+envelope*.179f)*4.6f)*sat(envelope*3.1f);
                float ext=m*(upper?.032f:.088f);
                V light=upper?mix({.42f,.52f,.67f},{2.18f,1.86f,1.48f},sat(1.22f-f*1.3f+.4f*lum)):V(.73f,.88f,1.1f);
                col=mix(scatter,light,ext/(rho+ext));
                rho+=ext;
            }
            float alpha=1-expf(-rho*dd);
            sum+=col*(a*alpha);a*=1-alpha;
            base[i]={sum,a};
        }
    }
}
inline V air(V c,float x,float y,float t){
    float f=min(STEPS-1.001f,sqrtf(t/(upper?.066f:.016f)));
    x/=stride;y/=stride;
    int ix=x,iy=y,iz=f;
    float tx=x-ix,ty=y-iy,tz=f-iz;
    auto g=[&](int k){auto a=fog.data()+((iy*GW+ix+k)*STEPS+iz);
        return mix(a[0].add+c*a[0].trans,a[1].add+c*a[1].trans,tz);};
    return mix(mix(g(0),g(1),tx),mix(g(GW),g(GW+1),tx),ty);
}
