# Verifizierte Quellen-Übersicht (`SOURCES.md`)

> **Qualitäts- & Ehrlichkeitspflicht (Zero AI-Slop):** Jede in diesem Repository dokumentierte Technik stammt aus tatsächlich abgerufenen, vollständig ausgewerteten Transkripten verifizierter menschlicher Blender-Artists (2019–2026) sowie direkter Live-Introspektion von **Blender 5.2.3 LTS** (`blender.exe --background`) und offizieller Blender-5.x-Dokumentation. Ältere Blender-2.79-Videos (< 2019) wurden strikt herausgefiltert.

## Gesamtstatistik

| Kennzahl | Wert |
| --- | --- |
| **Ausgewertete YouTube-Videos** | **57** (alle mit echtem Transkript, 100 % ≥ 2019) |
| **Ausgewertete Transkript-Wörter** | **164,422** Wörter |
| **Gesamt-Videolaufzeit** | **15.2 Stunden** (909 Minuten) |
| **Zeitraum** | **2019–2026** |
| **Verifizierte Creator-Kanäle** | **31** (Englisch & Deutsch) |
| **Live verifizierte Ziel-Engine** | **Blender 5.2.3 LTS** (Build `2026-10-22`, deutsche UI + `bpy`-API) |

### Verteilung nach Fachbereich

| Bereich | Playbook | Videos | Wörter |
| --- | --- | ---: | ---: |
| Domain 1: Render-Engine (Cycles), AgX Color Management, Compositing & Video-Export | `kb/01_render_color_compositing.md` | 12 | 32,150 |
| Domain 2: Cinematic Lighting, Gobos, HDRI & Volumetrics | `kb/02_lighting_and_atmosphere.md` | 12 | 42,998 |
| Domain 3: Fotorealistische Materialien, PBR, Shader & Surface Imperfections | `kb/03_materials_and_imperfections.md` | 11 | 26,317 |
| Domain 4: Kamera-Physik, Anti-Roboter-Animation, Rigging & Motion Blur | `kb/04_camera_animation_video.md` | 9 | 24,571 |
| Domain 5: Geometrie, Bevels, Weighted Normals, Geometry Nodes & Physik/VFX | `kb/05_modeling_geonodes_experiments.md` | 13 | 38,386 |

---

## Domain 1: Render-Engine (Cycles), AgX Color Management, Compositing & Video-Export
*Playbook:* `kb/01_render_color_compositing.md`

### 1. Best Cycles Render Settings Explained in 3 Minutes (Blender 4.5 Tutorial)
- **Kanal:** Afternoon CG | **Jahr:** 2025 | **Dauer:** 3:27 | **Transkript:** 571 Wörter | **ID:** `EKb5G_Efunw`
- **URL:** https://www.youtube.com/watch?v=EKb5G_Efunw
- **Wichtigste extrahierte Erkenntnisse:**
  - Adaptive Sampling Noise Threshold 0.1 für schnelle denoised Stills vs. 0.01 bei starkem Noise oder ohne Denoiser; niedrig mit ca. 100 Max Samples starten und bei Bedarf erhöhen.
  - Denoiser-Auswahl: OptiX für schnelle Video-Renders, OpenImageDenoise (OIDN) für Einzelbilder mit höherer Detailtreue.
  - Light Paths: Volume Bounces immer auf 0 (selbst mit Nebel/Fog); Transparent Bounces auf 10-20 statt 3 gegen schwarze Schatten in Laub/Pflanzen; Glossy 6, Diffuse 5, Translucent/Transmission 8.
  - Caustics abschalten wenn Effekt minimal; Fast GI Approximation einschalten wenn optisch kaum Unterschied; Persistent Data für Videos, Render Region für schnelle Previews, PNG statt Default-JPEG.

### 2. 10 Easy Ways to Render Faster in Blender
- **Kanal:** Blender Guru | **Jahr:** 2025 | **Dauer:** 9:01 | **Transkript:** 1,510 Wörter | **ID:** `kIW648Cfo18`
- **URL:** https://www.youtube.com/watch?v=kIW648Cfo18
- **Wichtigste extrahierte Erkenntnisse:**
  - Instancing mit Alt+D statt Shift+D reduziert Lade-/Renderzeit bei tausenden Kopien um bis zu 95 %; Camera/Frustum Culling unter Simplify + Objekt-Sichtbarkeit spart bis zu 30 %.
  - Adaptive Sampling Noise Threshold 0.03 statt Default 0.01 bringt 64 % schnellere Renders bei ununterscheidbarer Qualität (Werte > 0.03 riskieren fleckige Schatten in Animationen).
  - Dünnes Fensterglas braucht keine Caustics: Shadow unter Ray Visibility deaktivieren bringt mehr Licht und bis zu 66 % kürzere Renderzeit; Indirect Light Clamping zähmt Fireflies.
  - GPU-Only ist schneller als CPU+GPU (CPU+GPU war 6 % langsamer); GPU auch für Denoiser und Compositor aktivieren; Persistent Data für Animationen einschalten.
  - Fast GI Approximation spart 23 % bei 2 Bounces (fast identisch) bzw. 77 % bei 1 Bounce; 4K statt 8K Texturen (oder Simplify Texture Limit) und Decimate-Modifikator (Ratio 0.1 -> 60 % schneller) verhindern VRAM-/Geometrie-Flaschenhälse.

### 3. Render 2995x faster in Cycles // Blender Tutorial
- **Kanal:** CGMatter | **Jahr:** 2024 | **Dauer:** 6:15 | **Transkript:** 2,028 Wörter | **ID:** `kYOsR9Kb8Ek`
- **URL:** https://www.youtube.com/watch?v=kYOsR9Kb8Ek
- **Wichtigste extrahierte Erkenntnisse:**
  - GPU (OptiX) steigert die Sample-Rate um Faktor 10-20 gegenüber CPU; Animated Noise Seed (Uhr-Icon) verhindert statisches Rauschmuster über Animationsframes.
  - Max Bounces ab 4-5 machen Glas transparent (0 = schwarz); Simplify Subdivisions auf 1-3, Texture Limit 2048, Camera + Distance Culling sowie reduzierte Haar-/Kurvensegmente sparen massiv Compute.
  - PNG-Kompression bremst Schreibzeiten extrem (für Speed compression=0) — deutlich besser ist OpenEXR 16-Bit Half Float mit DWAA-Codec und RGB ohne unnötigen Alpha-Kanal.
  - VRAM- und Batch-Optimierung: Viewport auf Wireframe beim Rendern, Unused Data-Blocks bereinigen und Headless CLI-Rendering (blender -b file.blend -a) nutzen.

### 4. Beginner Blender 4.0 Tutorial - Part 8: Rendering!
- **Kanal:** Blender Guru | **Jahr:** 2023 | **Dauer:** 26:50 | **Transkript:** 5,327 Wörter | **ID:** `D2rZljDYGdM`
- **URL:** https://www.youtube.com/watch?v=D2rZljDYGdM
- **Wichtigste extrahierte Erkenntnisse:**
  - Cycles (Path Tracing) liefert im Gegensatz zu EEVEE (Rasterizer) physikalisch echtes Bounce-Lighting, echte Reflexionen, Contact-Hardening-Schatten und Mikro-Schatten auf Kleinteilen.
  - GPU-Backend-Auswahl: OptiX ab NVIDIA RTX 2000+, CUDA für ältere NVIDIA, HIP für AMD, oneAPI für Intel, Metal für Apple; OpenData Benchmark (opendata.blender.org) dient dem Hardware-Vergleich.
  - Viewport Denoising (OptiX schnell, Intel OIDN langsamer) ermöglicht nahezu Echtzeit-Look-Dev in Cycles.
  - Look-Dev-Regeln gegen Plastik-Look: Sättigung moderat (~0.8), Metallic strikt binär (0 oder 1), organisches/weiches Material über Subsurface Scattering (Weight 1.0, angepasster Radius statt Haut-Default, realistischer Scale 0.005-0.01).

### 5. Blender 5.0’s New Color System Changes Everything!
- **Kanal:** SouthernShotty | **Jahr:** 2025 | **Dauer:** 9:44 | **Transkript:** 2,126 Wörter | **ID:** `LLDm9k-xUQ4`
- **URL:** https://www.youtube.com/watch?v=LLDm9k-xUQ4
- **Wichtigste extrahierte Erkenntnisse:**
  - Blender 5.x bietet nativen Support für ACES 2.0 View Transforms sowie wählbaren File Working Space (Linear Rec.709, Linear Rec.2020, ACEScg); Working Space nur zu Projektbeginn umstellen, sonst bei Linear Rec.709 bleiben.
  - Standard clippt helle Farben in grelles Cyan/Gelb/Magenta; AgX bewahrt Verläufe sauber aber entsättigt Highlights stark; ACES 2.0 liefert sattere/punchigere Farben, braucht aber oft ca. +0.75 Exposure-Anhebung.
  - Der flache, leicht vergraute Basis-Look von AgX/ACES ist kein Fehler, sondern entspricht Hollywood-Log-Footage zum Erhalt maximaler Grading-Reserven.
  - Schneller nativer Anti-Grau-Fix über Farbmanagement -> Kurven verwenden: rechten Weißpunkt nach links ziehen, sanfte S-Kurve für Kontrast und dezenter Kanal-Shift (z. B. Blau in Mitteltönen).

### 6. The Secret to Rendering Vibrant Colors with AgX in Blender is the Raw Workflow
- **Kanal:** CG Cookie – Learn Blender | **Jahr:** 2024 | **Dauer:** 14:26 | **Transkript:** 3,147 Wörter | **ID:** `hS7uaTquwWc`
- **URL:** https://www.youtube.com/watch?v=hS7uaTquwWc
- **Wichtigste extrahierte Erkenntnisse:**
  - Physikalisches RGB-Display-Limit: Maximale Helligkeit und maximale Farbigkeit schließen sich aus; leuchtende Farbwirkung entsteht durch Kontext (Umgebungslicht, Haze), Fresnel oder Camera-Ray-Emissions-Hacks.
  - Erste Schritte unter AgX: korrekte Belichtung für die Ziel-Farbe wählen und Look-Presets (AgX - Punchy / High Contrast) nutzen.
  - Raw-Workflow im 32-Bit-Compositor: View Transform auf Raw stellen und Convert Color Space (Linear Rec.709 -> AgX) im Compositor einfügen, um Pre-Transform (Exposure, Color Boost, White Balance, Glare) und Post-Transform (Curves, Hue/Sat, Feuer-Orange-Korrektur, Lens Distortion, Vignette, Grain) exakt zu trennen.
  - Post-Transform-Edits sind destruktiv und sparsam am Ende der Pipeline einzusetzen; für DaVinci Resolve oder Nuke stattdessen lineares EXR ohne Transform exportieren.

