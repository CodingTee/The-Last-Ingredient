#version 330
uniform sampler2D image;
uniform vec2 visible_fraction;
uniform float time;
in vec2 uv;
out vec4 color;

float region(vec2 p) {
    return smoothstep(0.865, 0.935, p.x)
        * (1.0 - smoothstep(0.51, 0.575, p.y));
}
vec3 cyan_ink(vec2 p) {
    vec3 c = texture(image, clamp(p, vec2(0), vec2(1))).rgb;
    float mask = region(p) * smoothstep(0.015, 0.08, c.g - c.r)
               * smoothstep(0.01, 0.055, c.b - c.r);
    // Separate the cyan pigment from the underlying dark kitchen.
    return vec3(0.0, max(c.g - c.r * 0.92, 0.0),
                     max(c.b - c.r * 0.88, 0.0)) * mask;
}
void main() {
    vec2 p = (vec2(uv.x, 1.0 - uv.y) - 0.5) * visible_fraction + 0.5;
    vec3 base = texture(image, p).rgb;
    // Two rotating clock layers. Correct for the source image aspect ratio.
    float lower = smoothstep(0.22, 0.35, p.y);
    vec2 center = mix(vec2(1.005, 0.055), vec2(1.065, 0.49), lower);
    vec2 d = (p - center) * vec2(1.777, 1.0);
    float angle = sin(time * 6.28318530718 / 30.0) * 0.12 * mix(1.0, -1.0, lower);
    mat2 rotation = mat2(cos(angle), -sin(angle), sin(angle), cos(angle));
    vec2 q = center + rotation * d / vec2(1.777, 1.0);
    float inside = step(0.0,q.x)*step(q.x,1.0)*step(0.0,q.y)*step(q.y,1.0);
    vec3 flowing = cyan_ink(q) * inside;
    float arc = atan(d.y, d.x);
    float highlight = 0.86 + 0.32 * pow(0.5 + 0.5 * sin(arc * 3.0 - time * 6.28318530718 / 6.0), 3.0);
    color = vec4(base - cyan_ink(p) + flowing * region(p) * highlight, 1.0);
}

