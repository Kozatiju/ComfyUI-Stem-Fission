[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/Y1S32DARR7)

# ComfyUI Stem Fission

A ComfyUI node for **Stem Fission** by Meta AI. It splits a song into four stems: `vocals`, `drums`, `bass` and `other`.

Stem Fission is released by Meta AI under the MIT license. This node is a simple wrapper around their Python package.

- Upstream code: https://github.com/facebookresearch/stem-fission
- Model weights: https://huggingface.co/facebook/stem-fission

## Features

- One node: **Stem Fission Separate** (category `audio/Stem Fission`)
- Two models: `v1-Small` and `v1-Large`
- Three quality settings: `medium`, `high`, `highest`
- Four audio outputs: `vocals`, `drums`, `bass`, `other`

| Model | Weights | VRAM (bf16) | Speed |
|---|---|---|---|
| `v1-Small` | 1.8 GB | 4 GB | Fast |
| `v1-Large` | 4.1 GB | 7 GB | Slow, best quality |

`v1-Small` is the default. It is the best choice for most GPUs. `v1-Large` takes much longer, but the result is better.

## Example workflow

![Stem Fission example workflow](assets/example.png)

The example workflow loads a song, splits it with `v1-Small` (`medium`), and shows the four stems in Preview Audio nodes.

Download it here: [examples/Stem-fission.json](examples/Stem-fission.json)

Drag the JSON file into ComfyUI to open it. Then choose your own file in the **Load Audio** node, because the example uses a local file name.

## Installation

ComfyUI needs Python 3.11 or later, PyTorch 2.11 or later and a GPU with enough VRAM. A CUDA GPU is strongly recommended; the node also runs on CPU, but it is very slow.

### 1. Install the node

Clone this repository into `ComfyUI/custom_nodes`:

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/Verolelb/ComfyUI-Stem-Fission
```

### 2. Install Stem Fission

Use `--no-deps` so pip does not replace your ComfyUI PyTorch install:

```bash
# Windows portable
python_embeded\python.exe -m pip install --no-deps git+https://github.com/facebookresearch/stem-fission

# Other installs
python -m pip install --no-deps git+https://github.com/facebookresearch/stem-fission
```

Stem Fission needs `torch>=2.11` and `torchaudio>=2.11`. ComfyUI already installs them.

### 3. Restart ComfyUI

Look for **Stem Fission Separate** in the node search. It is in the `audio/Stem Fission` category.

## Usage

Connect the nodes like this:

```
Load Audio -> Stem Fission Separate -> Save Audio
                                      -> Save Audio
                                      -> Save Audio
                                      -> Save Audio
```

Inputs:

| Input | Type | Description |
|---|---|---|
| `audio` | AUDIO | The song to split. Mono or stereo, any sample rate. |
| `model` | `v1-Small` / `v1-Large` | The model to use. `v1-Small` is the default. |
| `quality` | `medium` / `high` / `highest` | Quality and speed trade-off. `medium` is the default. |

Outputs: `vocals`, `drums`, `bass`, `other` (all AUDIO, stereo, same sample rate and length as the input).

Quality settings for `v1-Large` (from the upstream README):

| Quality | Passes | Relative time |
|---|---|---|
| `medium` | 1 | 1x |
| `high` | 3 | 3x |
| `highest` | 3 | 6x |

## Weights

The weights download from Hugging Face on first use. They go to the ComfyUI models folder:

- `ComfyUI/models/stem_fission`

A progress bar shows on the node during two steps:

1. The weights download, when they are missing.
2. The separation, one step per 8-second chunk of the song.

To use another folder, set the environment variable `STEM_FISSION_WEIGHTS_DIR` before you start ComfyUI.

A song is processed in overlapping 8-second chunks. Only one model stays in memory at a time, to save VRAM.

## License

This node: MIT. See the [LICENSE](LICENSE) file.

Stem Fission code and weights: MIT, Copyright (c) Meta Platforms, Inc. and affiliates. Some audio encoder weights come from PupuM2D (MIT).
