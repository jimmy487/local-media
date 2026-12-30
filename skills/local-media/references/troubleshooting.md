# Troubleshooting

| Problem | Fix |
|---|---|
| "model ... is not installed" | run the `setup.py` line it prints, after the user agrees |
| "only X GB of VRAM is free" | ask the user to close GPU programs; `LOCAL_MEDIA_FORCE=1` skips the check if they insist |
| cannot read the GPU memory size (AMD on Windows) | set `LOCAL_MEDIA_VRAM` to 8, 12, 16 or 24 |
| out of memory while generating | set `LOCAL_MEDIA_VRAM` one step lower |
| it uses the integrated GPU | `LOCAL_MEDIA_SD_ARGS="--backend vulkan1"`, `LOCAL_MEDIA_AUDIO_ARGS="--device 1"` |
| "Could not load eSpeak-ng" | the user installs `espeak-ng` with their package manager (`say` only) |
| eSpeak in an unusual location | set `AUDIOCPP_ESPEAK_LIBRARY` and `AUDIOCPP_ESPEAK_DATA` |
| crash with exit code -4 | the engine does not match this CPU; report it with the CPU model |

Files live in `~/.local/share/local-media` (change with `LOCAL_MEDIA_HOME`). Deleting that folder removes everything.
