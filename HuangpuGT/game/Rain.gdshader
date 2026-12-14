shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
uniform float seconds;
uniform float amount;
uniform vec3 drift;
uniform mat4 to_car;
varying float strength;
void vertex(){
    // The mesh is a small ribbon around a deterministic drop in a moving volume.
    vec3 anchor=CAMERA_POSITION_WORLD;
    float k=INSTANCE_CUSTOM.w;
    vec3 fall=vec3(1.75,-10.5-k*4.0,0.74);
    vec3 at=mod(INSTANCE_CUSTOM.xyz*24.0+fall*seconds-anchor+12.0,24.0)-12.0;
    vec3 side=normalize(cross(at,fall-drift));
    VERTEX=at+side*VERTEX.x*(0.007+k*0.006)+(fall-drift)*VERTEX.y*0.014;
    strength=(1.0-smoothstep(6.0,12.0,length(at)))*smoothstep(0.8,2.5,length(at))*amount;
    vec3 local=(to_car*vec4(anchor+at,1.)).xyz;
    if (abs(local.x)<.76 && local.z>-.46 && local.z<1.44 && local.y<1.29) strength=0.;
}
void fragment(){
    ALBEDO=vec3(0.59,0.79,1.0);
    ALPHA=strength*0.18*(1.0-abs(UV.y*2.0-1.0));
}
