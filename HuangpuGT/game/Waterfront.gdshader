shader_type spatial;
// The archive GLB uses two-sided sheet geometry around the SWFC opening.
render_mode cull_disabled;
uniform vec3 pigment : source_color;
uniform int kind;
uniform bool distant;
uniform float night;
uniform sampler2D foliage : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 wp;
varying vec3 norm;
void vertex(){
    if(distant && VERTEX.x< -109.)VERTEX.y*=.37;
    if(distant && VERTEX.x>280.) VERTEX=vec3(0.,-1000.,0.);
    wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
    norm=MODEL_NORMAL_MATRIX*NORMAL;
}
float random_cell(vec2 p) {
    vec3 q=fract(p.xyx*vec3(0.1031,0.1030,0.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
void fragment(){
    vec3 color = pigment;
    vec3 radiance = vec3(0.0);
    float width = abs(norm.x)>abs(norm.z) ? wp.z : wp.x;
    if (kind==1 || kind==2) {
        vec2 bays = vec2(width,wp.y)/vec2(2.92,3.62);
        float seed = random_cell(floor(bays));
        vec2 p = abs(fract(bays)-0.5);
        float pane=(1.0-smoothstep(0.32,0.43,p.x))*(1.0-smoothstep(0.29,0.4,p.y));
        float cover = smoothstep(0.15,1.0,1.0-max(fwidth(bays).x,fwidth(bays).y));
        pane = mix(0.43,pane,cover);
        float tint = random_cell(floor(bays*vec2(0.32,1.0)));
        float on = smoothstep(0.49,0.61,seed*0.57+tint*0.43);
        vec3 bulb=mix(vec3(1.0,0.42,0.127),vec3(0.51,0.81,1.0),kind==1 ? tint*0.32 : tint);
        // Break the featureless ribbons on the return side into glazed bays.
        if (distant && wp.x<335.0 && abs(norm.y)<.45) {
            float divider=smoothstep(.425,.49,p.x)*cover;
            vec3 cool=vec3(.069,.118,.166)+vec3(.078,.087,.096)*tint;
            float floor_light=.68+.24*tint+.13*seed;
            vec3 panels=mix(cool*floor_light,vec3(.29,.31,.32),divider);
            color=mix(color,panels,kind==1 ? .88 : pane*.78);
        }
        if (kind==1) {
            radiance=bulb*(0.05+0.65*on)*(0.63+0.37*pane);
        } else {
            float glass = pane*(1.0-abs(norm.y));
            color*=1.03-0.38*glass;
            radiance=bulb*glass*(0.011+0.92*on);
            if (distant && wp.x>335.0) {
                // Metal mullions and a blue-grey sky mirrored along the curtain wall.
                vec3 reflected=reflect(-VIEW,NORMAL);
                float edge=pow(1.0-abs(dot(NORMAL,VIEW)),2.0);
                float height=clamp((wp.y+11.0)/160.0,0.0,1.0);
                float glint=smoothstep(0.68,1.0,reflected.y*.5+.5+height*.18);
                vec3 sky=mix(vec3(.11,.20,.32),vec3(.37,.54,.71),height);
                vec3 plate=sky*(.8+.21*tint+.08*seed+.54*edge)+vec3(.24,.24,.226)*glint;
                float course=1.0-.37*smoothstep(.33,.48,p.y);
                plate*=mix(.86,course,cover);
                color=mix(color,plate,(.18+glass*.7)*(1.0-night));
                radiance+=plate*glass*.09*(1.0-night);
                if(abs(wp.x-537.)<12.6 && abs(wp.z+88.)<25.0 && wp.y<223.0) {
                    color=mix(color,vec3(.023,.069,.105)*(.79+.34*tint),.66);
                    color+=vec3(.08,.11,.135)*smoothstep(.432,.48,p.x)*cover;
                    radiance+=vec3(.27,.67,1.)*smoothstep(213.,214.,wp.y);
                }
            }
            if (wp.x>335.0 && wp.y>100.0)
                radiance+=vec3(0.014,0.094,0.24)*(0.36+0.64*abs(norm.x));
        }
    } else if (kind==3) {
        float rib=0.68+0.32*cos(width*1.38);
        radiance=vec3(1.0,0.455,0.121)*(0.115+0.20*rib+0.12*abs(norm.y));
    } else if (kind==4) {
        radiance = vec3(1.85,0.046,0.47)*(0.5+0.5*abs(norm.y));
    } else if (kind==5) {
        radiance = vec3(0.36,0.67,1.3);
    } else if (kind==6) {
        vec2 st=wp.xz+wp.y*vec2(.71,.48);
        vec4 a=texture(foliage,st*.54);
        vec4 b=texture(foliage,st.yx*vec2(-.166,.177));
        float flecks=.5*(a.a+b.a);
        color=mix(pigment*vec3(.37,.54,.55),vec3(.12,.175,.042),flecks);
        color*=.77+.23*random_cell(floor(st*.85));
        color*=.81+.19*max(0.,norm.y);
    }
    ALBEDO=color*(OUTPUT_IS_SRGB ? .78 : .95);
    METALLIC=kind<=2 ? 0.29 : 0.085;
    ROUGHNESS=kind<=2 ? 0.28 : (kind==6 ? .89 : .51);
    EMISSION=radiance*night;
}
