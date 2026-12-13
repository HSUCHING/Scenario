shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float brightness;
uniform vec3 tint;
void vertex(){
    MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],MODEL_MATRIX[3]);
}
void fragment(){
    vec2 d=(UV-0.5)*2.0;
    float r=length(d);
    ALBEDO=tint;
    ALPHA=brightness*(0.6*exp(-r*5.6)+0.45*exp(-abs(d.y)*80.0-r*3.8))*(1.0-smoothstep(0.75,1.0,r));
}
