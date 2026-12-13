// What a fly sees: its two compound eyes, opened out flat. Six 90-degree cameras round its head make a cube;
// each facet (ommatidium) is one blurred sample of it, on a hex lattice in azimuth/elevation that keeps every
// facet the same solid angle. Centre = straight ahead, left/right edges = behind it.
shader_type canvas_item;

uniform sampler2D f0 : filter_linear;   // cube faces: front, right, back, left, up, down (main.gd cube_faces())
uniform sampler2D f1 : filter_linear;
uniform sampler2D f2 : filter_linear;
uniform sampler2D f3 : filter_linear;
uniform sampler2D f4 : filter_linear;
uniform sampler2D f5 : filter_linear;
uniform vec2 size = vec2(1600.0, 800.0);    // pixels of the rect it fills
// Calibration knobs. Drosophila: ~780 facets per eye, ~5 degrees apart; the eyes reach ~165 degrees round each
// side, leaving a blind wedge behind. 5.5 degrees spreads ~780 facets over each eye's half of the sphere.
uniform float facet = 5.5;
uniform float reach = 165.0;
uniform float tall = 75.0;      // and up/down about this far: no facets look straight up or down
uniform bool clear = false;     // X: the same panorama in full colour and detail, as we would see it

const vec3 LOOK[6] = vec3[](vec3(0, 0, -1), vec3(1, 0, 0), vec3(0, 0, 1), vec3(-1, 0, 0), vec3(0, 1, 0), vec3(0, -1, 0));
const vec3 RIGHT[6] = vec3[](vec3(1, 0, 0), vec3(0, 0, 1), vec3(-1, 0, 0), vec3(0, 0, -1), vec3(1, 0, 0), vec3(1, 0, 0));
const vec3 UP[6] = vec3[](vec3(0, 1, 0), vec3(0, 1, 0), vec3(0, 1, 0), vec3(0, 1, 0), vec3(0, 0, 1), vec3(0, 0, -1));

vec3 dir(vec2 deg) {        // azimuth (right +), elevation (up +) in degrees -> head frame, -z ahead
    vec2 r = radians(deg);
    return vec3(sin(r.x) * cos(r.y), sin(r.y), -cos(r.x) * cos(r.y));
}

vec3 cube(vec3 d) {
    int k = 0;
    float best = -2.0;
    for (int i = 0; i < 6; i++) {
        float s = dot(d, LOOK[i]);
        if (s > best) { best = s; k = i; }
    }
    vec2 uv = vec2(0.5 + 0.5 * dot(d, RIGHT[k]) / best, 0.5 - 0.5 * dot(d, UP[k]) / best);
    if (k == 0) return texture(f0, uv).rgb;
    if (k == 1) return texture(f1, uv).rgb;
    if (k == 2) return texture(f2, uv).rgb;
    if (k == 3) return texture(f3, uv).rgb;
    if (k == 4) return texture(f4, uv).rgb;
    return texture(f5, uv).rgb;
}

float see(vec2 uv) {      // brightness of this pixel of the flat view
    float scale = min(size.x / 360.0, size.y / (2.0 * tall + 10.0));    // pixels per degree, letterboxed
    vec2 deg = (uv - 0.5) * size / scale;
    deg.y = -deg.y;
    if (abs(deg.x) > 180.0 || abs(deg.y) > 90.0) return 0.0;
    // nearest facet centre (and the distance to the next one, for the seams): check two rows, three per row
    float rowh = facet * 0.8660254;
    float r0 = floor(deg.y / rowh);
    float d1 = 1e9, d2 = 1e9;
    vec2 c = vec2(0.0);
    for (int i = 0; i < 2; i++) {
        float r = r0 + float(i);
        float el = r * rowh;
        float s = facet / max(cos(radians(el)), 0.08);         // facets wider apart in azimuth toward the poles
        float off = mod(r, 2.0) * 0.5 * s;
        float c0 = round((deg.x - off) / s);
        for (int j = -1; j <= 1; j++) {
            vec2 cc = vec2((c0 + float(j)) * s + off, el);
            float dist = length(vec2((deg.x - cc.x) * cos(radians(deg.y)), deg.y - cc.y));
            if (dist < d1) { d2 = d1; d1 = dist; c = cc; } else if (dist < d2) { d2 = dist; }
        }
    }
    if (abs(c.x) > reach || abs(c.y) > tall) return 0.0;   // behind it, straight up or down: no facets
    // each facet takes in a ~5 degree patch, blurred: average seven samples across it
    vec3 col = vec3(0.0);
    float sq = 1.0 / max(cos(radians(c.y)), 0.08);
    for (int t = 0; t < 7; t++) {
        float a = float(t) * 1.0471976;
        vec2 o = t == 0 ? vec2(0.0) : 0.3 * facet * vec2(cos(a) * sq, sin(a));
        col += cube(dir(c + o));
    }
    col /= 7.0;
    // its photoreceptors (R1-6) peak in blue-green and barely see red: red things look dark to a fly
    float l = dot(col, vec3(0.05, 0.55, 0.40));
    float seam = smoothstep(0.0, 0.12 * facet, d2 - d1);       // dark seams between the lenses
    float dome = 1.0 - 0.3 * clamp(d1 / (0.6 * facet), 0.0, 1.0);
    return l * mix(0.25, 1.0, seam) * dome;
}

void fragment() {
    if (clear) {
        float scale = min(size.x / 360.0, size.y / (2.0 * tall + 10.0));
        vec2 deg = (UV - 0.5) * size / scale;
        deg.y = -deg.y;
        COLOR = vec4(abs(deg.x) > 180.0 || abs(deg.y) > 90.0 ? vec3(0.0) : cube(dir(deg)), 1.0);
    } else {
        COLOR = vec4(vec3(see(UV)), 1.0);
    }
}
