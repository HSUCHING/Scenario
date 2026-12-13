shader_type spatial;
uniform sampler2D stone : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bump : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float wet;
uniform float night;
varying vec3 world;

void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
}
void fragment(){
    vec3 base = texture(stone, UV).rgb;
    vec2 n = texture(bump,UV).rg;
    float patches=texture(stone,world.xz*0.021).r;
    float films = wet * smoothstep(0.12,0.48,patches+0.19*base.r);
    float pool = smoothstep(0.51,0.86,films+0.16*wet);
    ALBEDO = base * vec3(0.61,0.65,0.73)*(1.0-0.52*wet);
    NORMAL_MAP = vec3(n,1.0);
    NORMAL_MAP_DEPTH = mix(0.43,0.038,pool);
    ROUGHNESS = mix(0.79,0.31,wet)-0.185*pool;
    SPECULAR = 0.31 + 0.22*wet;
    // A faint diffuse contribution preserves the texture outside lamp pools.
    EMISSION = night*base*vec3(0.022,0.031,0.057);
}
