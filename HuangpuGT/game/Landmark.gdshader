shader_type spatial;
render_mode cull_disabled;

uniform sampler2D rock : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grains : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 pigment : source_color;
uniform float rough;
uniform float metal;
uniform float night;
uniform float seconds;
uniform bool mapped;
uniform bool bumped;
uniform bool bank;
uniform int kind;
varying vec3 local;
varying vec3 facade_normal;
void vertex(){
    local=(MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
    facade_normal=MODEL_NORMAL_MATRIX*NORMAL;
}
float h12(vec2 p){
    vec3 a=fract(p.xyx*vec3(0.1031,0.1030,0.0973));
    a+=dot(a,a.yzx+33.3);
    return fract((a.x+a.y)*a.z);
}
void fragment(){
    vec3 base = mapped ? texture(rock,UV).rgb : pigment;
    if (bumped) {
        NORMAL_MAP=texture(grains,UV).xyz;
        NORMAL_MAP_DEPTH=.55;
    }
    float along=-local.z-(bank ? -9.0 : 63.0);
    float y=local.y;
    float recess=1.0-smoothstep(-17.4,-16.38,local.x);
    float ambient=1.0-0.24*recess*(1.0-smoothstep(25.0,40.0,y));
    float streak=0.96+0.08*h12(vec2(floor(along*3.0),floor(y/5.0)));
    vec3 visible=base*ambient;
    vec3 light=vec3(0);
    if (kind==0 || kind==1){
        float ledge = 0.72+0.28*clamp(facade_normal.y+1.0,0.0,1.0);
        visible*=ledge*streak*(OUTPUT_IS_SRGB ? .66 : .87);
        float side = max(0.0,facade_normal.x);
        float beam=pow(.5+.5*cos(along*1.156+0.45),3.0);
        float level=mod(y+0.7,10.8);
        float warm = 0.27+0.51*beam+0.35*exp(-level*.49);
        warm+=smoothstep(36.,59.,y)*.26;
        light=base*vec3(1.0,0.57,0.235)*warm*(.3+.7*side);
        if (kind==1)light*=1.4;
    } else if(kind==2) {
        vec2 tile=vec2(floor(along/4.9),floor(y/4.8));
        float r=h12(tile);
        float blind=0.85+.15*sin(y*25.);
        float active=0.15+smoothstep(.22,.84,r)*.9;
        light=mix(vec3(1.25,.68,.28),vec3(.32,.49,.69),step(.93,r))*active*blind;
        visible*=.71;
    } else if(kind==3) {
        light=vec3(1.6,1.21,.63);
    } else if(kind==4) {
        light=vec3(4,2.75,1.45);
    } else if(kind==5) {
        light=vec3(.14,.19,.18)*(.7+.3*facade_normal.y);
    }
    // Follow the light fan from the dome to the clock tower. Wash stone
    // independently from the glowing window interiors and gilded reliefs.
    float sweep=seconds-107.;
    float x=-local.z;
    float w=0.5+0.5*sin(.11*x+.09*y-1.56*sweep);
    float chase=exp(-.00175*pow(abs(x-14.*sweep+30.),2.0));
    float arc=abs(fract((along+.11*y)/10.8)-.5);
    float pulse=pow(.5+.5*cos(1.28*y-.11*along-3.7*sweep),9.);
    float zone=smoothstep(1.,3.,y);
    vec3 champagne=vec3(1.58,.73,.24);
    vec3 jewel=mix(vec3(.048,.17,1.34),vec3(1.21,.025,.072),w);
    float show=smoothstep(.16,.84,w)*zone;
    if(kind==0 || kind==1){
        float rim=pow(max(0.,1.-abs(facade_normal.y)),2.);
        float fan=pow(.5+.5*cos(along*1.14+.9*cos(y*.17+sweep*.92)),2.);
        float contour=(.15+.85*fan)*(.55+.45*rim);
        vec3 painted=mix(champagne,jewel,.97*show);
        light*=.72-.43*show;
        light+=base*painted*contour*(1.02+chase*1.55);
        if(kind==1)light+=champagne*(.085+.44*pulse+.41*chase);
        light+=vec3(.85,.48,.25)*zone*pulse*.14*smoothstep(.34,.49,arc);
    }else if(kind==5){
        light+=mix(vec3(.11,.32,.48),champagne,w)*(.52+.32*pulse);
    }
    ALBEDO=visible;
    ROUGHNESS=rough;
    METALLIC=metal;
    SPECULAR=kind==2 ? .49 : .21;
    EMISSION=light*night;
}
