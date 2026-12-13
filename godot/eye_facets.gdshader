// What its brain gets: one pixel per facet (ommatidium), row 0 the left eye, row 1 the right, in flyvis's hex
// order (u outer, v inner) and frame (+u down, +v toward the front of the head). Each facet is a blurred sample of
// the cube round its head (the cameras compound_eye.gdshader also uses), weighted like its R1-6 photoreceptors.
shader_type canvas_item;

uniform sampler2D f0 : filter_linear;   // cube faces: front, right, back, left, up, down (main.gd cube_faces())
uniform sampler2D f1 : filter_linear;
uniform sampler2D f2 : filter_linear;
uniform sampler2D f3 : filter_linear;
uniform sampler2D f4 : filter_linear;
uniform sampler2D f5 : filter_linear;
uniform int extent = 15;          // vision.py EXTENT: 721 facets per eye
// Calibration knobs: flyvis's ommatidium width; each eye's centre, out from straight ahead and up from level.
uniform float facet = 5.8;
uniform float centre = 75.0;
uniform float lift = 0.0;

const vec3 LOOK[6] = vec3[](vec3(0, 0, -1), vec3(1, 0, 0), vec3(0, 0, 1), vec3(-1, 0, 0), vec3(0, 1, 0), vec3(0, -1, 0));
const vec3 RIGHT[6] = vec3[](vec3(1, 0, 0), vec3(0, 0, 1), vec3(-1, 0, 0), vec3(0, 0, -1), vec3(1, 0, 0), vec3(1, 0, 0));
const vec3 UP[6] = vec3[](vec3(0, 1, 0), vec3(0, 1, 0), vec3(0, 1, 0), vec3(0, 1, 0), vec3(0, 0, 1), vec3(0, 0, -1));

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

vec3 head(vec2 deg, bool left) {     // degrees out from the right eye's centre -> the head, mirrored for the left eye
    float r = radians(length(deg));                                               // even spacing out from the centre
    vec2 w = r > 0.0 ? normalize(deg) * sin(r) : vec2(0.0);
    vec3 d = vec3(w.x, w.y, -cos(r));
    float e = radians(lift), a = radians(centre);
    d = vec3(d.x, d.y * cos(e) - d.z * sin(e), d.y * sin(e) + d.z * cos(e));      // tilt up
    d = vec3(d.x * cos(a) - d.z * sin(a), d.y, d.x * sin(a) + d.z * cos(a));      // turn out to the side
    return left ? vec3(-d.x, d.y, d.z) : d;
}

void fragment() {
    int idx = int(FRAGCOORD.x);
    bool left = int(FRAGCOORD.y) == 0;
    int n = extent;
    vec2 uv = vec2(0.0);
    for (int u = -n; u <= n; u++) {
        int len = 2 * n + 1 - abs(u);
        if (idx < len) { uv = vec2(float(u), float(max(-n, -n - u) + idx)); break; }
        idx -= len;
    }
    // +v toward the front, +u down; a regular hex lattice, facet degrees apart. flyvis's T4a, which among the tangential
    // cells FlyWire wires to HS (and VCH), prefers -v, and T4a/HS prefer front-to-back motion (Maisak 2013): with +v back, every eye was
    // mirrored and turning motion drove the wrong side's HS cells (experiments/optomotor.py)
    vec2 c = facet * vec2(-0.8660254 * uv.y, -(uv.x + 0.5 * uv.y));
    // each facet takes in a ~5 degree patch (Gonzalez-Bellido et al. 2011), blurred: average seven samples across it
    vec3 col = vec3(0.0);
    for (int t = 0; t < 7; t++) {
        float a = float(t) * 1.0471976;
        vec2 o = t == 0 ? vec2(0.0) : 0.4 * facet * vec2(cos(a), sin(a));
        col += cube(head(c + o, left));
    }
    float l = dot(col / 7.0, vec3(0.05, 0.55, 0.40));     // R1-6 peak in blue-green and barely see red
    COLOR = vec4(vec3(l), 1.0);
}
