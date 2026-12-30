# Bilibili Acquisition and Evidence Rules

Read this reference only for Bilibili inputs handled by `media-note-pdf`.

## URL and Scope

- Accept a BV id, a long `bilibili.com/video/...` URL, or a `b23.tv` share link; resolve short links before recording the canonical source.
- Detect multi-part videos (`分P`) during metadata inspection. List the parts and ask which parts to process when the requested scope is not already explicit.
- Record title, uploader/speaker, duration, part list, cover, subtitle availability, and storyboard availability before writing.

## Subtitle Fallback

Use any supplied transcript first. If needed, inspect the platform's own available subtitle tracks. A failed lookup can reflect permissions, metadata changes or throttling. Record what was observed.

- `video-material` and `video-subtitle` are optional local tools outside this repository. Verify what they contact before use. If configured to send URLs to another service, obtain permission for that service and data first.
- When authorized and installed, use `video-material "<BILIBILI_URL>" --dir "$workdir/source"` for metadata and subtitle collection or `video-subtitle "<BILIBILI_URL>" --dir "$workdir/source"` for subtitles alone. Inspect the output before treating it as complete.
- A URL alone does not authorize media downloads or transcription. Use the configured media compute route for approved heavy work. If unavailable, ask for a transcript or work from the accessible evidence. Do not infer missing dialogue from images.

Prefer manual CC over automatic tracks, and prefer usable Chinese tracks such as `zh-Hans`, `zh-CN`, `zh`, or `ai-zh`. Preserve timestamps. Do not use danmaku as teaching evidence.

## Media and Visual Evidence

- Native storyboard tiles are locators, not automatically final publication figures. Inspect nearby tiles and choose the fully revealed state.
- Request an explicit short high-resolution section only when the selected visual must be legible at publication scale.
- Bilibili 1080P+ may require login cookies. Use cookies only on the approved remote execution surface and report the access boundary; do not imply anonymous access is sufficient.
- Route full media download, ASR/OCR, `ffmpeg`, and dense frame extraction to the configured media compute host. If the configured media compute host is unavailable, report the blocker and continue with available evidence.
- Keep dense raw media/frame candidates on the remote execution surface by default. Bring back metadata, cover, timed transcript, selected figures, manifests, logs/receipts, `.tex`, and PDF.
