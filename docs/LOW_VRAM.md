# Multimodal inference on a single GPU

Try the public [Qwen3.6-27B](https://huggingface.co/Qwen/Qwen3.6-27B) base model
with a pair of images. The fine-tuned CrossViewReasoner checkpoint is coming soon.

## Start a local server

Install a recent [llama.cpp build](https://github.com/ggml-org/llama.cpp/releases)
with GPU support for your hardware. Start with a single request slot and a short context window. Let the server choose how many layers to place on the GPU.

```bash
llama-server -hf ggml-org/Qwen3.6-27B-GGUF:Q4_K_M --ctx-size 4096 --parallel 1 --flash-attn auto --host 127.0.0.1 --port 8080
```

On first use, `-hf` downloads the [quantized weights](https://huggingface.co/ggml-org/Qwen3.6-27B-GGUF/tree/main)
and matching [vision projector](https://github.com/ggml-org/llama.cpp/blob/master/docs/multimodal.md).
Check the startup log for GPU layers and the projector. Keep the server running between requests so the weights stay loaded.

Open [the local chat](http://127.0.0.1:8080). Attach `ground_000/rgb.png` and
`uav_000/rgb.png` from the [extracted sample](../README.md#downloads).
Try asking *Which objects can you see in both views?*

## Tune for your GPU

| What you observe | What to try |
| --- | --- |
| Loading runs out of VRAM | Try `--no-mmproj-offload` to run the projector on the CPU. If needed, lower `--gpu-layers` below the count in the log. Both options trade speed for VRAM and require system RAM. |
| Large images delay the first token | Try `--image-max-tokens 512`. Check that small landmarks remain visible before lowering it further. |
| Generation is slow | If some layers run on the CPU, free GPU memory and restart with automatic placement. For short prompts, try a smaller `--ctx-size` while leaving room for both images and the reply. |

Restart after each change. Use the same image pair and prompt for comparison.
Measure time to the first token separately from generation speed.

[Server options](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) ·
[Hardware and quantization reference for Qwen4](https://github.com/lifeidle/qwen4-35b-a3b-benchmarks)
