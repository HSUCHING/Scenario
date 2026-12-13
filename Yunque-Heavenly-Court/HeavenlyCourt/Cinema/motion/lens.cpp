#include "effects.h"
float luma(V c){return dot(c,V(.2126f,.7152f,.0722f));}
float tonemap(float v){
    v=max(0.f,v);
    return sat((v*(2.51f*v+.03f))/(v*(2.43f*v+.59f)+.14f));
}
// Screen-space contact at short radii for the altar and architectural joints.
void contact(){
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int i=y*W+x;
        col[i]=src[i].c;
        float z=src[i].dist,occ=0;
        if(z>260)continue;
        for(auto r:{2,5,11,19}){
            float a=r*z/(W*cam.foc);
            auto h=[&](int u,int v){
                float dz=(z-src[pixel(x+u,y+v)].dist)/a;
                return dz<0?max(-1.f,dz):min(1.f,dz)*sat(1.15f-.145f*dz);
            };
            int q=int(r*.707f+.5f);
            occ+=sat(h(r,0)+h(-r,0)) + sat(h(0,r)+h(0,-r))
                +sat(h(q,q)+h(-q,-q))+sat(h(q,-q)+h(-q,q));
        }
        col[i]=col[i]*(1-.035f*occ);
    }
}
V line(const vector<V>& pic,float x,float y){
    x=clamp(x,0.f,W-1.01f);y=clamp(y,0.f,H-1.01f);
    int xi=x,yi=y,i=yi*W+xi;
    return mix(mix(pic[i],pic[i+1],x-xi),mix(pic[i+W],pic[i+W+1],x-xi),y-yi);
}
void optics(){
    V disk[48];int j=0;
    for(auto &d:disk){
        float r=sqrtf((j+.5f)/48),phi=2.399963f*j++;d={cosf(phi)*r,sinf(phi)*r,0};
    }
    bool cut=(F==1||F==121||F==265||F==361||F==529);
    Cam previous=cams[F-1+(cut?1:-1)];
    #pragma omp parallel for schedule(dynamic,8)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int i=y*W+x;
        float z=src[i].dist;
        V d=cam.dir(x+.5f,y+.5f);
        float coc=min(13.f,cam.blur(z*dot(d,cam.z))*(F>=265&&F<=360?1.81f:1.19f));
        V mv=previous.project(cam.o+d*z)-V(x+.5f,y+.5f,0);
        mv.z=0;
        V sum=col[i];float w=1;
        if(coc>.62f){
            for(auto o:disk){
                int a=pixel(roundf(x+o.x*coc),roundf(y+o.y*coc));
                float wt=(src[a].dist<z*.75f?.015f:1.f);
                sum+=col[a]*wt;w+=wt;
            }
        }else if(dot(mv,mv)>.75f){
            // 0.48 of a frame, centred on the camera sample.
            for(float q:{-.225f,-.105f,.105f,.225f}){
                sum+=line(col,x+q*mv.x,y+q*mv.y);w+=1;
            }
        }
        filmed[i]=sum/w;
    }
}
void glow(){
    int w=W/4,h=H/4;
    vector<V> a(w*h),b(w*h),near(w*h);
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        V c=filmed[y*W+x];
        a[y/4*w+x/4]+=c*(sat((luma(c)-.355f)*1.28f)/16.f);
    }
    for(int k:{1,2,5,7}){
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            V s(0);
            for(int j=-k;j<=k;j++)s+=a[y*w+clamp(x+j,0,w-1)];
            b[y*w+x]=s/(2*k+1);
        }
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            V s(0);
            for(int j=-k;j<=k;j++)s+=b[clamp(y+j,0,h-1)*w+x];
            a[y*w+x]=s/(2*k+1);
        }
        if(k==2)near=a;
    }
    for(int i=0;i<w*h;i++)a[i]=a[i]*.071f+near[i]*.16f;
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        float u=clamp(x*.25f-.375f,0.f,w-1.001f),v=clamp(y*.25f-.375f,0.f,h-1.001f);
        int j=int(v)*w+int(u);
        glints[y*W+x]=mix(mix(a[j],a[j+1],u-int(u)),mix(a[j+w],a[j+w+1],u-int(u)),v-int(v));
    }
}
void stock(){
    vector<uint8_t> raw(W*H*3);
    float exposure=upper?.49f:(F<=264?.465f:.45f);
    float fade=min(sat(F/12.f),sat((720-F)/20.f));
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int i=y*W+x;
        float r=sq((x+.5f)/W-.5f)+sq((y+.5f)/H-.5f)*.61f;
        V c=(filmed[i]+glints[i]*V(1.06f,.923f,.728f))*(exposure*(1.04f-r*.78f));
        float desat=sat((luma(c)-.52f)*.55f)*.18f;
        c=mix(c,V(luma(c)),.087f+desat);
        unsigned v=unsigned(i)*71181323u+unsigned(F)*3178731u;
        v^=v>>15;v*=0x7feb352du;v^=v>>16;
        float grain=((v&255)/255.f-.5f)*2.45f;
        auto encode=[&](float z,float toe){
            float value=powf(tonemap(z),.469f);
            return uint8_t(clamp((toe+value*248.f+grain)*fade+.5f,0.f,255.f));
        };
        raw[3*i]=encode(c.x,4.7f);raw[3*i+1]=encode(c.y,6.2f);raw[3*i+2]=encode(c.z,9.6f);
    }
    if(fwrite(raw.data(),1,raw.size(),stdout)!=raw.size())throw runtime_error("write failed");
}
int main(int argc,char**argv){
    if(argc<5){cerr<<"lens W H folder frames... > raw.rgb\n";return 1;}
    W=atoi(argv[1]);H=atoi(argv[2]);
    assert(W%4==0&&H%4==0);
    dev=rtcNewDevice("threads=2");
    palette();
    for(int i=0;i<7;i++)crystals[i]=load<Flake>("snow"+to_string(i));
    birds=fopen("birds","rb");assert(birds);
    groups[0].read(birds,361,528);groups[1].read(birds,529,720);
    col.resize(W*H);filmed.resize(W*H);glints.resize(W*H);
    for(int k=4;k<argc;k++){
        F=atoi(argv[k]);timeS=(F-1)/24.f;upper=F>360;cam=cams[F-1];
        string filename=string(argv[3])+"/"+to_string(F)+".rgbz";
        src=load<Sample>(filename);
        assert(src.size()==size_t(W*H));
        contact();
        if(upper)cranes();
        optics();
        col.swap(filmed);
        if(!upper)snow();
        if(F>=265&&F<=360)incense();
        col.swap(filmed);
        glow();stock();
        if(F%48==0)cerr<<"lens "<<F<<" elapsed "<<omp_get_wtime()-start<<"s\n";
    }
}
