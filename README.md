# QuickShaderNodes

Blender add-on that turns three PBR textures into a ready-to-use material in one step.

Select an object, press `Ctrl+Shift+F` in the Shader Editor, pick your textures, done.

## What it builds

| Texture | Used for |
|---|---|
| `*basecolor*` | Base Color, multiplied with AO |
| `*metallic*` (ORM packed) | R = Ambient Occlusion, G = Roughness, B = Metallic |
| `*normal*` | Normal Map node → Normal |

ORM and normal textures are set to Non-Color automatically. The add-on replaces the material's existing node tree.

## Install

1. Download `QuickShaderNodes.zip` from [Releases](../../releases).
2. Blender → Edit → Preferences → Add-ons → Install from Disk, then enable it.

Built for Blender 4.4+. Based on an idea by MADPLIX.

> Archived. Works, but no longer maintained.
