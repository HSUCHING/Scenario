shader_type sky;
uniform sampler2D photo : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D surroundings : source_color, filter_linear_mipmap, repeat_enable;
uniform bool offline;
uniform float evening;
uniform float night;
uniform float storm;
uniform vec3 sun_dir;

void sky() {
    vec3 raw = min(textureLod(photo, SKY_COORDS, 0.0).rgb, vec3(2.25));
    float h = clamp(EYEDIR.y, 0.0, 1.0);
    float cloud = smoothstep(0.44,1.55,raw.r);
    float glow = max(dot(EYEDIR, sun_dir), 0.0);
    vec3 warm = mix(vec3(1.16,0.66,0.42),vec3(0.17,0.21,0.49),pow(h,0.51));
    warm += vec3(1.0,0.47,0.22)*(0.4*cloud + 1.3*pow(glow,19.0) + 3.0*pow(glow,420.0));
    vec3 blue = mix(vec3(0.118,0.154,0.26),vec3(0.024,0.041,0.11),smoothstep(-0.12,0.54,h));
    blue += cloud * vec3(0.015,0.016,0.027);
    vec3 sky = mix(raw*1.21, warm, evening*0.83);
    sky = mix(sky, vec3(0.26,0.34,0.41)*(0.72+0.55*cloud),storm*0.92);
    sky = mix(sky,blue,night);
    // Keep the below-horizon part of the original panorama for specular light.
    if (AT_CUBEMAP_PASS && offline) {
        vec3 local = textureLod(surroundings, SKY_COORDS, 0.65).rgb;
        vec3 tint = mix(vec3(1.15,1.17,1.20),vec3(1.25,0.94,0.73),evening);
        COLOR = mix(local*tint,local*vec3(0.18,0.25,0.46),night)+0.15*sky;
    } else {
        COLOR = mix(raw*mix(1.21,0.035,max(night,storm*.64)),sky,smoothstep(-0.23,-0.015,EYEDIR.y));
    }
}
