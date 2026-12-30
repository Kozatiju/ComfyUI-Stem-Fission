"""ComfyUI node for Stem Fission (Meta AI) music source separation.

Splits an AUDIO input into vocals, drums, bass and other stems.
The stem_fission package is imported lazily so ComfyUI still starts
when the package is not installed.
"""

import os

import torch

STEMS = ("vocals", "drums", "bass", "other")
MODELS = ["v1-Small", "v1-Large"]
QUALITIES = ["medium", "high", "highest"]

# Only one model is kept in memory at a time to save VRAM.
_CACHE = {}


def _evict_other_models(keep_key):
    for key in list(_CACHE):
        if key != keep_key:
            del _CACHE[key]
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def _load_separator(model_name):
    try:
        from stem_fission import StemSeparator
    except ImportError as exc:
        raise RuntimeError(
            "Stem Fission is not installed. Run this in the ComfyUI Python folder:\n"
            "python.exe -m pip install --no-deps git+https://github.com/facebookresearch/stem-fission"
        ) from exc

    if model_name in _CACHE:
        return _CACHE[model_name]

    _evict_other_models(model_name)
    weights_dir = os.environ.get("STEM_FISSION_WEIGHTS_DIR") or None
    separator = StemSeparator.from_pretrained(model_name, weights_dir=weights_dir)
    _CACHE[model_name] = separator
    return separator


class StemFissionSeparate:
    """Separate a song into vocals, drums, bass and other stems."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "audio": ("AUDIO",),
                "model": (MODELS, {"default": "v1-Small"}),
                "quality": (QUALITIES, {"default": "medium"}),
            }
        }

    RETURN_TYPES = ("AUDIO", "AUDIO", "AUDIO", "AUDIO")
    RETURN_NAMES = STEMS
    FUNCTION = "separate"
    CATEGORY = "audio/Stem Fission"
    DESCRIPTION = (
        "Splits a song into vocals, drums, bass and other stems with Meta AI Stem Fission. "
        "v1-Small is fast (1.8 GB weights). v1-Large is slower and better (4.1 GB weights). "
        "Weights download on first use."
    )

    def separate(self, audio, model, quality):
        from stem_fission.pipeline import QUALITY

        separator = _load_separator(model)
        separator.passes, separator.overlap = QUALITY[quality]

        waveform = audio["waveform"]
        sample_rate = int(audio["sample_rate"])
        if waveform.ndim == 3:
            waveform = waveform[0]
        waveform = waveform.detach().to("cpu", torch.float32)
        if waveform.shape[0] > 2:
            waveform = waveform[:2]

        stems = separator.separate(waveform, sample_rate)

        outputs = []
        for name in STEMS:
            wav = stems[name].detach().to("cpu", torch.float32).unsqueeze(0)
            outputs.append({"waveform": wav, "sample_rate": sample_rate})
        return tuple(outputs)


NODE_CLASS_MAPPINGS = {
    "StemFissionSeparate": StemFissionSeparate,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "StemFissionSeparate": "Stem Fission Separate",
}
