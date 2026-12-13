#pragma once
#include <embree4/rtcore.h>
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;
struct V {
    float x,y,z;
    V()=default;
    constexpr V(float a,float b,float c):x(a),y(b),z(c){}
    constexpr V(float a):x(a),y(a),z(a){}
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
    V operator*(float b)const{return {x*b,y*b,z*b};}
    V operator/(float b)const{return *this*(1/b);}
    V operator-()const{return {-x,-y,-z};}
    void operator+=(V b){*this=*this+b;}
};
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline float sat(float a){return max(0.f,min(1.f,a));}
inline float sq(float a){return a*a;}
inline float norm(V a){return sqrtf(dot(a,a));}
inline V unit(V a){return a/sqrtf(1.e-17f+dot(a,a));}
inline V cross(V a,V b){return V(a.y*b.z-b.y*a.z,a.z*b.x-b.z*a.x,a.x*b.y-b.x*a.y);}
inline V mix(V a,V b,float u){return a+(b-a)*u;}
inline float mix(float a,float b,float u){return a+(b-a)*u;}
template<class T> void readn(FILE *f,T *p,size_t n){if(!f||fread(p,sizeof(T),n,f)!=n)throw runtime_error("truncated cache");}
template<class T> vector<T> load(string path){
    vector<T> r(filesystem::file_size(path)/sizeof(T));
    FILE *f=fopen(path.c_str(),"rb");readn(f,r.data(),r.size());fclose(f);return r;
}
struct Tri{int i,j,k;};
struct Mesh{
    int layer;
    vector<V> p,n;
    vector<Tri> tri;
    vector<int> mat;
    vector<float> openness;
};
vector<Mesh> meshes;
RTCDevice dev;
RTCScene scene;
double start=omp_get_wtime();
void attach(RTCScene to,Mesh &m,unsigned id) {
    RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
    rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,m.p.data(),0,sizeof(V),m.p.size()-1);
    rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,m.tri.data(),0,sizeof(Tri),m.tri.size());
    rtcCommitGeometry(g);
    rtcAttachGeometryByID(to,g,id);
    rtcReleaseGeometry(g);
}
void addMeshes(string path,RTCScene to,bool baked=false){
    FILE *f=fopen(path.c_str(),"rb"); if(!f)throw runtime_error(path);
    FILE *ao=baked?fopen("ao","rb"):nullptr;
    int n,t,l;
    while(fread(&n,4,1,f)){
        readn(f,&t,1);readn(f,&l,1);
        int id=meshes.size();
        meshes.emplace_back();
        Mesh &m=meshes.back();m.layer=l;
        m.p.resize(n+1);m.n.resize(n);m.tri.resize(t);m.mat.resize(t);m.openness.resize(n,1.f);
        readn(f,m.p.data(),n);readn(f,m.n.data(),n);readn(f,m.tri.data(),t);readn(f,m.mat.data(),t);
        if(baked)readn(ao,m.openness.data(),n);
        if(to)attach(to,m,id);
    }
    if(ao)fclose(ao);
    fclose(f);
}
void init(bool baked){
    dev=rtcNewDevice("threads=4");
    scene=rtcNewScene(dev);
    addMeshes("fixed",scene,baked);
    rtcCommitScene(scene);
    if(rtcGetDeviceError(dev)!=RTC_ERROR_NONE)throw runtime_error("Embree error");
    cerr<<meshes.size()<<" fixed meshes. Ray tracing ready "<<omp_get_wtime()-start<<"s\n";
}
inline RTCRay ray(V a,V d,float t){
    return {a.x,a.y,a.z,.0002f,d.x,d.y,d.z,0,t,~0u,0,0};
}
inline bool shadow(V p,V d,float dist){
    RTCRay r=ray(p,d,dist);
    rtcOccluded1(scene,&r);
    return r.tfar<0;
}
