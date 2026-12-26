# Lab 02 — Analisi Forense di un Frame con RenderDoc & Validazione Sync/Layout

> **Modalità:** *Learn by Doing* — Un laboratorio pratico in due fasi:
> 1. **Fase A (Locale C++20, zero GPU driver richiesti):** un validatore/simulatore di **Padding `std140` vs `std430`** e di **Pipeline Hazards (RAW / WAR / WAW)** eseguibile con `g++ -std=c++20`.
> 2. **Fase B (Workflow RenderDoc reale):** guida passo-passo per catturare e debuggare un frame di qualsiasi applicazione OpenGL/Vulkan/DX12/WebGL con **RenderDoc**.

---

## Fase A — Simulatore di Layout `std140`/`std430` e Pipeline Hazards in C++20

Crea `gpu_validator.cpp` e compilalo in locale per toccare con mano gli offset reali della memoria GPU e le regole di sincronizzazione Vulkan 1.3 / DX12:

```cpp
// gpu_validator.cpp — Verifica Layout std140/std430 & Hazard Detector (Vulkan/DX12)
// Compilazione: g++ -O2 -std=c++20 gpu_validator.cpp -o gpu_validator && ./gpu_validator

#include <cstddef>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

// --- 1. Verifica Padding C++ vs GLSL std140 ---
struct BadUBO_CPP {
    float pos[3];      // offset 0 (12 B)
    float scale;       // offset 12 (4 B) -> OK, coincide con padding vec3
    float weights[4];  // offset 16 (16 B in C++ -> MA 64 B in GLSL std140!)
    float color[3];    // offset 32 in C++ -> MA offset 80 in GLSL std140!! BUG!
};

struct GoodUBO_CPP {
    alignas(16) float posAndScale[4]; // vec4 (offset 0..15)
    alignas(16) float weights[4];     // vec4 in GLSL (offset 16..31)
    alignas(16) float colorPad[4];    // vec4 (offset 32..47)
};

// --- 2. Simulatore Pipeline Hazard (RAW / WAR / WAW) ---
enum class Access { None, Read, Write };
struct PassOp { std::string passName; std::string stage; Access access; };

void analyzeHazards(const std::string& resourceName, const std::vector<PassOp>& ops) {
    std::cout << "\n=== Analisi Sincronizzazione Risorsa: " << resourceName << " ===\n";
    for (size_t i = 1; i < ops.size(); ++i) {
        const auto& prev = ops[i - 1];
        const auto& curr = ops[i];
        std::cout << "[" << prev.passName << " (" << prev.stage << ")] -> ["
                  << curr.passName << " (" << curr.stage << ")]: ";

        if (prev.access == Access::Write && curr.access == Access::Read) {
            std::cout << "HAZARD RAW! Richiede Execution Barrier + Memory Barrier (Cache Flush & Invalidate)\n";
        } else if (prev.access == Access::Read && curr.access == Access::Write) {
            std::cout << "HAZARD WAR! Richiede SOLO Execution Barrier (AccessMask = 0, no cache flush)\n";
        } else if (prev.access == Access::Write && curr.access == Access::Write) {
            std::cout << "HAZARD WAW! Richiede Execution Barrier + Memory Barrier\n";
        } else {
            std::cout << "RAR (Read-After-Read): Nessuna barriera necessaria (parallelo!)\n";
        }
    }
}

int main() {
    std::cout << "=== Verifica Struct UBO C++ vs GLSL std140 ===\n";
    std::cout << "BadUBO_CPP  -> sizeof=" << sizeof(BadUBO_CPP)
              << ", offsetof(color)=" << offsetof(BadUBO_CPP, color)
              << " (ATTENZIONE: in GLSL std140 color e' a offset 80!)\n";
    std::cout << "GoodUBO_CPP -> sizeof=" << sizeof(GoodUBO_CPP)
              << ", offsetof(colorPad)=" << offsetof(GoodUBO_CPP, colorPad)
              << " (PERFETTO: identico in C++, std140, std430 e HLSL cbuffer!)\n";

    analyzeHazards("ShadowMap_Depth2D", {
        {"ShadowPass",      "EARLY/LATE_FRAGMENT_TESTS", Access::Write},
        {"DeferredLight",   "FRAGMENT_SHADER",           Access::Read},
        {"VolumetricFog",   "COMPUTE_SHADER",            Access::Read},
        {"NextFrameClear",  "EARLY_FRAGMENT_TESTS",      Access::Write}
    });
    return 0;
}
```

Eseguilo:
```bash
g++ -O2 -std=c++20 gpu_validator.cpp -o gpu_validator && ./gpu_validator
```

---

## Fase B — Guida Passo-Passo alla Cattura e Ispezione di un Frame in RenderDoc

1. **Installa RenderDoc** (`sudo apt install renderdoc` su Linux oppure da [renderdoc.org](https://renderdoc.org/) su Windows).
2. **Lancia l'applicazione da RenderDoc:**
   - Scheda *Launch Application* → inserisci il percorso dell'eseguibile Vulkan/OpenGL/DX12 (oppure avvia Chrome con `--disable-gpu-sandbox` per catturare il Lab 01 WebGL2!).
   - Premi **F12** o **PrintScreen** per catturare un frame; doppio clic sulla miniatura catturata.
3. **Ispezione sistematica in 5 passi:**
   - **Passo 1 — Event Browser:** naviga l'albero dei Pass (`vkCmdBeginRendering` / `glDraw*`) usando le frecce su/giù per vedere l'immagine costruirsi un draw call alla volta.
   - **Passo 2 — Mesh Viewer:** verifica i vertici in *VS In* (Object Space) e *VS Out* (Clip Space). Attiva *Solid Shading* o *Wireframe* per confermare che la geometria non sia fuori frustum o capovolta.
   - **Passo 3 — Pipeline State:** controlla lo stato attivo di Rasterizer (Cull Mode, Front Face), Depth/Stencil (Depth Compare Op: `LESS` vs `GREATER` in Reverse-Z) e tutti i Descriptor/Buffer collegati.
   - **Passo 4 — Texture Viewer + Overlays:** seleziona il Color Target e attiva gli overlay diagnostici:
     - **Quad Overdraw:** evidenzia in rosso acceso i micro-triangoli che bruciano Helper Lanes!
     - **Depth Test:** evidenzia in verde i pixel che passano Early-Z e in rosso quelli scartati.
   - **Passo 5 — Pixel History & Shader Debugger:** fai clic destro su un pixel anomalo → *Pixel History* per vedere ogni draw call che lo ha toccato, poi clicca **Debug** per eseguire il Fragment Shader istruzione per istruzione!
