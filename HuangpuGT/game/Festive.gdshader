shader_type spatial;
render_mode unshaded, cull_disabled;
uniform float seconds;
uniform float night;
varying vec3 bulb;
varying float seed;
void vertex(){
    bulb=COLOR.rgb;
    seed=COLOR.a;
    VERTEX+=(INV_VIEW_MATRIX[0].xyz*UV.x+INV_VIEW_MATRIX[1].xyz*UV.y);
}
void fragment(){
    float flash=.5+.5*cos(seconds*2.4+seed*26.);
    ALBEDO=bulb*(.13+night*(3.24+5.3*pow(flash,5.0)));
}
