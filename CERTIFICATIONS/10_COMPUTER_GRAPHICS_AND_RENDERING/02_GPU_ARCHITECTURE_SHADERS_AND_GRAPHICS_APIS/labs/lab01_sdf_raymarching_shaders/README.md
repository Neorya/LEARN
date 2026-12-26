# Lab 01 — Motore 3D SDF & Raymarching Interattivo nel Browser (WebGL2 / GLSL 300 es)

> **Modalità:** *Learn by Doing* — Zero installazioni! Funziona in qualsiasi browser moderno (Chrome, Firefox, Safari) aprendo un singolo file HTML locale.  
> **Risultato finale:** un motore 3D in tempo reale basato su **Signed Distance Fields (SDF)**, **Sphere Tracing**, **Smooth CSG Blending (`smin`)**, **Soft Shadows**, **Ambient Occlusion**, **Normali al Tetraedro** e una modalità **Heatmap dei passi di Raymarching** per osservare dal vivo la divergenza SIMT ai bordi degli oggetti!

---

## Step 1 — Crea `sdf_raymarcher.html`

Copia il codice completo qui sotto in un file locale `sdf_raymarcher.html` e aprilo direttamente nel browser (doppio clic o `firefox sdf_raymarcher.html`).

```html
<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="UTF-8" />
  <title>Lab 01 — WebGL2 SDF Raymarching Engine</title>
  <style>
    body { margin: 0; background: #111; color: #eee; font-family: system-ui, sans-serif; overflow: hidden; }
    canvas { width: 100vw; height: 100vh; display: block; }
    #hud {
      position: fixed; top: 12px; left: 12px; padding: 10px 14px;
      background: rgba(15, 20, 30, 0.78); border: 1px solid #334; border-radius: 8px;
      font-size: 13px; line-height: 1.5; backdrop-filter: blur(6px);
    }
    label { cursor: pointer; display: block; margin-top: 4px; }
  </style>
</head>
<body>
  <canvas id="gl"></canvas>
  <div id="hud">
    <strong>WebGL2 SDF Raymarching Lab</strong><br/>
    Trascina il mouse per ruotare la camera.
    <label><input type="checkbox" id="heatmap" /> Mostra Heatmap Iterazioni (Divergenza Bordi)</label>
  </div>
<script>
const canvas = document.getElementById('gl');
const gl = canvas.getContext('webgl2');
if (!gl) alert('WebGL2 non supportato!');

const vsSrc = `#version 300 es
void main() {
    // Fullscreen Triangle senza VBO (tecnica standard GPU!)
    vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}`;

const fsSrc = `#version 300 es
precision highp float;
uniform vec2 u_res;
uniform float u_time;
uniform vec2 u_angle;
uniform int u_heatmap;
out vec4 fragColor;

float sdSphere(vec3 p, float r) { return length(p) - r; }
float sdBox(vec3 p, vec3 b) {
    vec3 q = abs(p) - b;
    return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0);
}
float sdTorus(vec3 p, vec2 t) {
    vec2 q = vec2(length(p.xz) - t.x, p.y);
    return length(q) - t.y;
}
float smin(float a, float b, float k) {
    float h = max(k - abs(a - b), 0.0) / k;
    return min(a, b) - h * h * k * 0.25;
}

// Restituisce vec2(distanza, materialId)
vec2 mapScene(vec3 p) {
    float plane = p.y + 1.0;

    // Oggetti animati fusi con Smooth Minimum (CSG organico!)
    vec3 spPos = p - vec3(sin(u_time * 1.2) * 0.9, 0.2 + sin(u_time * 2.0) * 0.25, 0.0);
    float dSphere = sdSphere(spPos, 0.55);

    vec3 boxPos = p - vec3(0.0, 0.0, 0.0);
    float dBox = sdBox(boxPos, vec3(0.55)) - 0.06; // rounded box

    float dTorus = sdTorus(p - vec3(0.0, 0.15, 0.0), vec2(1.15, 0.18));

    float dObj = smin(dBox, dSphere, 0.45);
    dObj = smin(dObj, dTorus, 0.25);

    return (plane < dObj) ? vec2(plane, 1.0) : vec2(dObj, 2.0);
}

// Normale con Gradiente al Tetraedro (4 valutazioni)
vec3 calcNormal(vec3 p) {
    const float h = 0.0008;
    const vec2 k = vec2(1.0, -1.0);
    return normalize(
        k.xyy * mapScene(p + k.xyy * h).x +
        k.yyx * mapScene(p + k.yyx * h).x +
        k.yxy * mapScene(p + k.yxy * h).x +
        k.xxx * mapScene(p + k.xxx * h).x
    );
}

// Soft Shadows SDF
float calcSoftShadow(vec3 ro, vec3 rd, float tmin, float tmax, float k) {
    float res = 1.0, t = tmin;
    for (int i = 0; i < 48 && t < tmax; ++i) {
        float h = mapScene(ro + rd * t).x;
        if (h < 0.001) return 0.0;
        res = min(res, k * h / t);
        t += clamp(h, 0.01, 0.25);
    }
    return clamp(res, 0.0, 1.0);
}

// Ambient Occlusion SDF (5 campioni lungo la normale)
float calcAO(vec3 p, vec3 n) {
    float occ = 0.0, sca = 1.0;
    for (int i = 0; i < 5; ++i) {
        float h = 0.02 + 0.12 * float(i) / 4.0;
        float d = mapScene(p + h * n).x;
        occ += (h - d) * sca;
        sca *= 0.85;
    }
    return clamp(1.0 - 2.5 * occ, 0.0, 1.0);
}

