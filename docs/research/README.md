# How the native FPS overlay works

The overlay answers three separate questions: **Can we measure this app's FPS?
Can we draw over it? Can we accept a drag?** A phone can answer yes to just
the first one. That's why a terminal session can show live FPS even when no
circle appears.

| If you're trying to understand… | Start here |
|---|---|
| Why this build chose terminal, draw-only or full mode | [Compatibility and Android source revisions](compatibility.md) |
| Which task owns a sample, why the number resets, or what `N/A` means | [Focus and FPS](fps.md) |
| How a standalone process creates a layer and safely reuses buffers | [Graphics](graphics.md) |
| Why a visible overlay might not accept a drag | [Input](input.md) |
| How a sample becomes text, color and pixels | [Rendering](rendering.md) |

For **device support**, use the [two-phone results](../m6k-runtime.md).
The [module inventory](../m6j-matrix.md) also lists experiments that the
launcher cannot run. The [test log](../testing.md) records which executable,
firmware and commands produced each result.

[Install or build](../../README.md) · [Project plan](../../PLAN.md)
