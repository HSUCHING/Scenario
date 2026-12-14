shader_type spatial;
render_mode cull_disabled;
uniform int mode;
uniform vec3 base : source_color;
uniform float night;
uniform float seconds;
uniform float family;
varying vec3 p;
varying vec3 n;
void vertex(){
    p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    n=MODEL_NORMAL_MATRIX*NORMAL;
}
float hash(vec2 p0) {
    vec3 v=fract(p0.xyx*vec3(.1031,.1030,.0973));
    v+=dot(v,v.yzx+33.33);
    return fract((v.x+v.y)*v.z);
}
void fragment(){
    float h=clamp(p.y/185.,0.,1.);
    float edge=pow(clamp(1.-abs(dot(VIEW,NORMAL)),0.,1.),3.);
    float line=p.y*.125+p.z*.018-seconds*1.33;
    float sweep=pow(.5+.5*cos(line),6.);
    vec3 ice=mix(vec3(.11,.43,1.35),vec3(.62,1.3,1.95),sweep);
    vec3 gold=vec3(1.95,.98,.33);
    vec3 tint=base;
    vec3 light=vec3(0.);
    if(mode==1 && abs(n.y)<.8) {
        vec2 st=vec2(abs(n.x)>abs(n.z)?p.z:p.x,p.y);
        float zone=floor(p.x*.016);
        vec2 uv=st/vec2(1.08+.079*family,1.72+.112*mod(family,4.));
        vec2 id=floor(uv);
        vec2 grid=abs(fract(uv)-.5);
        vec2 fw=clamp(fwidth(uv),vec2(.001),vec2(.85));
        vec2 glass=1.-smoothstep(vec2(.46,.365)-fw*.55,vec2(.46,.365)+fw*.55,grid);
        float win=mix(glass.x*glass.y,.68,smoothstep(.42,.84,max(fw.x,fw.y)));
        float room=hash(id+zone);
        float row=hash(vec2(floor(id.x/3.),id.y+family*5.));
        float department=hash(vec2(floor(id.x/10.),floor(id.y/4.)+zone));
        float floor_level=hash(vec2(floor(id.x/23.),id.y));
        float occupancy=smoothstep(.39,.73,.33*row+.22*room+.24*department+.21*floor_level);
        float blind=.68+.32*smoothstep(.08,.35,fract(uv.y));
        float cloud=.65+.2*sin(st.x*.19+sin(st.y*.11))+.15*cos(uv.y*.39);
        vec3 reflected=mix(vec3(.10,.19,.28),vec3(.57,.76,.87),h*.74+edge*.26);
        tint=mix(tint*.39,reflected*cloud*(.61+.38*row),win*.91);
        tint*=1.+.24*n.z;
        float warmth=clamp(.23*row+.37*department+.14*mod(family,3.),0.,1.);
        vec3 window=mix(vec3(.31,.63,1.21),vec3(1.54,.85,.37),smoothstep(.24,.73,warmth));
        float band=1.-smoothstep(.16,.42,abs(fract((p.y+.25)/19.2)-.50));
        light=window*win*(.012+.46*occupancy*blind*(.35+.9*floor_level))+ice*(.018+.042*h+.055*sweep);
        light+=mix(ice,gold,step(2.,family))*.046*band*department;
        if(family==4. || family==5.) {
            float rib=1.-smoothstep(.03,.12,abs(fract(st.x*.116)-.5));
            light+=rib*mix(ice,gold,step(5.,family))*(.14+.19*sweep);
        }
        if(abs(p.x-528.)<16. && abs(p.z+99.)<26. && p.y>179.)light+=vec3(.03,.24,.46)*sweep;
    } else if(mode==2){
        tint=mix(base,vec3(.92,.41,.50),.32*edge+.1);
        float ripple=.5+.5*cos(1.85*p.y+.14*p.z-seconds*2.);
        vec3 magenta=vec3(1.45,.036,.30);
        vec3 wave=mix(magenta,vec3(.30,.07,1.66),smoothstep(.21,.89,sweep));
        light=wave*(.29+.43*ripple+.36*edge)*(.85+.15*n.y);
    } else if(mode==3){
        light=gold*(.81+.74*sweep);
    } else if(mode==4){
        light=ice*(1.28+.84*sweep);
    } else if(mode==5){
        light=vec3(3.,.02,.004)*(.45+.55*smoothstep(.25,.72,sin(seconds*3.6+p.y)));
    } else if(mode==6){
        light=mix(vec3(.48,.2,.075),ice,sweep)*.70;
    } else {
        light=.034*base;
    }
    if(abs(p.x-365.)<12. && abs(p.z+225.)<12. && (mode==0 || mode==6) && p.y>13.) {
        light+=vec3(.27,.46,.85)*(.83+.72*sweep)*(.6+.4*abs(n.x));
    }
    ROUGHNESS=(mode==1 || mode==2)?.22:.42;
    METALLIC=(mode==1 || mode==2)?.33:.09;
    ALBEDO=tint*mix(1.,.51,night);
    EMISSION=light*night+vec3(.033,.06,.081)*h*(1.-night);
}
