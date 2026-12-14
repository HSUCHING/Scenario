shader_type spatial;
render_mode cull_disabled;
uniform float wet;
varying vec3 p;
void vertex(){p=VERTEX;}
float noise_at(vec2 v){
    vec3 u=fract(v.xyx*vec3(.1031,.103,.0973));
    u+=dot(u,u.yzx+33.33);
    return fract((u.x+u.y)*u.z);
}
void fragment(){
    vec2 st=UV*vec2(1.45,1.55);
    float grain=noise_at(floor(st*535.));
    float weft=cos(1127.*st.x-528.*st.y)*sin(846.*st.y)*.5;
    float sheen=pow(1.-abs(dot(NORMAL,VIEW)),3.);
    float hem=1.-smoothstep(.0015,.0035,abs(abs(UV.x-.5)-.436));
    float stitch=step(.39,fract(UV.y*189.))*hem;
    ALBEDO=vec3(.020,.024,.032)*(.84+.33*grain+.1*weft)*(1.-wet*.25)+vec3(.045,.048,.051)*stitch;
    RIM=.32;
    RIM_TINT=.47;
    SPECULAR=.24+.12*wet;
    ROUGHNESS=.71+.07*grain-.28*wet;
    EMISSION=vec3(.014,.018,.023)*sheen;
}