void main() {
    vec2 uv = (gl_FragCoord.xy - 0.5 * u_res) / u_res.y;

    float yaw = u_angle.x, pitch = clamp(u_angle.y, -0.35, 1.1);
    vec3 ro = vec3(cos(yaw)*cos(pitch), sin(pitch), sin(yaw)*cos(pitch)) * 4.2 + vec3(0.0, 0.4, 0.0);
    vec3 ta = vec3(0.0, 0.0, 0.0);
    vec3 ww = normalize(ta - ro);
    vec3 uu = normalize(cross(ww, vec3(0.0, 1.0, 0.0)));
    vec3 vv = cross(uu, ww);
    vec3 rd = normalize(uv.x * uu + uv.y * vv + 1.5 * ww);

    float t = 0.0, mat = -1.0;
    int steps = 0;
    for (int i = 0; i < 120; ++i) {
        steps = i;
        vec2 h = mapScene(ro + rd * t);
        if (h.x < 0.001) { mat = h.y; break; }
        t += h.x;
        if (t > 40.0) break;
    }

    if (u_heatmap == 1) {
        float heat = clamp(float(steps) / 80.0, 0.0, 1.0);
        vec3 hm = mix(vec3(0.05, 0.15, 0.6), vec3(1.0, 0.2, 0.05), heat);
        fragColor = vec4(hm, 1.0);
        return;
    }

    vec3 col = mix(vec3(0.55, 0.72, 0.92), vec3(0.18, 0.28, 0.48), clamp(rd.y * 1.5 + 0.3, 0.0, 1.0));
    if (mat > 0.0) {
        vec3 p = ro + rd * t;
        vec3 n = calcNormal(p);
        vec3 lDir = normalize(vec3(0.7, 0.9, 0.5));
        vec3 albedo = (mat < 1.5)
            ? mix(vec3(0.32), vec3(0.65), mod(floor(p.x*2.0) + floor(p.z*2.0), 2.0))
            : vec3(0.88, 0.38, 0.22);

        float diff = max(dot(n, lDir), 0.0);
        float sh   = calcSoftShadow(p + n * 0.01, lDir, 0.02, 12.0, 14.0);
        float ao   = calcAO(p, n);
        vec3 hVec  = normalize(lDir - rd);
        float spec = pow(max(dot(n, hVec), 0.0), 48.0) * sh;

        col = albedo * (diff * sh * vec3(1.15, 1.08, 0.98) + 0.25 * ao * vec3(0.5, 0.65, 0.9))
            + vec3(0.45) * spec;
        // Fog esponenziale
        col = mix(col, vec3(0.45, 0.58, 0.75), 1.0 - exp(-0.002 * t * t));
    }

    col = pow(clamp(col, 0.0, 1.0), vec3(1.0 / 2.2));
    fragColor = vec4(col, 1.0);
}
`;

function compile(type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(s);
    return s;
}
const prog = gl.createProgram();
gl.attachShader(prog, compile(gl.VERTEX_SHADER, vsSrc));
gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fsSrc));
gl.linkProgram(prog);
gl.useProgram(prog);

const vao = gl.createVertexArray();
gl.bindVertexArray(vao);

let yaw = 0.8, pitch = 0.35, dragging = false, lx = 0, ly = 0;
canvas.onmousedown = e => { dragging = true; lx = e.clientX; ly = e.clientY; };
window.onmouseup = () => dragging = false;
window.onmousemove = e => {
    if (!dragging) return;
    yaw += (e.clientX - lx) * 0.008;
    pitch += (e.clientY - ly) * 0.008;
    lx = e.clientX; ly = e.clientY;
};

function frame(ms) {
    if (canvas.width !== innerWidth || canvas.height !== innerHeight) {
        canvas.width = innerWidth; canvas.height = innerHeight;
        gl.viewport(0, 0, canvas.width, canvas.height);
    }
    gl.uniform2f(gl.getUniformLocation(prog, 'u_res'), canvas.width, canvas.height);
    gl.uniform1f(gl.getUniformLocation(prog, 'u_time'), ms * 0.001);
    gl.uniform2f(gl.getUniformLocation(prog, 'u_angle'), yaw, pitch);
    gl.uniform1i(gl.getUniformLocation(prog, 'u_heatmap'), document.getElementById('heatmap').checked ? 1 : 0);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
</script>
</body>
</html>
```

---

## Step 2 — Osservazioni di Architettura GPU

1. **Attiva la checkbox "Mostra Heatmap Iterazioni":** osserva gli aloni rosso fuoco attorno alle silhouette degli oggetti! Quei pixel sfiorano la superficie facendo decine di passi piccolissimi, mentre i pixel adiacenti dello stesso **Warp** colpiscono subito o mancano lo sfondo in pochi passi → **classica Divergenza SIMT nel Raymarching**.
2. **Fullscreen Triangle senza VBO:** nota nel Vertex Shader come generiamo un triangolo gigante usando solo `gl_VertexID` (0, 1, 2) senza alcun Vertex Buffer e senza la diagonale centrale di un Quad (evitando helper-lane overdraw lungo la diagonale!).
3. **Esercizio Extra:** aggiungi una ripetizione infinita con `vec3 q = p; q.xz = mod(p.xz + 2.0, 4.0) - 2.0;` per creare una foresta infinita di oggetti in $O(1)$!
