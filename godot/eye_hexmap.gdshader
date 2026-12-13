// The I panel: one eye's facets exactly as its brain gets them (TEXTURE = eye_facets.gdshader's output), drawn as
// a hex lattice. Front of the head toward the middle of the panel, back toward its outer edge, up at the top.
shader_type canvas_item;

uniform int eye = 0;          // 0 left, 1 right: the row of the facet texture
uniform int extent = 15;
uniform sampler2D flow : filter_nearest;   // its motion detectors (T4/T5) per facet, same layout: 0 quiet, 1 top rate
uniform bool has_flow = false;

void fragment() {
    float n = float(extent);
    vec2 p = (UV - 0.5) * 2.0 * (n + 0.7);
    if (eye == 1) p.x = -p.x;                       // the right eye's front is on the left
    // pixel -> axial (u down, v front) -> nearest facet by cube rounding
    float v = p.x / 0.8660254, u = p.y - 0.5 * v;
    vec3 q = vec3(v, u, -v - u), r = round(q), d = abs(r - q);
    if (d.x > d.y && d.x > d.z) r.x = -r.y - r.z; else if (d.y > d.z) r.y = -r.x - r.z;
    int iv = int(r.x), iu = int(r.y), N = extent;
    if (abs(iu) > N || abs(iv) > N || abs(iu + iv) > N) {
        COLOR = vec4(0.0);
    } else {
        int idx = iv - max(-N, -N - iu);
        for (int k = -N; k < iu; k++) idx += 2 * N + 1 - abs(k);
        float l = texelFetch(TEXTURE, ivec2(idx, eye), 0).r;
        float e = length(p - vec2(0.8660254 * r.x, r.y + 0.5 * r.x));      // distance from the facet's centre
        float f = has_flow ? texelFetch(flow, ivec2(idx, eye), 0).r : 0.0;
        vec3 c = mix(vec3(l * 0.8), vec3(1.0, 0.55, 0.15), sqrt(f));       // orange where motion is seen
        COLOR = vec4(c * (1.0 - 0.45 * smoothstep(0.32, 0.5, e)), 1.0);
    }
}
