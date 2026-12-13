shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Head coordinates are relative to the neck. Torso coordinates are car-local.
// A soft occlusion lobe under the chin survives when SSAO is unavailable.
uniform bool head;
uniform vec3 pigment : source_color;
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic;
varying vec3 local;
void vertex() {
    local=VERTEX;
    if(head) local+=vec3(0.0,.973,.483);
}
void fragment() {
    vec3 c=head ? texture(skin,UV).rgb : pigment;
    float a=abs(local.x);
    float h=local.y;
    float neck=smoothstep(.911,.997,h)*(1.-smoothstep(1.007,1.04,h));
    neck*=1.-smoothstep(.036,.074,a);
    float root=0.;
    if (head) {
        float boundary=1.164-0.042*pow(min(1.,a/.071),2.);
        root=smoothstep(boundary-.019,boundary+.009,h);
    }
    // Warm glancing response near the hairline and a little skin translucency.
    float scale=OUTPUT_IS_SRGB ? .67 : 1.;
    ALBEDO=c*(vec3(1.)-scale*(neck*vec3(.31,.38,.42)+root*vec3(.31,.41,.46)));
    SPECULAR=.26;
    ROUGHNESS=.53;
    BACKLIGHT=vec3(.125,.051,.028)*c;
}
