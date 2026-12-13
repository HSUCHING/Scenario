shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_schlick_ggx;

uniform float night : hint_range(0.0, 1.0);

// One UV unit is one bay by one storey. UV2 encodes storey count and
// facade family + stable per-building seed. COLOR is linear masonry tint.
float hash21(vec2 p) {
    vec3 q = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

float strip(float d, float radius, float aa) {
    return clamp(0.5 + (radius - abs(d)) / aa, 0.0, 1.0);
}

void fragment() {
    // Quantization prevents tiny perspective interpolation errors from changing room occupancy.
    float code = round(UV2.y * 1024.0) / 1024.0;
    float family = floor(code);
    float seed = fract(code);
    vec3 paint = COLOR.rgb;
    vec3 light = vec3(0.0);
    vec2 aa = max(fwidth(UV), vec2(0.001));
    float glass = 0.0;
    if (family < 0.0) {
        // Roof slabs, parapets, louvres and projecting cornices.
        if (family == -2.0) {
            paint *= 1.0 - 0.56 * strip(fract(UV.y * 6.0)-0.5, 0.24, aa.y * 6.0);
        }
        if (family == -3.0) {
            light = paint * night * 3.1;
        }
    } else {
        bool office = family >= 3.0;
        bool podium = office && UV.y < 2.0;
        vec2 cell = floor(UV);
        vec2 p = fract(UV) - 0.5;
        float room = hash21(cell + seed * 319.0);
        float row = hash21(vec2(cell.y, seed * 41.0));
        float column = hash21(vec2(cell.x, seed * 75.0));
        float suite = hash21(vec2(floor(cell.x / 3.0), cell.y) + seed * 38.0);
        float fade = 1.0 - smoothstep(0.42, 1.4, max(aa.x, aa.y));
        vec3 stone = paint * (0.82 + 0.16 * column + 0.10 * row);
        vec3 tint = mix(vec3(0.039, 0.083, 0.128), vec3(0.063, 0.131, 0.132), seed);
        float axis = abs(p.x);
        float height = p.y;
        float slab = strip(abs(height) - 0.5, 0.046, aa.y);
        float edge = strip(axis - 0.5, 0.019, aa.x);
        float frame = strip(p.x, 0.015, aa.x);
        float pane;
        float sill;
        float shade;
        if (office) {
            // Curtain walls, ribbon windows, and vertical stone fins.
            float pier = (family == 5.0) ? 0.365 : 0.479;
            float pane_h = family == 4.0 ? 0.287 : 0.409;
            if (podium) {
                pane_h = 0.427;
                pier = 0.452;
            }
            pane = strip(p.x, pier, aa.x) * strip(height - 0.029, pane_h, aa.y);
            float head = 0.029 + pane_h;
            shade = strip(height - head + 0.041, 0.042, aa.y);
            sill = strip(height - 0.029 + pane_h, 0.022, aa.y);
            if (family == 3.0 && !podium) {
                stone = tint * 0.57;
            }
            if (family == 5.0) {
                stone *= 1.0 - 0.55 * strip(p.x + 0.391, 0.052, aa.x);
            }
            frame = max(frame, strip(height - 0.215, 0.012, aa.y));
            tint = mix(tint, vec3(0.16,0.137,0.107), step(0.84,seed));
        } else {
            // Rendered masonry, narrow lane houses, and glazed balconies.
            float pier = (family == 0.0) ? 0.253 : 0.357;
            float pane_h = (family == 2.0) ? 0.297 : 0.252;
            pane = strip(p.x, pier, aa.x) * strip(height - 0.045, pane_h, aa.y);
            shade = strip(height - pane_h + 0.023, 0.058, aa.y);
            sill = strip(height + pane_h - 0.024, 0.029, aa.y) * strip(p.x, pier + 0.033, aa.x);
            frame = max(strip(axis - 0.102, 0.012, aa.x), strip(height - 0.143, 0.013, aa.y));
            // Alternating bays and darker plinth on older residential blocks.
            float band = step(0.72, column) * step(0.33, seed);
            stone *= mix(vec3(1.0), vec3(0.58,0.53,0.48), band);
            stone *= 0.74 + 0.26*step(1.0,cell.y);
            if (family == 1.0) {
                stone *= 1.0 - 0.39 * strip(height - 0.33, 0.083, aa.y);
            }
            tint *= 0.51;
            if (family == 2.0 && mod(cell.x, 3.0) != 0.0) {
                stone *= 1.0 - 0.41 * strip(height - 0.29, 0.18, aa.y);
                frame = max(frame, strip(height + 0.104, 0.018, aa.y));
                sill = max(sill, strip(height + 0.315, 0.046, aa.y));
            }
        }
        float blind = strip(height - 0.43, 0.09 + room * 0.46, aa.y) * step(0.61, suite);
        vec3 interior = tint * (0.62 + room * 0.51 + row * 0.20);
        interior = mix(interior, vec3(0.21,0.205,0.19), 0.54 * blind);
        interior *= (1.0 - 0.47 * shade);
        stone *= 1.0 - 0.34 * slab - 0.21 * edge;
        glass = pane * (1.0 - frame);
        paint = mix(stone, mix(stone, vec3(0.048), 0.53), pane);
        paint = mix(paint, interior, glass);
        paint = mix(paint, COLOR.rgb * 1.14, sill);
        // Street canyon occlusion. Keep roofs and upper floors in the sky light.
        paint *= mix(0.49, 1.0, smoothstep(0.0, 6.0, UV.y));
        // Glazing reflects the sky most strongly above the facing roofline.
        vec3 ray = mat3(INV_VIEW_MATRIX) * reflect(-VIEW, NORMAL);
        float sky = smoothstep(0.06, 0.36, ray.y + (column - 0.5)*0.04);
        float grazing = 1.0 - clamp(dot(VIEW, NORMAL), 0.0, 1.0);
        paint *= 0.80 + 0.28 * smoothstep(0.0, 13.0, UV.y);
        float occupied = office ? step(0.565, row * 0.31 + suite * 0.43 + room * 0.26) : step(0.68, room);
        if (podium) {
            occupied = step(0.25, suite);
        }
        vec3 lamp = mix(vec3(1.0, 0.42, 0.125), vec3(0.56, 0.81, 1.0),
                office ? (0.05 + 0.84 * row + 0.10 * column) : (0.86 * suite * suite));
        // Offset the rear partitions and ceiling lights with viewing angle.
        vec2 back = p + vec2(dot(cross(VIEW_MATRIX[1].xyz, NORMAL), VIEW), ray.y) * 0.32;
        float partition = strip(fract(back.x + room) - 0.5, 0.09, aa.x);
        float ceiling = strip(back.y - 0.245, 0.028, aa.y);
        float desk = strip(back.y + 0.26, 0.16, aa.y) * strip(back.x + room - 0.5,0.26,aa.x);
        float lit = glass * occupied * (1.0 - 0.81 * blind) * (1.0 - 0.59 * partition)
                * (1.0 - 0.73 * desk) * (0.08 + 0.42 * room * room + 0.84 * ceiling);
        light = lamp * mix(office ? 0.071 : 0.022, lit, fade);
        float crown = UV2.x - UV.y;
        if (office && UV2.x > 8.0 && seed < 0.74) {
            vec3 accent = mix(vec3(0.22,0.56,1.0), vec3(1.0,0.53,0.16), step(0.38,seed));
            light += accent * (1.64 * strip(crown - 0.16, 0.066, aa.y));
        }
        if (office && family == 5.0) {
            light += vec3(0.086,0.043,0.014) * strip(p.x - 0.42, 0.085,aa.x);
        }
        // Soft spill from the street, plus a cool sky contribution on unlit glass.
        light += vec3(0.008,0.004,0.0018) * (1.0 - smoothstep(0.0,5.0,UV.y));
        light += vec3(0.0019,0.0031,0.0062) * (0.56 + sky + grazing);
        light *= night;
        glass *= office ? 1.0 : 0.69;
        light += glass * (1.0-night) * vec3(0.084,0.138,0.186) * (sky + grazing*grazing*0.41);
    }
    // Compatibility lights in sRGB. Preserve masonry detail under full sun.
    vec3 srgb = sqrt(max(paint,vec3(0.0)));
    srgb *= mix(0.79 - 0.35 * srgb.g, 1.0, night);
    ALBEDO = OUTPUT_IS_SRGB ? srgb : paint * 0.85;
    ROUGHNESS = 0.81 - 0.54 * glass;
    METALLIC = 0.26 * glass;
    SPECULAR = 0.18 + 0.38 * glass;
    EMISSION = OUTPUT_IS_SRGB ? sqrt(max(light,vec3(0.0))) : light;
}
