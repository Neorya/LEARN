# 03 — OpenGL Moderno: DSA (Direct State Access), AZDO & MultiDrawIndirect

L'OpenGL "classico" che si trova nei vecchi tutorial (`glBindBuffer` ovunque, 1 draw call per mesh, `glBufferData` ogni frame) soffre di enorme **CPU Driver Overhead**. L'**OpenGL 4.6 Core Moderno** con **DSA** e **AZDO** (*Approaching Zero Driver Overhead*, presentato da NVIDIA/Valve/AMD a GDC 2014) elimina quasi tutto questo overhead avvicinandosi alle performance di Vulkan/DX12.

---

## 1. DSA — Direct State Access (OpenGL 4.5+)

Il vecchio modello "Bind-to-Edit" di OpenGL era una macchina a stati globale piena di bug silenziosi: per modificare una texture o un buffer dovevi prima farne il bind (sporcandolo stato globale), poi modificarlo.

Con **DSA**, ogni oggetto si crea con `glCreate*` (non `glGen*`!) e si modifica direttamente tramite il suo handle senza alcun bind:

```cpp
// --- VECCHIO OPENGL (Bind-to-Edit: lento e fragile) ---
GLuint vbo;
glGenBuffers(1, &vbo);
glBindBuffer(GL_ARRAY_BUFFER, vbo);
glBufferData(GL_ARRAY_BUFFER, size, data, GL_STATIC_DRAW);

// --- OPENGL 4.5+ DSA (Direct State Access: pulito e moderno) ---
GLuint vbo = 0;
glCreateBuffers(1, &vbo);
glNamedBufferStorage(vbo, size, data, GL_DYNAMIC_STORAGE_BIT);

// Configurazione VAO con DSA (Separazione Vertex Format da Vertex Buffer!)
GLuint vao = 0;
glCreateVertexArrays(1, &vao);
glVertexArrayVertexBuffer(vao, /*bindingIndex=*/0, vbo, /*offset=*/0, sizeof(Vertex));
glVertexArrayElementBuffer(vao, ebo);

glEnableVertexArrayAttrib(vao, 0);
glVertexArrayAttribFormat(vao, 0, 3, GL_FLOAT, GL_FALSE, offsetof(Vertex, pos));
glVertexArrayAttribBinding(vao, 0, 0);

// Texture 2D con DSA (Immutable Storage!)
GLuint tex = 0;
glCreateTextures(GL_TEXTURE_2D, 1, &tex);
glTextureStorage2D(tex, mipLevels, GL_RGBA8, width, height);
glTextureSubImage2D(tex, 0, 0, 0, width, height, GL_RGBA, GL_UNSIGNED_BYTE, pixels);
glTextureParameteri(tex, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR);
glGenerateTextureMipmap(tex);
```

> **Perché `glNamedBufferStorage` è superiore a `glBufferData`?**
> `glNamedBufferStorage` crea un buffer **immutabile** (la dimensione non cambia mai): il driver non deve fare controlli di riallocazione o *buffer orphaning* ad ogni draw call, e abilita il **Persistent Mapping**.

---

## 2. AZDO: Persistent Mapped Buffers & Ring Buffering

Chiamare `glBufferSubData` o `glMapBuffer` ogni frame causa stalli di sincronizzazione CPU-GPU. Con **Persistent Mapping**, mappiamo un buffer una sola volta all'avvio e otteniamo un puntatore CPU fisso `void* ptr` che resta valido per tutta la durata dell'applicazione:

```cpp
constexpr GLbitfield flags = GL_MAP_WRITE_BIT | GL_MAP_PERSISTENT_BIT | GL_MAP_COHERENT_BIT;
glCreateBuffers(1, &frameUBO);
glNamedBufferStorage(frameUBO, sizeof(FrameData) * 3, nullptr, flags);
FrameData* mappedPtr = static_cast<FrameData*>(
    glMapNamedBufferRange(frameUBO, 0, sizeof(FrameData) * 3, flags)
);
```

**Sincronizzazione Triple-Buffered (Ring Buffer):** dividiamo il buffer in 3 slice (Frame 0, 1, 2). Prima di scrivere nella slice `frameIdx % 3`, attendiamo solo la fence del frame di 3 giri fa usando `GLsync` (`glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0)` + `glClientWaitSync`): **zero stalli della pipeline!**

---

## 3. UBO vs SSBO e Trappole di Layout (`std140` vs `std430`)

| Caratteristica | UBO (`uniform`) | SSBO (`buffer`) |
| :--- | :--- | :--- |
| Dimensione massima garantita | 16 KB (tip. 64 KB) | **128 MB – diversi GB (VRAM)** |
| Accesso | Read-Only (veloce in constant cache) | **Read / Write + Atomics** |
| Array a dimensione dinamica | No | Sì (`Item items[];`) |
| Layout di memoria | `std140` | **`std430` (molto più compatto!)** |

### Trappola Mortale di `std140` (Causa #1 di bug shader!)
In **`std140`**:
1. Un `vec3` ha allineamento di **16 byte** (come un `vec4`!). Mai usare `vec3` in una struct condivisa C++/GLSL senza padding esplicito: usa `vec4` oppure `vec3` + `float` impacchettato!
2. Ogni elemento di un **array** (es. `float weights[16]`) viene arrotondato a **16 byte** (spreco del 75% di memoria!).
In **`std430`** (disponibile solo per SSBO), gli array di scalari/struct non hanno il padding forzato a 16 byte per elemento, quindi `float weights[]` occupa esattamente 4 byte per elemento come in C++.

---

## 4. GPU-Driven Rendering: `glMultiDrawElementsIndirect` (MDI)

In un renderer classico, 10.000 oggetti = 10.000 chiamate `glDrawElements` dalla CPU (CPU-bound!).
Con **AZDO + MDI**:
1. Tutte le mesh vengono impacchettate in **un unico mega-VBO e un unico mega-EBO**.
2. I parametri di draw risiedono in un SSBO (`GL_DRAW_INDIRECT_BUFFER`):
   ```cpp
   struct DrawElementsIndirectCommand {
       uint32_t count;         // numero indici
       uint32_t instanceCount; // numero istanze (0 se cullato dal Compute Shader!)
       uint32_t firstIndex;    // offset nel mega-EBO
       int32_t  baseVertex;    // offset nel mega-VBO
       uint32_t baseInstance;  // indice nella tabella per-object transforms/materials!
   };
   ```
3. Un **Compute Shader** esegue il Frustum + Hi-Z Occlusion Culling su tutti i 10.000 oggetti in parallelo su GPU e scrive `instanceCount = 0` per quelli invisibili (o compatta il buffer con `atomicAdd`).
4. La CPU emette **UNA SOLA DRAW CALL** per l'intera scena:
   ```cpp
   glMemoryBarrier(GL_COMMAND_BARRIER_BIT | GL_SHADER_STORAGE_BARRIER_BIT);
   glBindBuffer(GL_DRAW_INDIRECT_BUFFER, indirectCmdBuffer);
   glMultiDrawElementsIndirect(GL_TRIANGLES, GL_UNSIGNED_INT, nullptr, maxDraws, 0);
   ```
5. Nel Vertex Shader si legge `gl_DrawID` (o `gl_BaseInstance`) per indicizzare lo SSBO delle matrici Model e l'handle della **Bindless Texture** (`GL_ARB_bindless_texture`, un `uint64_t` passato direttamente via buffer senza mai chiamare `glBindTextureUnit`!).
