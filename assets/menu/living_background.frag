#version 330
uniform sampler2D image;
uniform vec2 visible_fraction;
uniform float time;
in vec2 uv;
out vec4 color;

float band(float value, float low, float high, float feather) {
    return smoothstep(low, low + feather, value)
         * (1.0 - smoothstep(high - feather, high, value));
}

void main() {
    // Image coordinates use a top-left origin to match the source painting.
    vec2 p = (vec2(uv.x, 1.0 - uv.y) - 0.5) * visible_fraction + 0.5;
    vec3 original = texture(image, p).rgb;
    vec2 sample_point = p;

    // The upper branches bend around their right-hand attachment.
    float branches = band(p.x, 0.48, 0.97, 0.08)
                   * (1.0 - smoothstep(0.15, 0.28, p.y));
    float branch_sway = sin(time * 0.85 + p.x * 7.0);
    sample_point.x += branches * branch_sway * 0.0028;
    sample_point.y += branches * sin(time * 0.85 + p.x * 7.0 + 0.7) * 0.002;

    // Move the outdoor painting within each pane, keeping the mullions fixed.
    float panes = band(p.x, 0.766, 0.927, 0.012)
                * band(p.y, 0.09, 0.342, 0.012);
    panes *= 1.0 - band(p.x, 0.800, 0.813, 0.003);
    panes *= 1.0 - band(p.x, 0.833, 0.846, 0.003);
    panes *= 1.0 - band(p.x, 0.876, 0.889, 0.003);
    panes *= 1.0 - band(p.y, 0.193, 0.214, 0.004);
    sample_point.x += panes * sin(time * 0.23) * 0.0025;

    // Flow only the cyan paint along the right-hand time motif.
    float cyan = smoothstep(0.015, 0.10, original.g - original.r)
               * smoothstep(0.01, 0.07, original.b - original.r);
    cyan *= smoothstep(0.86, 0.96, p.x);
    cyan *= 1.0 - smoothstep(0.53, 0.59, p.y);
    sample_point.y += cyan * sin(p.y * 28.0 - time * 0.65) * 0.008;
    sample_point.x += cyan * cos(p.y * 22.0 - time * 0.65) * 0.0035;

    vec3 painted = texture(image, sample_point).rgb;

    // Animate the light already painted on the wall and tabletop.
    float sunbeam = band(p.x + p.y * 0.30, 0.87, 1.15, 0.12);
    float warm = smoothstep(0.04, 0.18, painted.r - painted.b);
    float light = sin(time * 0.6 + p.y * 4.0) * 0.025;
    painted *= 1.0 + sunbeam * warm * light;
    painted *= 1.0 + cyan * 0.10 * sin(p.y * 19.0 - time * 0.65);
    color = vec4(painted, 1.0);
}
