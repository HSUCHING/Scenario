#pragma once
#include "air.h"
struct Surface{
    V base;
    float rough,metal,glow,scale;
};
struct Lamp{V p;float power;};
vector<Lamp> lamps=load<Lamp>("lamps"),local;
vector<Surface> paint;
void palette(){
    // Preview palette in scene-linear RGB. Read roughness, metalness and
    // emission multipliers from each corresponding Blender shader.
    map<string,V> tint={
        {"岩层",{.135,.145,.167}},{"雪",{.84,.93,1}},{"夯雪",{.4,.43,.44}},{"霜",{.5,.58,.68}},
        {"青石",{.15,.165,.18}},{"石板",{.118,.115,.126}},{"雲母石",{.26,.222,.18}},
        {"水磨青磚",{.117,.14,.14}},{"玉陛",{.45,.38,.29}},{"岩彩_•_石灰底",{.485,.327,.18}},
        {"墙",{.455,.422,.36}},{"融水",{.057,.087,.115}},{"地板",{.098,.047,.023}},
        {"梁",{.091,.035,.018}},{"檀木",{.118,.042,.016}},{"朱漆",{.31,.033,.013}},
        {"千年朱",{.255,.021,.009}},{"朱绸",{.45,.011,.004}},{"青绿",{.012,.08,.077}},
        {"孔雀釉",{.012,.099,.108}},{"青金",{.015,.064,.087}},{"深檐",{.041,.018,.012}},
        {"墨瓦",{.022,.035,.044}},{"古铜",{.155,.081,.037}},{"黄铜",{.54,.279,.073}},
        {"松",{.013,.035,.023}},{"枝",{.057,.028,.015}},{"竹",{.5,.21,.06}},{"伞纸",{.77,.585,.344}},
        {"棉纸",{.55,.36,.146}},{"素纸",{.61,.42,.26}},{"积蜡",{.54,.064,.016}},
        {"炭",{.008,.006,.004}},{"烛蜡",{.43,.013,.003}},{"熔池",{.156,.013,.003}},
        {"烟垢",{.046,.029,.013}},{"灰",{.19,.16,.14}},{"瞳金",{.32,.125,.028}},
        {"火芯",{1,.61,.16}},{"焰根",{.081,.19,.45}},{"焰尖",{1,.217,.009}},{"火苗",{1,.161,.009}},
        {"灯笼",{1,.22,.043}},{"灯纱",{1,.21,.042}},{"窗纸",{1,.314,.08}},{"窗影",{.2,.117,.065}},
        {"赤金",{.688,.312,.083}},{"珠光",{1,.525,.135}},{"日轮",{.97,.51,.137}},{"冷焰",{1,.34,.068}},
        {"鎏金",{.59,.304,.067}},{"缂金",{.71,.39,.109}},{"泥金",{.59,.33,.103}},
        {"嵌金_•_剝蝕",{.65,.35,.098}},{"煙熏金",{.4,.203,.055}},{"舊金_•_沉香",{.399,.188,.061}},
        {"舊銅_•_翠銹",{.091,.132,.098}},{"螭紋青銅",{.058,.132,.116}},{"青銅_•_香積",{.18,.095,.041}},
        {"青烟铜",{.079,.122,.114}},{"龙鳞",{.025,.125,.111}},{"象牙黃",{.61,.41,.197}},
        {"莲华",{.52,.232,.065}},{"茶晶",{.034,.011,.003}},{"黑漆_•_水蝕",{.016,.011,.008}},
        {"膚",{.44,.215,.132}},{"緋衣",{.48,.028,.009}},{"土布",{.18,.126,.082}},
        {"赭衲",{.438,.122,.022}},{"紺青",{.016,.039,.075}},{"香油漬",{.053,.031,.009}},
        {"琉璃烛油",{.227,.066,.015}}
    };
    ifstream in("surface");
    string name;float r,m,e;
    while(in>>name>>r>>m>>e){
        V c=tint.count(name)?tint.at(name):V(.14,.136,.135);
        if(name.find("紗")==0)c=V(1,.305,.071);
        if(name=="灯笼")e=2.95f;
        if(name=="窗纸")e=.725f;
        paint.push_back({c,r,m,e,1.f});
    }
    paint.push_back({V(.91f,.886f,.818f),.79f,0,0,1});
    paint.push_back({V(.016f,.016f,.022f),.54f,0,0,1});
    paint.push_back({V(.52f,.022f,.009f),.7f,0,0,1});
}
inline float lobe(V a,V b,float power){
    return expf((min(1.f,dot(a,b))-1)*power);
}
inline V shade(V p,V n,V ng,V d,int layer,int mat,float ao){
    Surface m=paint[mat];
    if(layer==45){
        float l=sat(.55f+.4f*n.z+.32f*dot(n,sun));
        return m.base*(V(.26f,.34f,.49f)+V(1.83f,1.37f,.91f)*l);
    }
    float scale=layer==14?12.f:(upper?.43f:1.5f);
    V s=p*scale;
    if(layer==14&&m.metal<.2f&&m.base.x<.13f)s.y*=6;
    float pat=noise(s)*.55f+noise(s*3.15f)*.3f+noise(s*12.45f)*.15f;
    V base=m.base*(1+(pat-.5f)*(m.metal>.5f?1.24f:.91f));
    if(m.glow>.01f){
        float pulse=1+.11f*sinf(timeS*9.2f+p.x*6+p.z)+.065f*sinf(timeS*17.5f+p.y*3);
        float strength=(layer==14?2.68f:1.f)*m.glow*pulse;
        if(strength>.115f)return base*(strength+.071f);
    }
    if(layer==2)base=base*(1+sat(n.z-.48f)*3);
    V r=d-n*(2*dot(n,d));
    float nv=sat(-dot(n,d));
    float fresnel=sq(sq(1-nv))*(1-nv);
    float rough=m.rough;
    V f0=mix(V(.036f),base,m.metal);
    V F0=mix(f0,V(.935f),fresnel);
    float oc=.176f+.824f*ao,up=sat(n.z*.5f+.5f);
    V hemi=mix(V(.213f,.151f,.119f),upper?V(.448f,.588f,.77f):V(.546f,.679f,.87f),up);
    V diffuse=base*(1-.864f*m.metal);
    V rad=hemi*diffuse*oc;
    float rr=r.z+.23f*(pat-.5f);
    float horizon=sat(.5f+rr*(.61f/(.08f+rough)));
    V env=mix(V(.126f,.078f,.045f),V(.67f,.778f,.976f),horizon);
    if(upper){
        env+=V(1.76f,1.31f,.76f)*lobe(r,V(.756f,-.45f,.475f),10);
        env+=V(.75f,.57f,.37f)*lobe(r,V(-.79f,.17f,.59f),6);
    }else env+=V(.97f,.88f,.8f)*lobe(r,V(.32f,.88f,.34f),14);
    rad+=F0*env*((1-.67f*rough)*oc);
    float ns=dot(n,sun);
    if(ns>0 && dot(ng,sun)>.001f && !shadow(p+ng*(layer==14?.00034f:.0038f),sun,900)){
        float spec=lobe(r,sun,3.f/(.009f+sq(sq(rough))))*(1.8f/(.03f+sq(sq(rough))));
        V solar=upper?V(1.9f,1.274f,.72f):V(.667f,.485f,.321f);
        rad+=solar*(diffuse*ns+F0*(spec*min(1.f,ns*3.2f)));
    }
    if(upper){
        // Broad bounce from the illuminated terrace and the key on the gilt figure.
        V key=unit(V(.74f,-.505f,.571f));
        float w=sat((p.z-41.f)*.018f);
        rad+=(diffuse*sat(dot(n,key))+F0*(2.8f*lobe(r,key,20)))*V(1.15f,.789f,.47f)*(oc*(.24f+.98f*w));
        if(layer==31||layer==27)rad+=V(.35f,.26f,.14f)*base*(.4f+sat(n.x)*1.4f);
    }
    if((upper&&p.z<35)||(!upper&&p.z<24))for(const auto &light:local){
        V L=light.p-p;
        float d2=dot(L,L);
        if(d2>light.power*.57f)continue;
        float inv=1/sqrtf(1.e-8f+d2);L=L*inv;
        float nd=sat(dot(n,L));
        if(nd<=0)continue;
        float power=light.power*.024f/(d2+.0008f+.00087f*light.power);
        float spec=lobe(L,r,4.f/(.05f+sq(sq(rough))))*6.f;
        rad+=V(1,.303f,.061f)*(diffuse*nd+F0*spec)*(power*(.45f+.55f*oc));
    }
    if(layer==14)rad+=base*(V(.266f,.168f,.086f)+V(.32f,.41f,.59f)*sat(n.y))*oc;
    return rad;
}
