shader_type spatial;
uniform float seconds;
uniform float night;
varying vec3 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
float ripples(vec2 st) {
    return sin(st.x*1.85+sin(st.y*.43+seconds)*1.3+seconds*1.17)
        +.38*sin(st.x*5.26-st.y*.98+seconds*1.6)+.21*cos(st.y*3.5+st.x*7.4-seconds*2.);
}
void fragment(){
    vec2 st=p.xz;
    st.x+=.27*sin(st.y*.84+seconds*.34)+.44*sin(.54*st.y+st.x*.62);
    st.y+=.51*cos(st.x*.61+seconds*.78);
    float wave=ripples(st)+.29*ripples(st.yx*1.5)+.21*sin(dot(st,vec2(4.13,3.58))+seconds*3.3);
    float flicker=clamp(.43+.35*wave+.24*sin(p.x*8.-seconds*2.),0.,1.);
    vec3 v=normalize(p-CAMERA_POSITION_WORLD);
    float drift=p.z+(300.-p.x)*v.z/max(.15,abs(v.x)) + wave*3.;
    float edge=1.-smoothstep(.06,.56,abs(v.y));
    float pearl=exp(-abs(drift+225.)*.043);
    float across=.2+.8*pow(.5+.5*cos(.079*drift+sin(drift*.106)*1.4),3.);
    vec3 lights=mix(vec3(.105,.32,.84),vec3(.97,.41,.086),.5+.5*cos(.119*drift));
    lights=mix(lights,vec3(1.98,.047,.5),pearl);
    if(v.x<0.) {
        float street=p.z+(p.x+17.)*v.z/max(.15,-v.x)+wave*3.;
        float wash=.5+.5*sin(-.11*street-1.56*(seconds-107.));
        lights=mix(vec3(1.35,.54,.13),vec3(.64,.062,.24),wash);
        across=.22+.78*pow(.5+.5*cos(street*1.16),1.8);
    }
    ALBEDO=vec3(.045,.116,.152)*(.74+.18*wave);
    ROUGHNESS=.25+.07*wave;
    SPECULAR=.43;
    NORMAL=normalize((VIEW_MATRIX*vec4(normalize(vec3(.067*wave,1.,.044*ripples(st.yx))),0.)).xyz);
    EMISSION=night*(vec3(.007,.022,.054)+lights*across*flicker*(.22+.58*edge));
}
