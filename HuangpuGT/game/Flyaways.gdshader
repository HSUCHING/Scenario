shader_type spatial;
render_mode cull_disabled;
uniform vec3 pigment : source_color;
varying float scalp;
void vertex(){
    // Only feather the baby hairs above the brow. Preserve the earring and side locks.
    float a=clamp(abs(VERTEX.x)/.070,0.,1.);
    float root=.187-.038*a*a;
    float fringe=1.-smoothstep(root-.002,root+.012,VERTEX.y);
    fringe*=smoothstep(.05,.082,-VERTEX.z)*smoothstep(.164,.18,VERTEX.y);
    // Offset the fine roots along the parting to break the straight comb edge.
    float wisps=sin(1187.*VERTEX.x+33.*VERTEX.z)*.00065+sin(261.*VERTEX.x)*.00084;
    VERTEX.y+=(.0032+wisps)*fringe;
    VERTEX.x+=.002*fringe;
    scalp=fringe;
}
void fragment(){
    vec3 tip=OUTPUT_IS_SRGB ? vec3(.51,.29,.175) : vec3(.36,.13,.066);
    ALBEDO=mix(pigment,tip,scalp*.86);
    ROUGHNESS=.66;
    SPECULAR=.24;
}
