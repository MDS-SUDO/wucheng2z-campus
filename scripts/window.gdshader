shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded;

// A thin surface. Grazing reflections pick up the campus sky, while the
// room, the lettering and the courtyard remain visible through the pane.
uniform sampler2D sky_map : source_color, repeat_enable, filter_linear_mipmap;
uniform vec4 tint : source_color;
void fragment() {
    vec3 n = normalize(NORMAL);
    float grazing = pow(1.0 - abs(dot(VIEW,n)), 4.0);
    vec3 dir = normalize(mat3(INV_VIEW_MATRIX) * reflect(-VIEW, n));
    vec2 uv = vec2(atan(dir.z, dir.x) / TAU + 0.5, acos(clamp(dir.y,-1.0,1.0)) / PI);
    vec3 sky = texture(sky_map, uv).rgb;
    float horizon = smoothstep(-0.4,0.25,dir.y);
    vec3 reflection = mix(tint.rgb * 0.63, sky, horizon);
    float sheen = 0.06 * smoothstep(0.76,0.98,cos(21.0*dir.y + 6.0*dir.x));
    ALBEDO = mix(tint.rgb, reflection, 0.51 + 0.42*grazing) + vec3(sheen);
    ALPHA = min(0.79, tint.a + grazing*0.42 + sheen);
}