### 7. How to "Fix" Blender's AgX and Render Exact Colors - Hue Skewing and Rotation Explained
- **Kanal:** CG Cookie – Learn Blender | **Jahr:** 2026 | **Dauer:** 10:28 | **Transkript:** 2,237 Wörter | **ID:** `bIYysN4KheI`
- **URL:** https://www.youtube.com/watch?v=bIYysN4KheI
- **Wichtigste extrahierte Erkenntnisse:**
  - Der Abney-Effekt lässt entsättigte Farben visuell im Farbton driften (Rot->Magenta, Grün->Cyan, Blau->Violett); Blenders AgX kompensiert dies per eingebauter Hue-Rotation (Path to White), was filmisch wirkt, aber Markenfarben oder Feuer verschieben kann.
  - Transform-Vergleich: Standard und Filmic erzeugen Neon-Spikes; Khronos PBR Neutral bricht bei farbigem/realistischem Licht; AgX schützt Highlights am besten; ACES 2.0 ist ein großer Fortschritt gegenüber ACES 1.0.
  - Fix für exakte Farben: Kontext gezielt entsättigen statt Ziel-Sättigung zu überdrehen, im Raw-Compositor Hue/Sat aus Standard/Filmic mit Highlights aus AgX mischen, oder alternative OCIO-Configs (AgX Kraken, Kraken 800T, Parametric AgX / PixelManager) nutzen.

