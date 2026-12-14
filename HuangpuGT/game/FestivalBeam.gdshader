shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
uniform float night;
uniform float seconds;
varying float slot;
void vertex(){
    float height=VERTEX.y+56.; VERTEX.y=height;
    slot=INSTANCE_CUSTOM.r;
    float phase=seconds*.76+slot*.85;
    float width=1.3+height*.072;
    VERTEX.x=VERTEX.x*width+height*.14*cos(phase*.64);
    VERTEX.z=VERTEX.z*width+height*(.47*sin(phase)+.13*cos(.83*seconds));
}
void fragment(){
    float a=pow(max(0.,UV.y),1.65);
    vec3 lamp=mix(vec3(1.0,.66,.28),vec3(.29,.65,1.),.5+.5*sin(seconds*.78+slot));
    ALBEDO=lamp;
    ALPHA=night*.177*a*pow(abs(dot(VIEW,NORMAL)),3.2);
}
