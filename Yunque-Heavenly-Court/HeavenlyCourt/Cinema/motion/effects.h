#pragma once
#include "surface.h"
struct Sample{V c;float dist;};
struct Flake{V p;float r;};
vector<Sample> src;
vector<V> col,filmed,smoothed,glints;
vector<V> wind=load<V>("drift"),tips=load<V>("incense");
vector<Flake> crystals[7];
struct Formation{
    int count,n,t,first;
    long offset;
    vector<Tri> faces;
    vector<int> mat;
    void read(FILE *f,int start,int stop){
        first=start;
        readn(f,&count,1);readn(f,&n,1);readn(f,&t,1);
        faces.resize(t);mat.resize(t);
        readn(f,faces.data(),t);readn(f,mat.data(),t);
        offset=ftell(f);fseek(f,offset+long(stop-start+1)*count*n*sizeof(V),SEEK_SET);
    }
} groups[2];
FILE *birds;
inline int pixel(int x,int y){
    return clamp(y,0,H-1)*W+clamp(x,0,W-1);
}
void cranes(){
    auto &g=groups[F>=529];
    auto readTime=[&](int f){
        vector<V> data(g.count*g.n);
        fseek(birds,g.offset+long(f-g.first)*g.count*g.n*sizeof(V),SEEK_SET);
        readn(birds,data.data(),data.size());
        return data;
    };
    auto prev=readTime(max(g.first,F-1)), next=readTime(min(F+1,g.first==361?528:720));
    auto now=readTime(F);
    vector<vector<V>> close(g.count);
    auto scene2=rtcNewScene(dev);
    meshes.clear();meshes.resize(g.count);
    vector<array<int,4>> bounds;
    for(int b=0;b<g.count;b++){
        auto &m=meshes[b];
        m.p.resize(g.n+1);
        close[b].resize(g.n+1);
        int x0=W,y0=H,x1=0,y1=0;
        for(int k=0;k<g.n;k++){
            int index=b*g.n+k;
            V travel=(next[index]-prev[index])*.12f;
            m.p[k]=now[index]-travel;close[b][k]=now[index]+travel;
            auto p=cam.project(now[index]);
            if(p.z<.1)continue;
            x0=min(x0,int(p.x)-9);y0=min(y0,int(p.y)-9);
            x1=max(x1,int(p.x)+10);y1=max(y1,int(p.y)+10);
        }
        if(x1<=0||y1<=0||x0>=W||y0>=H)continue;
        bounds.push_back({max(0,x0),max(0,y0),min(W,x1),min(H,y1)});
        m.tri=g.faces;
        auto geom=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
        rtcSetGeometryTimeStepCount(geom,2);
        rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,m.p.data(),0,sizeof(V),g.n);
        rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_VERTEX,1,RTC_FORMAT_FLOAT3,close[b].data(),0,sizeof(V),g.n);
        rtcSetSharedGeometryBuffer(geom,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,m.tri.data(),0,sizeof(Tri),g.t);
        rtcCommitGeometry(geom);
        rtcAttachGeometryByID(scene2,geom,b);
        rtcReleaseGeometry(geom);
    }
    rtcCommitScene(scene2);
    int seen=0;
    vector<uint8_t> hit(W*H);
    for(auto [x0,y0,x1,y1]:bounds)
    for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){
        int i=y*W+x;
        if(hit[i])continue;
        hit[i]=1;
        V c(0);int covered=0;
        for(int k=0;k<18;k++){
            float px=x+(k%3+.5f)/3,py=y+((k/3)%3+.5f)/3;
            V d=cam.dir(px,py);
            RTCRayHit h;h.ray=ray(cam.o,d,src[i].dist);h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
            h.ray.time=((k*7)%18+.5f)/18.f;
            rtcIntersect1(scene2,&h);
            if(h.hit.geomID==RTC_INVALID_GEOMETRY_ID){c+=col[i];continue;}
            V n=unit(V(h.hit.Ng_x,h.hit.Ng_y,h.hit.Ng_z));if(dot(n,d)>0)n=-n;
            V base=paint[paint.size()-3+g.mat[h.hit.primID]].base;
            V rgb=base*(V(.35f,.46f,.62f)+V(1.36f,1.03f,.68f)*(.44f*sat(n.z)+.85f*sat(dot(n,sun))+.28f*fabsf(dot(n,sun))));
            float q=expf(-.0032f*h.ray.tfar);
            c+=mix(V(.65f,.75f,.81f),rgb,q);covered++;
        }
        if(covered){col[i]=c/18;seen++;}
    }
    rtcReleaseScene(scene2);
    if(F%8==0)cerr<<"cranes "<<F<<" pixels "<<seen<<"\n";
}
// A small camera-aligned extinction kernel for the projected solid angle
// of a flake or a plume parcel. Test each tap against the 3D depth buffer.
void splat(V p,float radius,float opacity,V color){
    int x0=max(0,int(p.x-radius)),x1=min(W,int(p.x+radius+1));
    int y0=max(0,int(p.y-radius)),y1=min(H,int(p.y+radius+1));
    float rr=1/(radius*radius);
    for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){
        int i=y*W+x;
        float filter=1-(sq(x+.5f-p.x)+sq(y+.5f-p.y))*rr;
        if(p.z>src[i].dist||filter<=0)continue;
        col[i]=mix(col[i],color,opacity*filter*filter);
    }
}
void snow(){
    int drawn=0;
    for(int k=0;k<7;k++){
        V delta=wind[(F-1)*7+k];
        V movement=(wind[F*7+k]-delta)*.48f;
        for(Flake b:crystals[k]){
            V q=b.p+delta;
            V p=cam.project(q);
            if(p.z<.72f||p.z>66||p.x< -25||p.x>W+25||p.y< -25||p.y>H+25)continue;
            float radius=b.r*cam.foc*W/p.z;
            if(radius<.066f)continue;
            V step=cam.project(q+movement)-p;
            float size=sqrtf(sq(radius*1.44f)+sq(cam.blur(p.z)*1.35f)+.64f);
            float alpha=min(.88f,sq(radius/size)*1.94f)*(.98f-.009f*p.z);
            p.z=norm(q-cam.o);
            int taps=clamp(int(norm(step)/size)+1,1,7);
            V snowcolor=V(1.13f,1.34f,1.58f)*(.82f+.22f*sinf(q.x*.71f+q.y+k*4+timeS*4));
            if(src[pixel(int(p.x),int(p.y))].dist>p.z&&alpha>.09f)drawn++;
            for(int j=0;j<taps;j++)splat(p+step*((j+.5f)/taps-.5f),size,alpha/taps,snowcolor);
        }
    }
    if(F%24==0)cerr<<"snow "<<F<<" flakes "<<drawn<<"\n";
}
void incense(){
    for(int j=0;j<3;j++)for(int k=0;k<290;k++){
        float u=(k+.25f)/290;
        float phase=timeS*3.32f-u*12.1f+j*2;
        float ripple=sinf(phase*1.217f+2.22f*u);
        float x=.19f*u*u+u*(.071f*sinf(phase+.7f*ripple)+.032f*sinf(phase*2.16f+.61f)+.013f*ripple);
        float y=u*(.048f*cosf(phase*1.4f)+.034f*sinf(phase+2*j))+.085f*u*u;
        V q=tips[j]+V(x,y,u*.57f+.006f);
        auto p=cam.project(q);
        float sz=(.0037f+.043f*u*(1+.32f*sinf(phase*1.62f)))*cam.foc*W/p.z;
        p.z=norm(q-cam.o);
        float fade=sq(1-u)*(.181f+.033f*ripple)/(.83f+9*u);
        splat(p,sz,fade,V(.74f,.814f,.924f));
        splat(p,sz*.49f,fade*.69f,V(.92f,.984f,1.12f));
    }
}