### 8. Color Grading and Compositing in Blender 4.5 (comprehensive tutorial)
- **Kanal:** Spencer Magnusson | **Jahr:** 2025 | **Dauer:** 28:56 | **Transkript:** 4,948 Wörter | **ID:** `vzbyoSbkc4Y`
- **URL:** https://www.youtube.com/watch?v=vzbyoSbkc4Y
- **Wichtigste extrahierte Erkenntnisse:**
  - Pre-Render-Checks: Compositor Device auf GPU setzen, Clipping per False Color prüfen (Hauptmotiv in mittleren Bereichen ohne reines Schwarz/Weiß halten) und Depth-Pass (1 Sample, braucht Blur/Anti-Aliasing + Map Range) vs. geglättetem Mist-Pass (0..1) unterscheiden.
  - Beweis der Scene-Linear-Reihenfolge: Exposure (+4) vor Convert Color Space (AgX) bleibt natürlich, danach bricht das Bild im SDR-Bereich auseinander; Color Balance im ASC-CDL-Modus (Offset/Power/Slope) für HDR verwenden.
  - Glare (Bloom/Ghosts) über Highlights-Ausgang sauber auf echte Lichtquellen begrenzen (High Quality) und per Mix-Add stapeln; Lens Distortion sehr subtil halten (max. 0.05).
  - Prozeduraler Grain nativ im Compositor über White Noise / Voronoi (4D mit #frame im W-Socket) + RGB to BW und per Separate Color (Luminanz) + invertierter Float Curve gezielt in die Schatten maskieren; beim Scope-Grading (Waveform/Vektorskop, 50 Samples) Grain und Lens Distortion stummschalten.
  - Aspektunabhängige Vignette über Image Coordinates (Normalized) -> Vector Math (Add -0.5) -> Length -> Float Curve -> Clamp -> Color Balance Factor.

### 9. Tutorial: Real-time EXR Workflow | DaVinci Resolve + Blender
- **Kanal:** Polyfjord | **Jahr:** 2021 | **Dauer:** 14:23 | **Transkript:** 2,428 Wörter | **ID:** `-UjJqwwMJc8`
- **URL:** https://www.youtube.com/watch?v=-UjJqwwMJc8
- **Wichtigste extrahierte Erkenntnisse:**
  - PNG backt die View Transform ein und clippt alle Highlight-Daten > 1.0 unwiederbringlich; OpenEXR speichert lineare Floating-Point-Daten, sodass Überbelichtungen im Grading vollständig gerettet werden können.
  - Format-Benchmark: OpenEXR 16-Bit Half Float mit DWAA-Codec ist kleiner und schneller geschrieben als PNG und visuell praktisch verlustfrei (vs. EXR ZIP ~22 MB/Frame und EXR MultiLayer ZIP ~69 MB/Frame in HD).
  - Für flüssiges Echtzeit-Playback von EXR-Sequenzen dient der kostenlose Open-Source-Viewer DJV mit direkt geladener Blender config.ocio; in DaVinci Resolve erfolgt heute modernes OCIO/AgX/ACES-2.0-Mapping statt der alten 2021er Filmic-LUTs.

### 10. Export animation renders the RIGHT way in Blender!
- **Kanal:** Brandon 3D | **Jahr:** 2021 | **Dauer:** 12:10 | **Transkript:** 2,221 Wörter | **ID:** `UH-zqJ2Jx64`
- **URL:** https://www.youtube.com/watch?v=UH-zqJ2Jx64
- **Wichtigste extrahierte Erkenntnisse:**
  - Animationen niemals direkt als Video aus Cycles rendern: bei Absturz geht alles verloren, keine Live-Kontrolle und kein Einzel-Frame-Rerender möglich — immer zuerst Bildsequenz, dann VSE-Encoding.
  - Beim VSE-Export unter Nachbearbeitung zwingend Sequenzer aktivieren und Compositor deaktivieren (verhindert doppeltes Compositing).
  - FFmpeg-Studio-Settings: Container MPEG-4 statt Matroska (MKV), Codec H.264, Qualität Perceptually Lossless (PERC_LOSSLESS), Encoding Speed Slowest/Best (BEST), Audio AAC/MP3.
  - Transparenter Video-Export benötigt Film -> Transparent, RGBA-Bildsequenz und einen Alpha-fähigen Video-Codec (z. B. PNG/ProRes statt H.264).

### 11. How to Render a Blender Animation as an MP4 Video  (Blender 5.1)
- **Kanal:** Kylsonn Batista | **Jahr:** 2026 | **Dauer:** 4:23 | **Transkript:** 637 Wörter | **ID:** `Qls5oAS6TWM`
- **URL:** https://www.youtube.com/watch?v=Qls5oAS6TWM
- **Wichtigste extrahierte Erkenntnisse:**
  - Blender 5.x Export-UI-Änderung: Ausgabe-Eigenschaften trennen jetzt explizit Medientyp (media_type: IMAGE für Bildsequenz vs. VIDEO für FFmpeg/MP4).
  - Bestätigter Crash-Schutz-Workflow in Blender 5.x: erst Bildsequenz in dedizierten Ordner rendern (und während des Renders stichprobenartig auf Glitches prüfen), danach im Video-Sequenzer zu MPEG-4 / H.264 (High Quality) zusammenfügen.
  - Praktische Cycles-Startwerte: GPU Compute, Denoise an, Max Samples auf 128 statt Default 4096, Persistent Data an (RAM-Verbrauch beachten), 4K bequem über 200 % Skalierung bei 1080p.

### 12. 10 Tips to make Your 3D Render more Cinematic
- **Kanal:** CG Boost | **Jahr:** 2020 | **Dauer:** 30:57 | **Transkript:** 4,970 Wörter | **ID:** `W07u4S8xJXs`
- **URL:** https://www.youtube.com/watch?v=W07u4S8xJXs
- **Wichtigste extrahierte Erkenntnisse:**
  - Cinematic Compositing-Grundrezept: sanfte Vignette über Ellipse Mask -> Gaussian Blur (~40 % relativ) -> Mix (Multiply) mit feinem Factor.
  - Subtiler Film Grain wird über den Blend-Modus Overlay eingemischt (in Blender 5.2 prozedural statt externer Rauschtextur).
  - Filmische RGB-Kurven: Blau-Kanal in den Tiefen leicht anheben, Grün-Kanal in den Highlights minimal absenken (wärmere Orange-/Hauttöne) plus dezenter Gesamtkontrast.
  - Cinematic Widescreen-Format 2560x1080 (~21:9) und Kompositions-Spiegeltest via Flip-Node im Compositor; veraltete 2020er EEVEE-Bloom-Checkbox wird in Blender 5.2 durch CompositorNodeGlare (Bloom) ersetzt.

---

## Domain 2: Cinematic Lighting, Gobos, HDRI & Volumetrics
*Playbook:* `kb/02_lighting_and_atmosphere.md`

### 1. Blender Lighting Tutorial (from Cinematic Lighting course) | (1/5)
- **Kanal:** Gleb Alexandrov | **Jahr:** 2023 | **Dauer:** 19:19 | **Transkript:** 3,134 Wörter | **ID:** `1lsuB-teZ0E`
- **URL:** https://www.youtube.com/watch?v=1lsuB-teZ0E
- **Wichtigste extrahierte Erkenntnisse:**
  - Kill the default gray world ambient light (Strength = 0) and build cinematic lighting from scratch using a dual-viewport setup (Material Preview for positioning + Cycles GPU/OptiX Rendered Camera View with Ctrl+B Render Region and overlays hidden).
  - Reverse Key Lighting (Upstage Lighting / 'shooting into shadows'): place the dominant key light on the opposite side of the subject from the camera so shadows fall toward the camera, revealing 3D form in 9 out of 10 shots.
  - Direct neural link between light size and shadow softness: larger emission surface stretches the light-to-shadow gradient (soft/ambient), while smaller size collapses it into razor-sharp shadows.
  - Orbit lights effortlessly around subjects by setting Pivot Point (.) to 3D Cursor, Shift+Right-Click on the subject, and pressing R+Z.
  - Keep 'Cast Shadows' enabled on Cycles lights and be careful with Indirect Light Clamping so valuable Cycles bounce rays are not clipped prematurely.

### 2. Cinematic Lighting in Environments
- **Kanal:** Gleb Alexandrov | **Jahr:** 2026 | **Dauer:** 49:09 | **Transkript:** 6,663 Wörter | **ID:** `OCuABMuWKg0`
- **URL:** https://www.youtube.com/watch?v=OCuABMuWKg0
- **Wichtigste extrahierte Erkenntnisse:**
  - 4-trait cinematic lighting formula: Non-flat, Compositional Idea (squint to judge 2D light masks), Moody, and Realistic (every light layer must be motivated by an opening/source).
  - Decouple outdoor sky brightness from interior ambient fill in the World shader using Light Path (Is Camera Ray) -> Mix Shader (e.g., Strength 0.1 for ambient GI vs. Strength 5.0 bluish sky for camera rays); black out unwanted openings with near-black blocker cubes (Emission value ~0.00x, disabling shadow visibility where needed).
  - Layer motivated light systematically: cool Skylight Area Lights (8000K+) with calibrated Custom Distance falloff -> sharp warm Sun Spotlights (radius 0.05 m, 4200-4500K) -> subtle warm Fake-GI Point Lights (no shadows, Volume Scatter influence = 0) mimicking wall bounces.
  - In EEVEE 5.x, combine Screen-Space Raytracing (Steps = 24, Fast GI Distance 3-4 m) with a baked Light Probe Volume (raise Surfel Resolution from default 20 to 80-120) so indirect GI never pops/flickers when light pools leave the screen.
  - For atmospheric haze, use a local Volume Cube (Display As: Bounds, Principled Volume Density <= 0.1, positive Anisotropy for gradients), zero out Volume Scatter influence on all Fake-GI point lights so they do not reveal themselves as glowing orbs, and finish with real-time Compositor Glare (Bloom), Exposure, and Vignette.

### 3. A Simple Trick for Eye-catching Lighting | Blender Tutorial
- **Kanal:** Gleb Alexandrov | **Jahr:** 2024 | **Dauer:** 14:33 | **Transkript:** 2,433 Wörter | **ID:** `WCDivomGuV4`
- **URL:** https://www.youtube.com/watch?v=WCDivomGuV4
- **Wichtigste extrahierte Erkenntnisse:**
  - Break mundane/flat renders using 'a little bit of light and a lot of darkness' — concentrated Light Leaks / Pools of Light that create bold tonal contrast.
  - Reduce Area Light Spread (beam angle) to focus rays nearly parallel like distant sunlight, carving tight pools of light without spill; use Shift+T to interactively track lights to the 3D cursor.
  - Make light pools extra 'hot' so Cycles GI turns those illuminated wall/floor patches into motivated, colored secondary softboxes that bounce soft fill onto nearby subjects.
  - Create procedural dappled light directly on a Cycles Area Light using Use Nodes -> Texture Coordinate (Reflection vector!) -> Mapping -> 4D Noise Texture (with W evolution) -> ColorRamp -> Emission Color.
  - ColorRamp stops can hold HDR values greater than 1.0 (while dark stops carry cool blue/green tints) to create ultra-contrasty, high-dynamic-range dappled sunlight in a single Area Light.

### 4. Fundamentals of Lighting in Blender
- **Kanal:** Blender Guru | **Jahr:** 2026 | **Dauer:** 43:25 | **Transkript:** 9,256 Wörter | **ID:** `ENnEYoUpFfU`
- **URL:** https://www.youtube.com/watch?v=ENnEYoUpFfU
- **Wichtigste extrahierte Erkenntnisse:**
  - Master the four core traits of lighting: Position, Falloff, Size, and Color — always kill default gray world light (Strength = 0) and lock camera framing first because lighting is strictly view-dependent.
  - Embrace shadow to communicate 3D form; never blindly follow textbook '50% fill' ratios, and ALWAYS isolate lights (hide all others with H) before adjusting any individual lamp.
  - Inverse Square Law: doubling distance cuts light intensity to 25% (1/4). Place a light close to the subject for rapid storytelling falloff/focal priority, or pull it far away and increase wattage for uniform illumination.
  - Light size/radius controls detail vs. form perception: small radius (sharp shadows) accentuates scratches, rivets, normal maps, and harshness; large radius (soft shadows) emphasizes overall form and hides surface flaws.
  - Use native Kelvin Temperature (1500K candle, 2000-2500K incandescent, ~5500K daylight, higher = blue sky) for grounded natural lighting, and reserve the RGB color wheel for urban/sci-fi/club looks; stage objects on dark/matte or RGB-Curves-darkened textured ground planes to control GI bounce and keep silhouettes crisp.

### 5. How to Make Studio Lighting in Blender
- **Kanal:** Blender Guru | **Jahr:** 2020 | **Dauer:** 23:55 | **Transkript:** 4,814 Wörter | **ID:** `5UCc3Z_-ibs`
- **URL:** https://www.youtube.com/watch?v=5UCc3Z_-ibs
- **Wichtigste extrahierte Erkenntnisse:**
  - Use longer focal lengths (e.g., 80-100 mm) and camera Shift Y/X for product/furniture renders to avoid perspective distortion, then kill default gray world strength to 0.
  - Build an infinite studio backdrop (Hohlkehle) from a single Plane: extrude rear edge up (E, Z), apply a Bevel modifier with high segments/offset, and Shade Smooth; pull the key light far away + higher power to minimize Inverse Square Law falloff across the backdrop.
  - Check exposure objectively using Color Management -> View Transform: False Color (gray = ~0 EV properly exposed, cyan = -1 EV, green = +1 EV, yellow/red = overexposed) and switch Look to High Contrast (in Blender 5.2: AgX + AgX - High Contrast).
  - Isolate secondary accent/rim lamps (H to hide others) and position them behind/beside the backdrop so they sculpt edges without spilling onto the cyclorama.
  - Restore crisp contact shadows washed out by GI bounce by setting World Ambient Occlusion Distance from 10 m down to 0.2 m, enabling the AO Render Pass, and multiplying it in the Compositor at factor 0.3-0.4.

### 6. How to Light Almost Anything in Blender #b3d
- **Kanal:** CG Boost | **Jahr:** 2026 | **Dauer:** 7:24 | **Transkript:** 1,255 Wörter | **ID:** `HN2B92Sl0hQ`
- **URL:** https://www.youtube.com/watch?v=HN2B92Sl0hQ
- **Wichtigste extrahierte Erkenntnisse:**
  - Start from a completely black world shader so the 3-point Area Light (softbox) setup carries 100% of the modeling and contrast.
  - Key Area Light: positioned above and ~45 degrees off to one side, creating directional gradients across flat planes and multi-axis wrap gradients across curved forms.
  - Fill Area Light: duplicated to the opposite (shadow) side, scaled considerably larger with lower power so shadows never crush to pure unreadable black while keeping directional dominance.
  - Rim / Back Area Light: placed behind the subject with higher power to trace a crisp silhouette highlight that separates the subject from complex or dark backgrounds.
  - Three-point lighting is a reliable floor against bad lighting rather than the ceiling — organize lighting collections upfront to rapidly iterate and compare setups.

### 7. How to Use Light Gobos in Blender 💡
- **Kanal:** Ryan King Art | **Jahr:** 2025 | **Dauer:** 20:25 | **Transkript:** 5,369 Wörter | **ID:** `9Zus4hAo7Ck`
- **URL:** https://www.youtube.com/watch?v=9Zus4hAo7Ck
- **Wichtigste extrahierte Erkenntnisse:**
  - Cycles Spot Light Gobo node chain: Texture Coordinate (Normal) -> Mapping (Location X=0.5, Y=0.5, Value->Scale) -> Image Texture (Single Image, NOT UDIM Tiles; Extension: Clip/Extend) -> Alpha -> Invert Color -> Math (Multiply, never Add) -> Emission Strength.
  - Using Normal coordinates (+ 0.5 X/Y offset) decouples Gobo texture scale from the Spotlight's Spot Size cone angle, allowing independent cone and pattern sizing.
  - Spotlight Radius (shadow_soft_size) acts as Gobo focus/blur: keep very low for sharp shadows, or nudge slightly up to hide image pixelation and simulate natural soft foliage shadows.
  - Procedural Cycles Gobos without external images: Noise Texture (high Scale, Detail, Roughness) + tight ColorRamp for forest canopy; Wave Texture (X/Y) + tight ColorRamp for window blinds.
  - EEVEE Gobo workaround (since light shader nodes do not work in EEVEE): place a physical Image Mesh Plane (or black Principled BSDF plane driven by Noise/Image -> ColorRamp -> Alpha) directly in front of the lamp.

### 8. Gobos Beleuchtungen in Blender | Viel Effekt - Minimaler Aufwand `[DE]`
- **Kanal:** Geblendert | **Jahr:** 2024 | **Dauer:** 9:14 | **Transkript:** 1,604 Wörter | **ID:** `2G2t6ceGZs8`
- **URL:** https://www.youtube.com/watch?v=2G2t6ceGZs8
- **Wichtigste extrahierte Erkenntnisse:**
  - Spot Light Use Nodes for Gobos works only in Cycles (not EEVEE); feed any high-contrast B&W texture (e.g., glass blocks or tree silhouettes) through a ColorRamp into Emission Color/Strength for instant window-light realism.
  - Adjust Spot Radius (shadow_soft_size) to simulate realistic distance-dependent shadow blur, Spot Blend for edge softness, and rotate the projected pattern cleanly around the local beam axis with R -> Z -> Z.
  - Massive Cycles render-time advantage: replacing closed interior rooms with real glass windows (which trap rays and can require ~10,000 samples / 3+ hours) by an open set + Spot Gobo projection achieves noise-free results in just a few hundred samples.

### 9. Modern Lighting Techniques in Blender
- **Kanal:** Ducky 3D | **Jahr:** 2022 | **Dauer:** 18:06 | **Transkript:** 3,392 Wörter | **ID:** `y6WKm62mhIo`
- **URL:** https://www.youtube.com/watch?v=y6WKm62mhIo
- **Wichtigste extrahierte Erkenntnisse:**
  - Lighting look is inseparable from material roughness: ultra-soft editorial/product lighting requires matte/rough diffusing materials (concrete, stucco) rather than glossy metals.
  - Pair bright directional key lights (Spot or rectangular/skinny Area Lights) with ultra-low ambient fill — either a soft interior HDRI at Strength = 0.015 or a Nishita Sky Texture with Sun Intensity = 0 and Strength = 0.24-0.30.
  - For crisp botanical shadows through an alpha plant plane or architectural streaks using Area Lights, tighten Area Light Spread to 1 degree (sharp cutout) or 5 degrees (defined beam with soft edge); default 180 degrees completely erases the shadow pattern.
  - Use real-world IES photometric profiles (ShaderNodeTexIES plugged into Point Light Emission Strength, sourced from ieslibrary.com) for authentic architectural fixture falloff patterns.

### 10. Everything About Volumetrics in Blender - Tutorial
- **Kanal:** Thridigi | **Jahr:** 2025 | **Dauer:** 5:24 | **Transkript:** 1,101 Wörter | **ID:** `A8KkY9zLbDI`
- **URL:** https://www.youtube.com/watch?v=A8KkY9zLbDI
- **Wichtigste extrahierte Erkenntnisse:**
  - Key Cycles volume levers: Volume Max Bounces (biggest realism vs. render-time trade-off) and Volume Step Rate (voxel resolution — lowering it only matters when driving density with textures, not for homogeneous fog).
  - Dedicated Volume Scatter and Volume Absorption nodes often beat Principled Volume because Volume Scatter exposes 5 specialized scattering phase functions with no speed penalty; remember Volume Absorption absorbs complementary colors (white = pass all, black = invisible light blocker).
  - Anisotropy controls scattering direction (-1 = backscatter, 0 = isotropic, +1 = forward scatter); disable Volume Scattering in a light's Ray Visibility to exclude specific lights cleanly instead of tinting scatter color.
  - Near-instant Volumetrics Compositing workflow: separate Volumetrics into its own Collection, render Main View Layer without it at full samples, render a second Volume View Layer with scene set to Holdout + Indirect Only at very low Override samples, then ADD both layers together in the Compositor.

### 11. Making a Night Sky in Blender
- **Kanal:** CG Boost | **Jahr:** 2021 | **Dauer:** 17:16 | **Transkript:** 2,990 Wörter | **ID:** `UKXs-6PUG5M`
- **URL:** https://www.youtube.com/watch?v=UKXs-6PUG5M
- **Wichtigste extrahierte Erkenntnisse:**
  - Build a procedural Night Sky Dome from a 1000 m hemisphere (raise camera/viewport Clip End, Apply Scale, disable Shadow ray visibility so the dome never blocks scene lights).
  - Procedural stars: 3D Noise Texture (Scale ~1000, Detail >= 6) -> tight ColorRamp (Black 0.65, White 0.70-0.75) -> Emission.
  - Horizon glow & Moon halo: layer Quadratic / Quadratic Sphere Gradient Textures with RGB Curves for dual inner/outer falloff (in Blender 5.2, replace legacy MixRGB with ShaderNodeMix data_type='RGBA' and legacy EEVEE Bloom with CompositorNodeGlare Type='Bloom').
  - Animatable procedural clouds: 3D Noise Texture (Scale 4, Detail 12, slight Distortion) -> ColorRamp (0.45-0.55) mapped via Object coordinates to a parented Empty scaled to 1000 m for direct rotation/movement keyframing.

### 12. How to make HDRI Dome for more REALISTIC Renders - Blender Tutorial
- **Kanal:**  OnlyRJ  | **Jahr:** 2024 | **Dauer:** 7:20 | **Transkript:** 987 Wörter | **ID:** `M0GcxHwX9RE`
- **URL:** https://www.youtube.com/watch?v=M0GcxHwX9RE
- **Wichtigste extrahierte Erkenntnisse:**
  - Fix floating subjects on infinite HDRIs by projecting an 8K EXR HDRI onto a flattened UV Sphere dome (flatten bottom half with S, Z, 0 at Z=0, scale large, Ctrl+A Apply Scale, Alt+N Flip normals inward).
  - Dome shader node chain: Texture Coordinate (Object) -> Mapping (negative Z Location offset to eliminate ground distortion) -> Environment Texture feeding BOTH Emission and Diffuse BSDF -> Mix Shader (combines self-illumination with ground shadow reception).
  - Make the dome see-through from the outside for easy viewport navigation by adding a second Mix Shader with Transparent BSDF driven by Geometry (Backfacing).
  - Add a Sun Light (e.g., Energy ~3, soft Angle) aligned to the HDRI sun position so hero objects cast crisp, physically grounded shadows onto the flattened dome floor.

---

## Domain 3: Fotorealistische Materialien, PBR, Shader & Surface Imperfections
*Playbook:* `kb/03_materials_and_imperfections.md`

### 1. Principled BSDF Shader | Blender 4.1 Tutorial
- **Kanal:** MK Graphics | **Jahr:** 2024 | **Dauer:** 21:55 | **Transkript:** 2,414 Wörter | **ID:** `4l86JpmqdbM`
- **URL:** https://www.youtube.com/watch?v=4l86JpmqdbM
- **Wichtigste extrahierte Erkenntnisse:**
  - Principled BSDF vereint Basis-, Metall-, Subsurface-, Transmissions-, Coat-, Sheen- und Emissions-Schichten in einem physikalisch gekoppelten Node.
  - Non-Color Farbraum ist Pflicht für Normal-Maps und Roughness-Maps; Node Wrangler (Strg+T, Strg+Umschalt+T, Strg+Umschalt+Klick) beschleunigt PBR-Setup und Masken-Vorschau.
  - Subsurface Scattering nutzt Random Walk / Random Walk (Skin) in Cycles auf geschlossenen Meshes; Radius X/Y/Z entspricht RGB-Streuungsdistanz.
  - Coat-Layer besitzt eigenen IOR, Tint und Coat Normal für feine Lackschicht-Kratzer unabhängig vom Basismaterial; Wasser benötigt IOR 1.333 + Transmission Weight 1.0.
  - Sheen simuliert nicht nur Samt/Stoffe, sondern eignet sich auch hervorragend für feine Staubstreuung auf beliebigen Materialien.

### 2. Procedural Metal Materials (Blender Tutorial)
- **Kanal:** Ryan King Art | **Jahr:** 2024 | **Dauer:** 29:17 | **Transkript:** 7,310 Wörter | **ID:** `U_jjy8zmXMY`
- **URL:** https://www.youtube.com/watch?v=U_jjy8zmXMY
- **Wichtigste extrahierte Erkenntnisse:**
  - Object-Koordinaten + angewandte Skalierung (Strg+A) sorgen für gleichmäßige, nahtlose prozedurale Metalle; AgX + Very High Contrast dient als Look-Dev-Referenz.
  - Glattmetall-Patina entsteht durch kaskadierte Vektor-Verzerrung (Voronoi Scale 20 -> Linear Light 0.3 -> Noise #1 -> Linear Light 0.3 -> Noise #2) in ColorRamp + Hue/Saturation/Value (Value als Master-Roughness).
  - Gebürstetes Chrom nutzt ein zweites Mapping-Node mit starker Streckung (Scale X=80) vor Noise (Scale 15, Detail 15), grauer Roughness-ColorRamp (#646464 bis #B4B4B4), subtilstem Bump (Strength 0.1) und Coat (Weight 1.0, Roughness 0.1).
  - Anisotropes Drehmetall (Topfboden) kombiniert Spherical Gradient Texture (Objekt-Ursprung im Zentrum!) + Linear Light (0.04) -> Noise (Scale 500, Detail 15) + Anisotropic=1.0.
  - Komplexe Materialien als Node-Gruppe (Strg+G) mit einzelnem Float-Scale-Input kapseln.

### 3. Blender Wood Material... (oh, and it's procedural)
- **Kanal:** Default Cube | **Jahr:** 2020 | **Dauer:** 25:50 | **Transkript:** 5,537 Wörter | **ID:** `EoQgq7n9Rwk`
- **URL:** https://www.youtube.com/watch?v=EoQgq7n9Rwk
- **Wichtigste extrahierte Erkenntnisse:**
  - Ein einzelner verzerrter Wave Texture wirkt künstlich; realistische Holzmaserung entsteht durch einen zweiten Wave Texture, der mit kleinem Faktor in die Basiskoordinaten gemischt wird.
  - Prozedurale Holzdielen nutzen eine Brick Texture (Frequency=1, schmale Mortar Size) kombiniert mit pro-Reihe zufälligem X-Offset via Separate XYZ (Y) * (Scale*4) -> Round/Ceil -> White Noise -> Add zu X.
  - Der eingebaute Color-Ausgang der Brick Texture liefert kostenlose Helligkeits-Variation pro Diele (per Multiply mit steuerbarer Intensität).
  - Realistischer Roughness-Kontrast trennt Holzfläche (ca. 0.65–0.70, optional über Math Add + Clamp anpassbar) von matten Fugen (Mortar zwingend Roughness 1.0).

### 4. Making slightly better concrete in Blender - Tutorial
- **Kanal:** William Landgren | **Jahr:** 2022 | **Dauer:** 14:42 | **Transkript:** 1,766 Wörter | **ID:** `MS6x1fYEUZE`
- **URL:** https://www.youtube.com/watch?v=MS6x1fYEUZE
- **Wichtigste extrahierte Erkenntnisse:**
  - Beton wird häufig fälschlich zu nass/glänzend gerendert: Specular niedrig halten (nie rein schwarz, aber deutlich gedämpft) und Roughness hoch/matt ansetzen.
  - Bump-Intensität über Distance statt nur über Strength drosseln — das Absenken von Strength erzeugt unnatürlich ausgegraute Schatten, während kleine Distance echte Mikroschatten erhält.
  - Niedrig aufgelöste Bildtexturen lassen sich durch Zumischen eines hochfrequenten prozeduralen Noise Texture (Mix Color) für Nahaufnahmen schärfen.
  - Echte Geometrie-Tiefe über quadratisch unterteilte Subdivision + Displace (sehr subtil, z. B. Strength 0.005), anschließend anwenden, per Merge by Distance (0.0015) von 6 Mio auf ~500k Tris optimieren und mit Alt+D instanzieren.

### 5. The RIGHT Way to do Edge Wear (in Cycles!)
- **Kanal:** Christopher Fraser | **Jahr:** 2022 | **Dauer:** 4:05 | **Transkript:** 1,002 Wörter | **ID:** `EQ149bMtKRA`
- **URL:** https://www.youtube.com/watch?v=EQ149bMtKRA
- **Wichtigste extrahierte Erkenntnisse:**
  - Prozedurale Edge Wear in Cycles entsteht aus zwei Bevel-Nodes (Radius=0, niedrige Samples vs. größerer Radius) kombiniert über Mix im Difference-Modus (Factor=1.0).
  - Separate Color im HSV-Modus (Value-Kanal) vor einer eng geclippten ColorRamp liefert eine rundum gleichmäßige, richtungsunabhängige 360°-Kantenmaske.
  - Eine Grunge-/Imperfection-Map über Map Range (To Min z. B. 0.01) in den Radius des zweiten Bevels sorgt für organische Kantenabnutzung ohne komplette Lücken.
  - Die Maske funktioniert sowohl für Lackabplatzer (Metallic/Mix Shader) als auch für ausgebleichte Kunststoffkanten (hellere, entsättigte Base Color via HSV).
  - Dieselbe Map-Range-Grunge-Steuerung im Distance-Eingang eines Ambient-Occlusion-Nodes erzeugt dynamischen Crevice Dirt, der sich beim Bewegen/Duplizieren live anpasst.

### 6. Blender Secrets - Blend materials with Rust and Dust using the Ambient Occlusion Node
- **Kanal:** Blender Secrets | **Jahr:** 2021 | **Dauer:** 1:01 | **Transkript:** 148 Wörter | **ID:** `gQ3y4OGOSTc`
- **URL:** https://www.youtube.com/watch?v=gQ3y4OGOSTc
- **Wichtigste extrahierte Erkenntnisse:**
  - Rost und Schmutz an Kontaktstellen zweier Objekte lassen sich dynamisch per Mix Shader und Ambient Occlusion Node als Faktor verblenden.
  - Eine ColorRamp hinter dem AO-Node sowie der Distance-Parameter steuern Ausdehnung und Kontrast der Kontakt-Verschmutzung; höhere AO-Samples verfeinern das Ergebnis.
  - Object-Koordinaten mit einem Empty als Referenzobjekt im Rost-Material erlauben das interaktive Verschieben und Anpassen der Rost-Textur, selbst wenn Objekte bewegt werden.

### 7. Blender PBR-Basics + Displacement `[DE]`
- **Kanal:** Geblendert | **Jahr:** 2022 | **Dauer:** 14:45 | **Transkript:** 1,989 Wörter | **ID:** `IG2bMCOuW94`
- **URL:** https://www.youtube.com/watch?v=IG2bMCOuW94
- **Wichtigste extrahierte Erkenntnisse:**
  - Albedo-Maps müssen schattenfrei sein; optionale AO-Maps werden per Mix Multiply in die Farbe gemischt (in Cycles oft nur subtil nötig).
  - Roughness-, Normal- und Height-Maps müssen zwingend auf Color Space Non-Color stehen, da die sRGB-Gamma-Kurve Grauwerte verfälscht und Roughness zu glatt wirken lässt.
  - Für echtes Shader-Displacement in Cycles muss die Height-Map in Displacement [Height] (nicht Normal) und in den Material-Einstellungen Displacement von Bump Only auf Displacement Only / Both umgestellt werden.
  - Für EEVEE erfolgt echtes Displacement über Subdivision Surface (Simple) + Displace-Modifikator (UV-Koordinaten); beim Skalieren der UVs muss die Displacement-Höhe manuell nachjustiert werden.

### 8. Blender Material #2: Imperfections (Kratzer) am IPhone 12 [Deutsch] [by Geblendert] 2020 `[DE]`
- **Kanal:** Geblendert | **Jahr:** 2020 | **Dauer:** 20:36 | **Transkript:** 2,412 Wörter | **ID:** `7IZZcl5gdjQ`
- **URL:** https://www.youtube.com/watch?v=7IZZcl5gdjQ
- **Wichtigste extrahierte Erkenntnisse:**
  - Imperfection-Maps (Fingerabdrücke, Wischspuren, Wasserflecken, Kratzer) müssen subtil bleiben und werden primär im Roughness-Kanal (schwarz=glänzend, weiß=matt) eingesetzt.
  - Mehrere Schwarz-Weiß-Imperfections lassen sich verlustfrei über Mix im Screen-Modus kombinieren (schwarzer Hintergrund verschwindet).
  - Feinjustage: RGB Curves / ColorRamp für relative Skalierung; Math Subtract + Clamp entfernt schwaches Grundrauschen und filtert nur starke Kratzer heraus; Math Add (+0.01) hebt zu spiegelnde Basis-Roughness an.
  - Kratzer im Bump-Kanal müssen invertiert werden (Vertiefungen = schwarz/0, Oberfläche = weiß/1), sonst stehen sie als Wülste nach außen.
  - Object-Koordinaten + Box-Projektion vermeiden Texturdehnung auf harten Gehäusen wie Smartphones.

### 9. Easy SURFACE IMPERFECTIONS in Blender with Realistic Touch!
- **Kanal:** The CG Essentials | **Jahr:** 2023 | **Dauer:** 10:26 | **Transkript:** 2,176 Wörter | **ID:** `48iT2Ag-81Q`
- **URL:** https://www.youtube.com/watch?v=48iT2Ag-81Q
- **Wichtigste extrahierte Erkenntnisse:**
  - Asset-Library-Node-Gruppen für Imperfections sollten auf Append statt Link stehen, damit Instanzen pro Material unabhängig anpassbar bleiben.
  - Imperfection-Maps benötigen eine korrekte Vector-Verbindung (UV oder Object) und werden über Min/Max-Kontrast, Helligkeit, Invertierung, Scale und Rotation (wichtig für lineare Kratzer) kalibriert.
  - Mehrere Imperfection-Layer (z. B. Wasserflecken + Schmutz) werden per Mix Color Node kombiniert, bevor sie in Roughness gehen.
  - Für tiefere Beschädigungen (abgeplatzter Lack mit sichtbarer Grundierung/Metall) steuert eine Kratzer-Maske einen Mix Shader zwischen zwei Principled BSDFs.

### 10. Blender 5.0 Procedural Patterns (Shader Nodes)
- **Kanal:** Default Cube | **Jahr:** 2025 | **Dauer:** 1:12 | **Transkript:** 296 Wörter | **ID:** `WJNtQ6n8CdQ`
- **URL:** https://www.youtube.com/watch?v=WJNtQ6n8CdQ
- **Wichtigste extrahierte Erkenntnisse:**
  - In Blender 5.x liefert Noise Texture mit deaktiviertem Normalize (normalize=False) den ungeklemmten Fraktal-Bereich als modernen Ersatz für den entfernten Musgrave-Node.
  - Koordinaten-Manipulation (Generated + Voronoi mit Manhattan-Distanz addiert in Noise Vector) erzeugt komplexe rekursive/geometrische Muster bei hoher Detail- und Roughness-Stufe.
  - 4D-Noise lässt sich über den W-Eingang mit Treiber #frame/300 organisch animieren; Math Compare (um 0.9 mit kleinem Epsilon) extrahiert feine Konturlinien.

### 11. Perfect Textures in Blender - Works Every Time
- **Kanal:** Nico Linde | **Jahr:** 2025 | **Dauer:** 6:49 | **Transkript:** 1,267 Wörter | **ID:** `s-kGlEsXTQw`
- **URL:** https://www.youtube.com/watch?v=s-kGlEsXTQw
- **Wichtigste extrahierte Erkenntnisse:**
  - 4-Schritte-System: (1) Mindestens 2–3 Texturen mischen (Masken-Faktor oder Blend-Modes: Multiply entfernt Weiß, Screen entfernt Schwarz, Overlay/Soft Light entfernt 50%-Grau); Generated + Box-Projection ersetzt oft UV-Unwrapping.
  - (2) Geometrie-bewusste Shader: Ambient Occlusion (Inside=True) mit Grunge-Map / Math Divide im Distance-Input maskiert Kanten; Basistextur per RGB Curves aufhellen statt flacher Farbe; normale AO per Multiply (Fac=1) für Tiefe; Decals ohne Schatten-Strahlensichtbarkeit.
  - (3) Bump-Distance realistisch setzen: 1.0 bedeutet 1 Meter! Reale Werte liegen bei 0.01–0.02 m (1–2 cm) für raue/schmutzige Oberflächen.
  - (4) Umwelt-Integration: Umgebungsfarbe mit Alt+Pipette mitteln und per Noise einmischen; Boden-Shader über Gradient Texture + Empty per Mix Shader am Objektfuß hochblenden; Nodes mit Strg+J in Frames ordnen.

---

## Domain 4: Kamera-Physik, Anti-Roboter-Animation, Rigging & Motion Blur
*Playbook:* `kb/04_camera_animation_video.md`

### 1. Tutorial: Quick Smooth Camera Movements in Blender
- **Kanal:** Polyfjord | **Jahr:** 2020 | **Dauer:** 9:50 | **Transkript:** 1,396 Wörter | **ID:** `a7qyW1G350g`
- **URL:** https://www.youtube.com/watch?v=a7qyW1G350g
- **Wichtigste extrahierte Erkenntnisse:**
  - Live camera recording via Walk Navigation (assigned to Shift+F or Quick Favorites) with Auto Keying and Spacebar playback creates natural human pacing in seconds.
  - Pressing G during Walk Navigation enables gravity to simulate a ~170 cm Steadicam operator walking on the ground plane.
  - Inserting 'Available' keyframes (I) on first and last frames, running Sample Keyframes (Shift+Alt+O) to fill gaps, and repeatedly applying Smooth Keys (Alt+O, 30-80x) eliminates hand jitter cleanly.
  - Parenting a cutout silhouette of a camera operator to the camera adds subtle real-world reflections in glossy surfaces like car paint.

### 2. Tutorial: Making a Physics-Based FPV Camera Rig in Blender
- **Kanal:** Polyfjord | **Jahr:** 2023 | **Dauer:** 34:33 | **Transkript:** 7,365 Wörter | **ID:** `6_3gvsA6nQo`
- **URL:** https://www.youtube.com/watch?v=6_3gvsA6nQo
- **Wichtigste extrahierte Erkenntnisse:**
  - Pure Follow-Path cameras look weightless; attaching the camera to a wireframe/invisible active Rigid Body cube (with scene gravity off) pulled by a negative Force Field on a Follow-Path Empty (strength -200 to -450, flow 1.0-1.2) produces organic acceleration on straights and drift around corners.
  - Set curve preview resolution to 32+ (default 12 causes jagged motion) and extend Rigid Body cache frame_end beyond the default 250 before baking.
  - Adding a Graph Editor Noise modifier (scale 18-30) to the POI Empty's Z location simulates continuous pilot altitude corrections.
  - FPV realism uses Panoramic fisheye (manual 18-19 mm override), tighter motion blur shutter (0.255 ~= 90 deg), animated Cycles noise seed (to prevent static glass-like noise), and Compositor lens dispersion + layered Fog Glow + masked smudge.
  - When re-importing rendered PNG sequences into a new compositing blend file, switch Color Management View Transform to Standard to avoid double tone-mapping (AgX in Blender 5.2 / Filmic in older versions).

### 3. Animate Cameras like a Pro (Blender Tutorial)
- **Kanal:** CG Boost | **Jahr:** 2021 | **Dauer:** 23:09 | **Transkript:** 4,519 Wörter | **ID:** `COwENnPwWJ8`
- **URL:** https://www.youtube.com/watch?v=COwENnPwWJ8
- **Wichtigste extrahierte Erkenntnisse:**
  - Separate camera position (Follow Path on a curve with resolution_u=64) from gaze direction (Track To on an Empty with Target Z enabled for animatable camera roll).
  - Constraint order is critical: Follow Path MUST sit above Track To in the stack so location is evaluated before aiming.
  - Use Linear interpolation (T -> Linear) on both the Follow Path offset (-100 to 0) and the Target Empty for edited multi-shot cuts so motion flow does not stall at cut boundaries.
  - Switch between multiple camera paths using a single camera by stacking multiple Follow Path constraints and flipping their Influence (1->0 / 0->1) across one frame.
  - Set Passepartout to 0.99 for distraction-free framing and lower clip_start to 0.01 when moving close to detailed subjects.

### 4. Making Blenders Camera ACTUALLY Good!
- **Kanal:** Kaizen | **Jahr:** 2025 | **Dauer:** 13:26 | **Transkript:** 2,742 Wörter | **ID:** `QFPbocBHuT0`
- **URL:** https://www.youtube.com/watch?v=QFPbocBHuT0
- **Wichtigste extrahierte Erkenntnisse:**
  - Split the viewport into a dedicated 'external monitor' (Numpad 0, Home to frame bounds, Passepartout=1.0, gizmos/toolbar hidden) and optionally enable Solid-View Depth of Field for fast hardware-friendly previews.
  - Use two distinct Empties: Focal Target (FT) driven by Damped Track (-Z) on the camera, and Focal Point (FP) assigned to DoF Focus Object with a Copy Location (Offset enabled) constraint targeting FT.
  - Ensure Follow Path sits above Damped Track, zero out camera location to ride directly on the curve, and raise curve preview resolution to maximum (64) to avoid bumpy spline stepping.
  - Keyframing Curve Path Animation Evaluation Time (eval_time) provides arbitrary speed ramps (lagging behind, catching up) along complex 3D paths.

### 5. How to Use Depth of Field in Blender (Tutorial)
- **Kanal:** Ryan King Art | **Jahr:** 2022 | **Dauer:** 2:39 | **Transkript:** 696 Wörter | **ID:** `ahT3P274EMw`
- **URL:** https://www.youtube.com/watch?v=ahT3P274EMw
- **Wichtigste extrahierte Erkenntnisse:**
  - Blender's Depth of Field setup works identically in both Cycles and EEVEE.
  - Prefer Focus on Object (with an invisible Plain Axes Empty) over static manual Focus Distance numbers for reliable framing and smooth animated rack-focus / focus pulls.
  - Both the Focus Empty position and Aperture F-Stop can be keyframed over time to dynamically shift focus planes and blur intensity.

### 6. ALL Blender Camera Settings Explained (by an ex travel photographer)
- **Kanal:** Dude Blender | **Jahr:** 2023 | **Dauer:** 5:42 | **Transkript:** 1,196 Wörter | **ID:** `vXBY4Uv7hgs`
- **URL:** https://www.youtube.com/watch?v=vXBY4Uv7hgs
- **Wichtigste extrahierte Erkenntnisse:**
  - 50 mm roughly matches human perspective; Shift X/Y repositions framing without altering perspective (essential for architecture), and Panoramic lenses only work in Cycles.
  - Default 36 mm sensor_width corresponds to real-world Full Frame; Sensor Fit (Auto/Horizontal/Vertical) controls which axis stays locked when changing aspect ratios.
  - Safe Areas (16:9 preset) protect key elements from social-media crops, while Viewport Display Limits (visible in X-Ray Alt+Z) visualize Clip Start/End and focus distance.
  - Real-world F-Stops typically span f/1.2 to f/16; Aperture Blades (more blades on higher-end lenses), Rotation, and Ratio shape out-of-focus bokeh polygons and oval distortion.

### 7. The SECRET to Smooth Blender Animations - Blender Essentials 03 | Easing & Graph Editor Tutorial
- **Kanal:** ArtSyndrom3 | **Jahr:** 2026 | **Dauer:** 3:42 | **Transkript:** 723 Wörter | **ID:** `4Mf2hgb1tP0`
- **URL:** https://www.youtube.com/watch?v=4Mf2hgb1tP0
- **Wichtigste extrahierte Erkenntnisse:**
  - Use Ctrl+Tab to toggle rapidly between Dope Sheet (for keyframe selection) and Graph Editor (for handle shaping via S+X).
  - Master the 'Big Three' easing curves: Ease Out (stretch end handle for smooth landing), Ease In (stretch start handle for slow buildup), and Ease In-Out (stretch both handles for whip-like speed).
  - Keyframe duration interacts directly with curve shape: wider spacing yields smooth majesty, tighter spacing yields snappy punch.
  - Create seamless multi-camera speed-ramp transitions by giving Camera 1 a long Ease-In + ~0 Ease-Out (cutting at peak speed) and matching Camera 2 with ~0 Ease-In + long Ease-Out.

### 8. Master Motion Blur in Blender!
- **Kanal:** blenderisms | **Jahr:** 2023 | **Dauer:** 0:55 | **Transkript:** 164 Wörter | **ID:** `kthTGkpvGJw`
- **URL:** https://www.youtube.com/watch?v=kthTGkpvGJw
- **Wichtigste extrahierte Erkenntnisse:**
  - Motion Blur is configured in Render Properties (not Camera Properties), depends on Shutter combined with Scene FPS, and is only visible in final renders (not viewport previews).
  - When raytraced motion blur is too costly, enable Z and Vector passes (View Layer Properties) and apply Compositor Vector Blur in post.
  - Always enable the 'Curved' option in Vector Blur to interpolate curved trajectories (e.g., spinning wheels) cleanly, testing with low samples before raising samples for final output.

### 9. The Best Add-on for Photoreal Lens Simulation in Blender?
- **Kanal:** Gleb Alexandrov | **Jahr:** 2024 | **Dauer:** 36:37 | **Transkript:** 5,770 Wörter | **ID:** `hjn_jcS1Zjc`
- **URL:** https://www.youtube.com/watch?v=hjn_jcS1Zjc
- **Wichtigste extrahierte Erkenntnisse:**
  - Real vintage and cinema lenses (e.g., Helios 44, Zeiss, Sirui Anamorphic, modeled via Cycles RayPortal BSDF + Ray Guiding) differ from sterile default CG cameras through focus breathing, swirly/cat's-eye/oval bokeh, natural illumination-circle vignetting, and Pro-Mist-style bloom/glare.
  - Focus breathing (subtle FOV and proportion warping during rack-focus) is absent in default Cycles cameras yet dramatically boosts photorealism in animated focus pulls.
  - Depth of field depends directly on absolute scene scale, camera-to-subject distance, and focal length: use longer lenses or move closer rather than abusing unrealistic F-stops.
  - Raytraced spectral chromatic aberration adds noticeable render overhead and should be disabled during look-dev (or replicated cheaply in the Compositor); subtle lens dirt/smudges scatter light realistically when kept restrained.
  - In vanilla Blender, Aperture Blades, Rotation, and Ratio still provide baseline bokeh/anamorphic control, while lowering clip_start (e.g., 0.001) prevents clipping near front-of-camera lens elements.

---

## Domain 5: Geometrie, Bevels, Weighted Normals, Geometry Nodes & Physik/VFX
*Playbook:* `kb/05_modeling_geonodes_experiments.md`

### 1. How do NORMALS work in Blender? (Fix Your Shading)
- **Kanal:** Josh - Blender Bros | **Jahr:** 2025 | **Dauer:** 6:17 | **Transkript:** 1,225 Wörter | **ID:** `G78liYDHtRM`
- **URL:** https://www.youtube.com/watch?v=G78liYDHtRM
- **Wichtigste extrahierte Erkenntnisse:**
  - Face Normals stehen 90° senkrecht auf Flächen und beeinflussen z. B. SubD-Orientierung; falsche Ausrichtung über Viewport-Overlay 'Face Orientation' (rot) prüfen.
  - Zum Korrigieren invertierter Normalen im Edit Mode 'A' + 'Shift+N' (Recalculate Outside) nutzen — niemals blind 'Alt+N -> Flip' auf alles anwenden.
  - Smooth Shading wird durch Vertex Normals gesteuert (Richtungsdurchschnitt angrenzender Kanten/Flächen), nicht durch Face Normals.
  - Nach Booleans + Bevel kippen die äußeren Vertex Normals um ~10° weg von 90° und verbiegen das Flächen-Shading; der Weighted-Normal-Modifikator richtet sie exakt auf 90° auf.

### 2. Why Your Shading BREAKS in Blender (+ The Fix)
- **Kanal:** Josh - Blender Bros | **Jahr:** 2025 | **Dauer:** 12:40 | **Transkript:** 2,466 Wörter | **ID:** `chcpHtHUfzw`
- **URL:** https://www.youtube.com/watch?v=chcpHtHUfzw
- **Wichtigste extrahierte Erkenntnisse:**
  - Shading-Fehler auf planen Flächen nach Booleans + Bevel lassen sich klar über stark reflektierende MatCaps und die Anzeige der Vertex-/Split-Normals diagnostizieren.
  - Technisch existieren vier Wege für 90°-Vertex-Normals: geometrisches Inset ('I'), manuelles 'Mark Sharp' auf dem Rand-Loop, Bevel 'Harden Normals' oder der non-destruktive Weighted-Normal-Modifikator.
  - Bevel 'Harden Normals' setzt intern ein hartes 'Mark Sharp' entlang der Bevel-Grenzen; für weichere, sauberere Übergänge 'Harden Normals' aus lassen und stattdessen 'Weighted Normal' hinter den Bevel schalten.
  - Im Weighted-Normal-Modifikator sollte 'Keep Sharp' für weiche Bevel-Übergänge in der Regel deaktiviert bleiben (Default False); Bevel-Modifikatoren im normalen Workflow non-destruktiv lassen.

### 3. Use Bevels THIS Way! (Blender Tutorial)
- **Kanal:** Josh - Blender Bros | **Jahr:** 2023 | **Dauer:** 4:55 | **Transkript:** 959 Wörter | **ID:** `4tmxtcr2Eh4`
- **URL:** https://www.youtube.com/watch?v=4tmxtcr2Eh4
- **Wichtigste extrahierte Erkenntnisse:**
  - Zwei Bevel-Typen: Chamfer (1 Segment, 45°-Fase) vs. Fillet (>1 Segment, abgerundete Kante).
  - Klare Rollentrennung: Physische Bevels ('Ctrl+B') definieren die große Grundform; der Bevel-Modifikator dient gezielt dem Einfangen von Kanten-Highlights.
  - Konkav-vs.-Konvex-Regel: Konkave (nach innen gewölbte) Kanten fast immer als Fillet abrunden (Chamfer wirkt dort falsch); konvexe Kanten erlauben Chamfer oder Fillet.
  - Bei zu dichter, überlappender Geometrie dient der Bevel-Shader (Cycles) als Render-Level-Fallback; Bevel-Breite muss bewusst zum Modellmaßstab passen.

### 4. Blender Secrets - 5 minutes of Beveling knowledge (17 tips!)
- **Kanal:** Blender Secrets | **Jahr:** 2022 | **Dauer:** 5:17 | **Transkript:** 661 Wörter | **ID:** `rzZFIpqc98M`
- **URL:** https://www.youtube.com/watch?v=rzZFIpqc98M
- **Wichtigste extrahierte Erkenntnisse:**
  - Bevel-Modifikator mit 'Limit Method: Weight' + 'Ctrl+E -> Bevel Edge Weight' erlaubt mehrere unterschiedliche Fasenbreiten in einem einzigen Modifikator.
  - Bei spitz aufeinandertreffenden Bevels 'Miter Outer' auf 'Arc' oder 'Patch' stellen für saubere Ecken-Topologie; Custom Profiles erzeugen Stufen oder Support Loops.
  - Zwei-Segment-Bevels lassen sich über 'Weighted Normals' oder 'Data Transfer' (Face Corner Data -> Custom Normals von versteckter Referenz) deutlich glatter schattieren.
  - Cycles-only 'Bevel'-Shader-Node benötigt kleinen Radius, höhere Samples (langsamer) und profitiert von höherer Specularity + niedrigerer Roughness.
  - Bevel-Fehler beheben: N-Gons mit 'J' teilen, Modifikator-Reihenfolge prüfen, doppelte Vertices mit 'M -> By Distance' verschmelzen, enge Loops mit 'G, G' verschieben und Scale anwenden.

### 5. Blender Secrets - Why doesn't my Bevel work? 5 Fixes for Bevel Issues!
- **Kanal:** Blender Secrets | **Jahr:** 2021 | **Dauer:** 1:01 | **Transkript:** 138 Wörter | **ID:** `ZgVGvN4PvSI`
- **URL:** https://www.youtube.com/watch?v=ZgVGvN4PvSI
- **Wichtigste extrahierte Erkenntnisse:**
  - Fix 1: N-Gons (>4 Vertices) neben Bevel-Kanten durch Verbinden gegenüberliegender Vertices mit 'J' auflösen.
  - Fix 2 & 3: Modifikator-Reihenfolge prüfen und bei Boolean-Konflikten das Cutter-Objekt minimal versetzen.
  - Fix 4: Doppelte Geometrie im Edit Mode mit 'A' -> 'M' -> 'By Distance' bereinigen (Schwellenwert vorsichtig wählen).
  - Fix 5: Zu eng liegende Edge-Loops mit doppeltem 'G' (Edge Slide) auseinanderschieben, um dem Bevel Platz zu geben.

### 6. 6 Blender Hard-Surface Modeling Tricks I Wish I Knew Earlier
- **Kanal:** CG Boost | **Jahr:** 2024 | **Dauer:** 9:31 | **Transkript:** 1,654 Wörter | **ID:** `Ml2t8uxPAQU`
- **URL:** https://www.youtube.com/watch?v=Ml2t8uxPAQU
- **Wichtigste extrahierte Erkenntnisse:**
  - Low-Poly-Kontrolle + High-Res-Look: Mit 16-Vertex-Zylinder + LoopTools Circle starten, SubD ('Ctrl+3'), Kanten per 'Shift+G -> Face Angles' wählen, 'Shift+E' Crease + 'Ctrl+E' Edge Bevel Weight (1.0) + Bevel-Modifikator ('Weight', 'Harden Normals').
  - Modifier Pinning ('Pin to Last' seit Blender 4.2+) hält SubD/Bevel dauerhaft am Stack-Ende, sodass neue Mirror-Modifikatoren sauber davor eingefügt werden.
  - Kabel blitzschnell per Bézier-Kurve erstellen (alle Punkte löschen, Draw-Tool mit 'Surface'-Projektion + Curve Geometry Depth); 90°-Rohr-Übergänge per 'Bridge Edge Loops' (5 Cuts + Smoothness).
  - Nahtlose Stick-On-Greebles ohne Base-Mesh-Änderung: Origin an unteren Rand-Loop, Face-Snap mit 'Align Rotation to Target', äußeren Loop in Vertex-Gruppe -> 'Shrinkwrap' + 'Data Transfer' (Face Corner Data -> Custom Normals, Nearest Face Interpolated) auf diese Vertex-Gruppe begrenzen.

### 7. CG Realism with Warbles in Blender - Lazy Tutorials
- **Kanal:** IanHubert | **Jahr:** 2020 | **Dauer:** 1:04 | **Transkript:** 237 Wörter | **ID:** `NirbCReHFi0`
- **URL:** https://www.youtube.com/watch?v=NirbCReHFi0
- **Wichtigste extrahierte Erkenntnisse:**
  - Perfekt flache Ebenen wirken künstlich nach CGI — großflächige subtile Welligkeiten ('Warbles') über den Shader brechen Reflexionen auf Papier, Glas, Wolkenkratzern, Dosen und Möbeln ohne zusätzliche Geometrie.
  - Textur niemals direkt in Normal stecken, sondern über 'Bump -> Height' -> 'Principled BSDF Normal' mit fein justierter Scale und Strength.
  - Blender-5.2-Migration: Die im 2020-Video gezeigte 'Musgrave'-Textur wurde entfernt und wird in Blender 5.2 durch 'ShaderNodeTexNoise' mit 'normalize=False' ersetzt.
  - Animierte Wasser-/Wellen-Warbles: 'Texture Coordinate (Generated)' -> 'Mapping' -> Noise -> 'Bump' auf glänzender Ebene, wobei 'Mapping Location Z' linear gekeyframed wird.

### 8. Supercharge Your Geometry Nodes Workflow - Blender Tutorial
- **Kanal:** Erindale | **Jahr:** 2024 | **Dauer:** 10:06 | **Transkript:** 1,949 Wörter | **ID:** `xBM4BPpfbUg`
- **URL:** https://www.youtube.com/watch?v=xBM4BPpfbUg
- **Wichtigste extrahierte Erkenntnisse:**
  - Zentrale Node-Gruppe '_controls' (Unterstrich hält sie ganz oben in Listen) mit reinen Output-Sockets bündelt globale Parameter, Float Curves und sogar Collider-Geometrie als einen gemeinsam instanzierten Datenblock über beliebig viele Objekte und Node-Trees.
  - Wertegrenzen direkt mit Standard-Nodes (z. B. 'Math -> Maximum 0') statt fehleranfälliger Driver-Expressions absichern.
  - Cross-Domain-Steuerung ohne RAM-/CPU-Overhead durch 'Store Named Attribute': Separate Shader-Gruppe '_controls_shader' anlegen und Master-Wert einmalig via 'Copy as New Driver' aus '_controls' verknüpfen.
  - Skaliert besonders stark bei komplexen Mehr-Objekt-Systemen (Architektur-Generatoren, Repeat Zones, Boid-Simulationen), während für kleine One-Offs normale Group Inputs ausreichen.

### 9. Controlling Physics With Geometry Nodes — BCON26
- **Kanal:** Blender | **Jahr:** 2026 | **Dauer:** 49:57 | **Transkript:** 7,148 Wörter | **ID:** `8hMflOZVbSs`
- **URL:** https://www.youtube.com/watch?v=8hMflOZVbSs
- **Wichtigste extrahierte Erkenntnisse:**
  - Blender 5.2 liefert ein deklaratives GeoNodes-Physik-Framework mit eingebauten Assets ('Cloth Dynamics', 'Hair Dynamics', 'Collider'), bei dem Constraints, Collider und geometrieabhängige Kräfte ('Custom Force' z. B. via 'Normal') über 'Bundle'-Sockets ('Combine Bundle') live von außen an den Solver übergeben werden.
  - Gepackte Assets lassen sich per 'Make Local' erweitern — z. B. Nähen (Sewing) über 'Edge Length Constraint' ('Custom Length' auf 'Is Edge Loose', sanft über 'Delta Time' + 'Map Range' 0->1s zusammengezogen) und Reißen (Tearing) mit 'Voronoi'-Muster, 'Random Value' und Vertex-Gruppen-Schutz ('Switch').
  - Physics-on-Physics (Fäden auf reißendem Stoff) über 'Custom Affector' + 'Closure'-Zonen an den Solver-Stufen 'Pre-Sim', 'Pre-Solve' und 'Post-Solve'; neue Haar-Kurven müssen zwingend hinten angehängt und Positionen auf der 'Face Corner'-Domain per 'Sample Index' aktualisiert werden.
  - Kritische Cache-Transfer-Regel: Jedes benutzerdefinierte Attribut, das über Simulations-Frames erhalten bleiben muss, muss explizit in die Cache-Transfer-Attributliste eingetragen werden.
  - Experimenteller Ausblick (nicht stabiler Standard): Modal Node Tools ('Modal Timer', 'Modal Event', Viewport-'Raycast' + 'Custom Pinning Constraint') für interaktives Stoff-Ziehen ohne Timeline.

### 10. Tutorial: Making a Procedural Trail Simulation in Blender 4.4
- **Kanal:** Polyfjord | **Jahr:** 2025 | **Dauer:** 33:18 | **Transkript:** 6,638 Wörter | **ID:** `KrCdv9sit_o`
- **URL:** https://www.youtube.com/watch?v=KrCdv9sit_o
- **Wichtigste extrahierte Erkenntnisse:**
  - Prozeduraler Trail per 'Simulation Zone': Jeden Frame einen vom Controller-Empty positionierten Punkt ('Points' + 'Transform Geometry') über 'Join Geometry' hinzufügen und nach N Frames (z. B. 30 = 1s bei 30 fps) über Integer-'Store Named Attribute' ('trail_age') + 'Add 1' + 'Compare Greater Than' -> 'Delete Geometry' löschen.
  - 'Points to Curves' -> 'Set Spline Type (NURBS)' glättet kantige 1-Punkt/Frame-Sprünge sofort; 'Spline Parameter (Factor)' steuert sowohl 'Set Curve Radius' (ColorRamp) als auch das Shader-Attribut 'gradient'.
  - Fake-Volumen-Look im Shader: 'Attribute (gradient)' (B-Spline ColorRamp) multipliziert mit invertiertem 'Fresnel' -> 'Emission' ('Blackbody' 2200 K, Strength 15) + 'Glass BSDF' via 'Add Shader' + Compositor 'Glare (Fog Glow)'.
  - Echtzeit-Aufnahme mit Auto-Keying im Wireframe (nicht Rendered View, sonst Frame-Drops), anschließend im Graph Editor 'Alt+Shift+O' (Bake Keyframes) + 'Alt+S' (Butterworth Smooth) und GeoNodes 'Bake'-Node vor dem Final-Render.

### 11. You Should be Using Proximity in Your Animations (Blender)
- **Kanal:** Ducky 3D | **Jahr:** 2024 | **Dauer:** 22:38 | **Transkript:** 4,214 Wörter | **ID:** `XytiZObyYAA`
- **URL:** https://www.youtube.com/watch?v=XytiZObyYAA
- **Wichtigste extrahierte Erkenntnisse:**
  - Standard-Proximity-Kette: Steuer-Empty ('Plain Axes') -> 'Object Info (Location)' -> 'Mesh Line (Count=1, Start Location)' -> 'Geometry Proximity (Points -> Distance)' -> 'Map Range' -> 'Combine XYZ' -> 'Set Position (Offset)' (oder Scale/Rotation).
  - 'Map Range' ist für Proximity flexibler als nur 'ColorRamp': 'From Max' steuert den Radius, 'From Min' bildet ein flaches Plateau und Vertauschen von 'To Min'/'To Max' invertiert den Effekt.
  - Instanz-Attribute in den Shader übergeben: 'Store Named Attribute' auf Domain 'Instance' + im Shader 'ShaderNodeAttribute' zwingend auf 'Type = Instancer' stellen.
  - Seamless-Loop-Muster: Instanz-Grid per 'Transform Geometry' (+10 / -10 auf X) + 'Join Geometry' kacheln, Empty linear von +5 bis -5 (Frame 0–120) animieren und Hero-Objekt, Kamera (orthografisch) sowie Area-Light per 'Ctrl+P' an das Empty parenten.

### 12. Blender Destruction Physics | Rigid Bodies, Explosions, Simulation-Nodes, Dust Particles, Smoke
- **Kanal:** CGMatter | **Jahr:** 2024 | **Dauer:** 1:04:27 | **Transkript:** 10,833 Wörter | **ID:** `ulg89hTvW4Q`
- **URL:** https://www.youtube.com/watch?v=ulg89hTvW4Q
- **Wichtigste extrahierte Erkenntnisse:**
  - Rigid-Body-Grundlagen: Kollisionsboden nach unten verdicken, 'Set Origin to Geometry', 'Ctrl+A -> Rotation & Scale' anwenden und Boden-'Friction' auf 1.0 setzen (kein Eis-Rutschen); 'Cell Fracture' mit Noise 0.5, Recursion 1–2 und 'Source: Big' gegen Glitches.
  - Realistische Brocken-Cluster durch 'Rigid Body -> Connect' + 'Breakable' Constraints mit variierendem 'Threshold' (z. B. 3 vs. 4 via 'Select Random -> Deselect' + 'Copy to Selected'), danach 'Bake Action' und Rigid Bodies entfernen, um Layer 1 einzufrieren.
  - Multi-Layer-Zerstörung: Große Cluster am Impact-Frame per GeoNodes-'Switch' gegen Remesh+'Quick Explode' tauschen; Mikro-Geröll über 'Collection Info -> Realize Instances' + Partikel ('Use Modifier Stack' an, 'Render As: Object', 'Children: Simple' für 5x–10x Gratis-Detail); 'Quick Smoke' ab Impact mit engem Domain, kurzem Flow-Burst, 'Dissolve' und 'Vorticity < 1.0'.
  - Haftende prozedurale Detail-Verformung auf fliegenden Fragmenten: Frame-1-Position in 'Simulation Zone' als Vektor-Attribut 'initial' speichern + pro Frame via 'Sample Index' aktualisieren, sodass Displacement-Noise nicht durch die Steine schwimmt.
  - VFX-Render-Booster: 'Motion Blur' aktivieren, Cycles Volume 'Max Steps' von 1024 auf 50 senken (enorm schneller), 'Ambient Occlusion'-Pass per Multiply draufmischen + subtile Lens Distortion (-0.02 / Dispersion 0.02).

### 13. Create Custom Buildings in Blender - Lazy Tutorials
- **Kanal:** IanHubert | **Jahr:** 2019 | **Dauer:** 1:00 | **Transkript:** 264 Wörter | **ID:** `t_c58ryJ-Sw`
- **URL:** https://www.youtube.com/watch?v=t_c58ryJ-Sw
- **Wichtigste extrahierte Erkenntnisse:**
  - Schneller Gebäude-Blockout aus Boxen (Extrudieren + Edge-Loops), Komposition und Beleuchtung bereits früh in der Blockout-Phase testen.
  - Fassadenfoto als Image Texture zuweisen, per 'U -> Cube Projection' projizieren und UV-Flächen im UV-Editor passend schieben.
  - Echte 3D-Tiefe direkt aus der Fototextur schneiden: Knife-Tool ('K') zum Nachzeichnen + Extrudieren, 'I' (Inset) für zurückgesetzte Fenster, verzogene Flächen lokal neu projizieren.
  - Gegen CGI-Sterilität zufällige Edge-Loops und Vertices leicht versetzen, Fenstern ein separates Glossy/Translucent-Material + Innenlichter geben und krumme Straßen-UVs mit 'UV Squares' begradigen.

---

## Ergänzende Primärquellen (Blender 5.2.3 LTS & Offizielle Doku)

1. **Direkte Live-API-Introspektion gegen Blender 5.2.3 LTS** (`blender --background --factory-startup`):
   - Exakte Verifikation aller 32 `Principled BSDF`-Sockets (`Thin Wall`, `Diffuse Roughness`, `Specular IOR Level`, `Subsurface Weight/Scale`, `Coat Weight`, `Thin Film Thickness/IOR`).
   - Verifikation der Blender-5.0+/5.2-Compositor-Architektur (`scene.compositing_node_group`, `CompositorNodeTree`, `NodeGroupOutput` + `interface.new_socket`, `ShaderNodeMix` statt entferntem `CompositorNodeMixRGB`, `ShaderNodeTexNoise` statt entferntem `CompositorNodeTexture`, alle Glare/Lensdist/ColorBalance/EllipseMask/Blur-Parameter als Input-Sockets).
   - Verifikation von Slotted Actions (`action.layers[0].strips[0].channelbags[0].fcurves` statt entferntem `action.fcurves`), nativer Licht-Farbtemperatur (`light.use_temperature`, `light.temperature`), `image_settings.media_type` (`IMAGE`/`MULTI_LAYER_IMAGE`/`VIDEO`), entferntem `ShaderNodeTexMusgrave` & `mesh.use_auto_smooth` sowie `BLENDER_EEVEE` (statt `BLENDER_EEVEE_NEXT`).
2. **Offizielle Blender 5.0 / 5.1 / 5.2 LTS Release Notes & Dokumentation** (`developer.blender.org`, `docs.blender.org`):
   - Wide-Gamut Working Color Spaces (`Linear Rec.709`, `Linear Rec.2020`, `ACEScg`), natives `AgX HDR` & `ACES 1.3/2.0`, Cycles Texture Caching (5.2 LTS), Unbiased Volumes (5.0+), Geometry Nodes Bundles/Closures & List-Datentypen (5.0–5.2).

### Aussortierte Quellen (Qualitätsfilter)
- `VyLOZWevi8g` (Blender Guru, 2014) und `R1-Ef54uTeU` (Blender Guru, 2016) wurden strikt aufgrund des Zeitrahmens (< 2019 / Blender-2.79-Ära) ausgeschlossen und durch moderne Post-2019-Alternativen ersetzt.
- `v_ikG-u_6r0` (Ian Hubert, kein Transkript verfügbar) wurde durch `t_c58ryJ-Sw` (Ian Hubert, 2019, vollständiges Transkript) ersetzt.
