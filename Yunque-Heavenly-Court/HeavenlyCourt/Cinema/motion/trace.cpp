#include "surface.h"
struct Sample{V c;float dist;};
RTCScene flames;
vector<V> reference;
int candle;
void animate(){
    if(F<265||F>360)return;
    auto &m=meshes[candle]; auto &p=m.p;
    for(size_t i=0;i+1<p.size();i++){
        V v=reference[i];
        float delta=max(0.f,v.z-reference[i/252*252].z);
        float phase=i/252*5.21f+timeS*8.8f;
        v.x+=delta*delta*5.2f*(.76f+sinf(phase)+.42f*sinf(phase*2.41f));
        v.z+=delta*(.147f*sinf(phase*2.12f)+.057f*sinf(phase*4.2f));
        p[i]=v;
    }
    flames=rtcNewScene(dev);attach(flames,m,candle);rtcCommitScene(flames);
}
Sample trace(float x,float y){
    V d=cam.dir(x,y);
    RTCRayHit h;
    h.ray=ray(cam.o,d,960);
    h.hit.geomID=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&h);
    if(flames)rtcIntersect1(flames,&h);
    if(h.hit.geomID==RTC_INVALID_GEOMETRY_ID)return {air(sky(d),x,y,upper?255:97),960};
    float t=h.ray.tfar;
    V p=cam.o+d*t;
    auto &m=meshes[h.hit.geomID];
    int prim=h.hit.primID;
    Tri a=m.tri[prim];
    int material=m.mat[prim];
    float u=h.hit.u,v=h.hit.v,w=1-u-v;
    V ng=unit(V(h.hit.Ng_x,h.hit.Ng_y,h.hit.Ng_z));
    if(dot(ng,d)>0)ng=-ng;
    V n=ng;
    if(material&65536){
        n=unit(m.n[a.i]*w+m.n[a.j]*u+m.n[a.k]*v);
        if(dot(n,ng)<0)n=-n;
        if(dot(n,d)>.02f)n=ng;
    }
    float ao=m.openness[a.i]*w+m.openness[a.j]*u+m.openness[a.k]*v;
    V c=shade(p,n,ng,d,m.layer,material&65535,ao);
    return {air(c,x,y,t),t};
}
void setup(int f){
    F=f;upper=F>360;timeS=(F-1)/24.f;cam=cams[F-1];
    local.clear();
    int count=lamps.size()/720;
    for(int j=0;j<count;j++){
        Lamp b=lamps[(f-1)*count+j];
        if((b.p.y>70)==upper&&b.p.z<35&& (F<265||F>360||b.p.y>34)) local.push_back(b);
    }
    animate();
    buildAir();
}
int main(int argc,char**argv){
    if(argc<6){cerr<<"trace W H samples output_folder frames...\n";return 1;}
    W=atoi(argv[1]);H=atoi(argv[2]);S=atoi(argv[3]);
    filesystem::create_directories(argv[4]);
    init(true);
    candle=meshes.size();
    addMeshes("candles",nullptr);
    reference=meshes[candle].p;
    palette();
    mt19937 mt(8112);
    for(auto &z:table)for(auto &y:z)for(auto &x:y)x=mt()*(1.f/4294967296.f);
    vector<Sample> frame(W*H);
    for(int a=5;a<argc;a++){
        int f=atoi(argv[a]);assert(f>=1&&f<=720);
        string name=string(argv[4])+"/"+to_string(f)+".rgbz";
        if(filesystem::exists(name)&&filesystem::file_size(name)==frame.size()*sizeof(Sample))continue;
        double t0=omp_get_wtime();
        setup(f);
        double t1=omp_get_wtime();
        #pragma omp parallel for schedule(dynamic,4)
        for(int y=0;y<H;y++)for(int x=0;x<W;x++){
            V col(0);
            float dist=1.e6f;
            for(int i=0;i<S;i++){
                constexpr float xs[]={.125,.625,.375,.875},ys[]={.375,.125,.875,.625};
                int k=S==2?(i*2+(f%2)):i;
                float ox=S==1?.5f:xs[k],oy=S==1?.5f:ys[k];
                auto s=trace(x+ox,y+oy);
                col+=s.c;
                dist=min(dist,s.dist);
            }
            frame[y*W+x]={col/float(S),dist};
        }
        if(flames){rtcReleaseScene(flames);flames=nullptr;}
        FILE* file=fopen(name.c_str(),"wb");assert(file);
        assert(fwrite(frame.data(),sizeof(Sample),frame.size(),file)==frame.size());
        fclose(file);
        if(f%12==0||a<10)cerr<<"F "<<f<<" setup "<<t1-t0<<" total "<<omp_get_wtime()-t0<<" cumulative "<<omp_get_wtime()-start<<"s\n";
    }
}
