#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

from faster_whisper import WhisperModel


def capture_gpu_snapshot() -> dict[str, str]:
    gpu = subprocess.run(
        [
            "nvidia-smi",
            "--query-gpu=name,driver_version,memory.total,memory.used",
            "--format=csv,noheader",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    processes = subprocess.run(
        [
            "nvidia-smi",
            "--query-compute-apps=pid,process_name,used_memory",
            "--format=csv,noheader",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return {
        "gpu": gpu.stdout.strip(),
        "compute_processes": processes.stdout.strip(),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio", required=True)
    parser.add_argument("--text-output", required=True)
    parser.add_argument("--json-output", required=True)
    parser.add_argument("--meta-output", required=True)
    parser.add_argument("--model", default="small")
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    parser.add_argument("--compute-type", default="float16")
    parser.add_argument("--threads", type=int, default=16)
    parser.add_argument("--language", default="zh")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    audio_path = Path(args.audio)
    if not audio_path.is_file():
        raise FileNotFoundError(audio_path)

    model = WhisperModel(
        args.model,
        device=args.device,
        compute_type=args.compute_type,
        cpu_threads=args.threads,
        num_workers=1,
    )
    gpu_snapshot: dict[str, str] | None = None
    if args.device == "cuda":
        gpu_snapshot = capture_gpu_snapshot()
        current_pid = str(os.getpid())
        if current_pid not in gpu_snapshot["compute_processes"]:
            raise RuntimeError(
                "CUDA was requested, but the current ASR process is absent from nvidia-smi"
            )
    segments, info = model.transcribe(
        str(audio_path),
        beam_size=5,
        vad_filter=True,
        language=args.language,
    )

    rows: list[dict[str, object]] = []
    texts: list[str] = []
    for segment in segments:
        row = {
            "id": segment.id,
            "start": segment.start,
            "end": segment.end,
            "text": segment.text.strip(),
        }
        rows.append(row)
        if row["text"]:
            texts.append(str(row["text"]))

    text_path = Path(args.text_output)
    json_path = Path(args.json_output)
    meta_path = Path(args.meta_output)
    text_path.write_text("\n".join(texts) + "\n", encoding="utf-8")
    json_path.write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    meta = {
        "language": info.language,
        "language_probability": info.language_probability,
        "duration": info.duration,
        "duration_after_vad": getattr(info, "duration_after_vad", None),
        "model": args.model,
        "device": args.device,
        "compute_type": args.compute_type,
        "cpu_threads": args.threads,
        "segment_count": len(rows),
        "gpu_snapshot": gpu_snapshot,
    }
    meta_path.write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
