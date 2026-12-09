// Regression for #471, independent of SDL or a GPU: embed_shader must
// accept GLSL matrix constructors when the source and destination sizes differ.
import std;

fn main() {
    let shader = embed_shader("vert", """
        layout(location = 0) in vec3 a_pos;
        void main() {
            mat4 m4 = mat4(1.0);
            mat3 m3 = mat3(m4);
            mat2 m2 = mat2(m3);
            mat2 from4 = mat2(m4);
            mat3 from2 = mat3(m2);
            mat4 from3 = mat4(m3);
            mat4 widened = mat4(m2);
            mat2 from_vec = mat2(vec4(a_pos, 1.0));
            gl_Position = from3 * vec4(from2 * a_pos, 1.0)
                        + widened * vec4(from4 * a_pos.xy + from_vec * a_pos.xy, 0.0, 1.0);
        }
        """);
    print(shader[0..4], " stage ", shader[6]);
}
