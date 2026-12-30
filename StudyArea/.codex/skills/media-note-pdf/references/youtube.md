# YouTube Acquisition and Evidence Rules

Read this reference only for YouTube inputs handled by `media-note-pdf`.

## Lightweight First Pass

1. Inspect title, channel/speaker, duration, chapters, thumbnail, subtitle tracks, and native storyboard availability before writing.
2. Use supplied captions first. For a public URL, if the external `video-material` helper is installed and its destinations are authorized, use the command below. Otherwise inspect available platform captions directly.

   ```bash
   video-material "<YOUTUBE_URL>" --dir "$workdir/source"
   ```

   It may normalize the URL, acquire metadata/cover and timed subtitles, and materialize a storyboard MHTML plus timestamp/tile mapping without implicitly downloading full media.
3. Treat a non-empty `subtitles/primary.srt` with `material.json` reporting `subtitles.status: "available"` as the primary timed transcript. Prefer manual subtitles to auto-generated subtitles when both are usable.
4. A missing native storyboard does not authorize a full-video download. Request explicit short remote sections only for visuals that are actually needed.

## Heavy-Media Lane

- Probe available formats on the configured media compute host and choose the highest usable source for the required frames; do not assume the nominal maximum format is downloadable.
- Anchor every downloader output to the intended work directory with an absolute `-o` template, then inventory the result. Never rely on a relative `source/...` path from an arbitrary directory.
- For non-interactive SSH on the configured media compute host, prefix media commands with:

  ```bash
  export PATH="$HOME/.local/bin:$PATH"
  ```

  A bare `which yt-dlp` can fail because `~/.local/bin` is absent from non-interactive `PATH`; check that directory before concluding a tool is missing. Do not reinstall the existing media workbench merely because of this PATH behavior.
- Route `yt-dlp`, full media/audio acquisition, ASR/OCR, conversion, and frame extraction to the configured media compute host. If it is unavailable, report the blocker instead of silently switching to local or another host.
- If usable timed subtitles already exist, do not run ASR. If ASR is necessary, start one bounded primary lane; do not launch several whole-video and chunked variants concurrently.

## YouTube Visual Evidence

- Use the native storyboard as a low-resolution locator, not automatically as a publication figure.
- Search within the subtitle-aligned interval and compare nearby candidates. For progressive slides, animations, whiteboards, or dashboards, select the final fully revealed readable state.
- Visually inspect contact sheets and final frames before semantic naming. Do not infer frame content only from subtitles, filenames, or OCR.
- When selecting a frame, write `source/selected_frames.tsv` at the same time with at least `filename`, `source_time`, `source_interval`, and `reason`.
- Download or extract only the short high-resolution sections needed for final figures when storyboard tiles are not legible enough.
