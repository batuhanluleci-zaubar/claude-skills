---
name: aura-video
description: "Pull the newest video recorded on the XREAL Aura (Android XR puck) over adb to this Mac, fix the screen recorder's +404 ms audio delay in a synced copy, and reveal it in Finder. Use when the user has just recorded on the Aura and wants that clip on the Mac. · v2026-12-02 10:16"
---

# Aura video: newest recording to this Mac

Use when the user recorded on the Aura and asks for "the last video", "bring it to the Mac", "open it in Finder".
This skill only copies (and writes a synced copy on the Mac). It never deletes or changes anything on the device.

## Steps

1. **Find the device.** `adb devices -l`. Prefer the USB serial (the line without `:5555`, product `axros`, model
   `Android_XR_Puck`). A `ip:5555` line is the same device over Wi-Fi; use it only if no USB line exists. No device:
   ask the user to connect the puck by USB and accept the debugging prompt. Do not guess a serial.

2. **Find the newest video.** The Aura's screen recorder writes `/storage/emulated/0/Movies/screen-YYYYMMDD-HHMMSS.mp4`.
   Android's toybox `find` has no `-printf`, so sort with `stat`:

   ```bash
   adb -s <serial> shell 'find /sdcard /storage/emulated/0 -type f \( -iname "*.mp4" -o -iname "*.mkv" -o -iname "*.mov" -o -iname "*.webm" \) 2>/dev/null | while read f; do echo "$(stat -c %Y "$f") $(stat -c %s "$f") $f"; done | sort -n | tail -8'
   ```

   Columns: mtime (epoch), bytes, path. The last line is the newest. Pick the newest `screen-*.mp4` unless the user
   names another file. Ignore tiny stray files such as `v2m.mp4` (~1 MB) unless they are the only candidate.

3. **Pull it to the Mac.**

   ```bash
   mkdir -p "$HOME/Downloads/aura" && adb -s <serial> pull <device path> "$HOME/Downloads/aura/"
   ```

   Check the result: the pulled byte count must equal the device's `stat -c %s` value. Do not pull every recording;
   one clip per request (100 to 700 MB each).

4. **Fix the audio delay (synced copy).** The Aura's own screen recorder (SystemUI, "Record audio" on) writes the sound
   **+404 ms after** the picture: measured 2026-10-16 on 21 flash/beep pairs, p10 +403.3 / p90 +404.9 ms, constant over
   the take, no drift. In-app playback is in sync; only the file is wrong, and SystemUI cannot be patched. So make a
   synced copy beside the original: video copied untouched, audio cut 404 ms at the start and re-encoded for a
   sample-exact cut.

   ```bash
   f="$HOME/Downloads/aura/<file>.mp4"; mkdir -p "$HOME/Downloads/aura/fixed"
   ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$f"   # empty = no audio: skip this step
   ffmpeg -v error -y -i "$f" -i "$f" -map 0:v:0 -map 1:a:0 -c:v copy \
     -af 'atrim=start=0.404,asetpts=PTS-STARTPTS' -c:a aac -b:a 192k -movflags +faststart \
     "$HOME/Downloads/aura/fixed/$(basename "$f" .mp4)_sync.mp4"
   ```

   No `ffmpeg` on the machine (`command -v ffmpeg`): skip the step and say so (`brew install ffmpeg` adds it). In the
   AachenUnreal repo the same cut is `Scripts/androidxr/aura_screenrec_fix.py fix <file>` (output
   `Saved/AuraScreenRec/fixed/<name>_sync.mp4`); there, pull into `Saved/AuraScreenRec/` instead of `~/Downloads/aura/`.
   After an Aura OS update re-measure before trusting 404 ms (AachenUnreal `Scripts/androidxr/probes/screenrec_sync_test.py`).

5. **Reveal it in Finder.** `open -R` the synced copy (the original when step 4 was skipped).

6. **Report** both absolute paths as markdown links, for example
   `[/Users/<you>/Downloads/aura/screen-....mp4](/Users/<you>/Downloads/aura/screen-....mp4)`, their sizes, and that the
   synced copy has the audio 404 ms earlier.

## Pitfalls

- Serial over Wi-Fi drops; if `pull` fails with "device offline", re-run `adb devices -l` and switch to the USB serial.
- `find -printf` does not exist on the device: a command using it prints nothing and looks like "no videos".
- Recordings may sit under `/sdcard/DCIM` or other folders; the search covers `/sdcard` and `/storage/emulated/0`.
- Never `rm` on the device as part of this skill; cleanup is a separate, confirmed request.
- Never shift the audio of the original file in place; the original stays as pulled, the fix is a separate `_sync.mp4`.
