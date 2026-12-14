shader_type spatial;
render_mode cull_disabled;
uniform sampler2D brick: source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D stone: source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grooves: hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float night;
uniform int kind;
uniform vec3 body: source_color;
varying vec3 p;
varying vec3 facing;
void vertex(){
    p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    facing=MODEL_NORMAL_MATRIX*NORMAL;
}
float hash(vec2 f){
    vec3 a=fract(f.xyx*vec3(.1031,.103,.0973));
    a+=dot(a,a.yxz+33.3);
    return fract((a.x+a.y)*a.z);
}
void fragment(){
    float u=abs(facing.x)>.7?p.z:p.x;
    float level=p.y;
    float row=hash(floor(vec2(u/4.46,(level-.02)/3.41)));
    vec3 c=body;
    vec3 warm=vec3(1.,.56,.26);
    if(kind==1){
        vec2 uv=UV*0.93;
        c=texture(brick,uv).rgb*vec3(1.14,.71,.56);
        c*=.84+.43*body;
        float rain=.5+.5*cos(55.*uv.x+sin(84.*uv.x));
        c*=.88+.12*smoothstep(0.,.6,fract((p.y+.62)/3.4)+.05*rain);
        NORMAL_MAP=texture(grooves,uv).xyz;
        NORMAL_MAP_DEPTH=.73;
        ROUGHNESS=.78;
    } else if(kind==2){
        vec2 uv=vec2(u,level)/3.4;
        c*=.64+.89*texture(stone,uv).rgb;
        ROUGHNESS=.71;
    } else if(kind==3){
        float v=facing.x*p.z-facing.z*p.x;
        float h=(MODEL_MATRIX[3].y+p.y);
        float facing_view=abs(dot(VIEW,NORMAL));
        float sheer=pow(1.-facing_view,3.);
        float blind=.73+.27*smoothstep(.08,.23,fract(h*11.));
        float shade=smoothstep(.28,.55,abs(fract(v*.67+.14*VIEW.x)-.5));
        float sunlit=smoothstep(.23,.65,row);
        c=mix(vec3(.025,.036,.047),vec3(.28,.39,.48),sunlit*.47+sheer*.53);
        c*=.72+.23*shade+.12*sin(23.*v);
        EMISSION=warm*blind*(.12+shade*.55)*smoothstep(.48,.9,row)*(.19+night*.86);
        ROUGHNESS=.19;
        METALLIC=.39;
    } else {
        c*=.83+texture(stone,vec2(u,level)*.185).r*.37;
        ROUGHNESS=.71;
    }
    ALBEDO=c;
}
