"""Write a transcript of a recorded talk: one "[hh:mm:ss] text" line per segment, into a .txt file
next to the input file. Transcripts stay out of the repo.

Usage: transcribe.py <video-or-audio-file> [--model large-v3] [--language uk]

Runs Whisper (faster-whisper) on the NVIDIA GPU. The first run downloads the model (about 3 GB).
"""
import argparse, ctypes, glob, os, sys


def stamp(seconds):
    """`seconds` as hh:mm:ss, for example 1344.6 -> '00:22:24'."""
    s = int(seconds)
    return f'{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}'


def line(start, text):
    return f'[{stamp(start)}] {text.strip()}'


def load_cuda_libraries():
    """Load cuBLAS and cuDNN from their pip packages. CTranslate2 looks for them by name only,
    and LD_LIBRARY_PATH cannot change after the process starts, so load them before the import."""
    import nvidia.cublas, nvidia.cudnn
    for package in (nvidia.cublas, nvidia.cudnn):
        for lib in sorted(glob.glob(os.path.join(package.__path__[0], 'lib', 'lib*.so*'))):
            ctypes.CDLL(lib, mode=ctypes.RTLD_GLOBAL)


def main():
    args = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    args.add_argument('file')
    args.add_argument('--model', default='large-v3')
    args.add_argument('--language', default='uk')
    a = args.parse_args()
    out = os.path.splitext(a.file)[0] + '.txt'
    if os.path.exists(out):
        sys.exit(f'{out} exists already. Move or delete it, then run again.')

    load_cuda_libraries()
    import ctranslate2
    from faster_whisper import WhisperModel

    # The GTX 1080 Ti has no fast float16, so the model runs in int8 where the GPU supports it.
    types = ctranslate2.get_supported_compute_types('cuda')
    compute = 'int8_float32' if 'int8_float32' in types else 'float32'
    model = WhisperModel(a.model, device='cuda', compute_type=compute)
    segments, _ = model.transcribe(a.file, language=a.language, vad_filter=True)

    with open(out, 'w', encoding='utf-8') as f:
        for seg in segments:
            text = line(seg.start, seg.text)
            print(text, file=f, flush=True)
            print(text, flush=True)
    print(f'Written: {out}', file=sys.stderr)


if __name__ == '__main__':
    main()
