# The choir behind deck 8's door (the user, 2026-12-09)

From the user's video `reference/videos/chinese_singers.mov` (git-ignored; 51.7 s, 4K HEVC, AAC stereo 48 kHz). The
whole is quiet (about -40 dB a second) and its last second a loud bump (handling). By the voice's band (200 to 3000 Hz)
the strongest part is 23 to 38.5 s; after it the singing falls back toward the first half's level.

Cut with ffmpeg (the binary of the `imageio-ffmpeg` package: `python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"`):

    ffmpeg -ss <start> -t <length> -i chinese_singers.mov -map 0:1 -vn -ac 1 -ar 44100 \
      -af "highpass=f=120,loudnorm=I=-18:TP=-2:LRA=11,afade=t=in:d=0.6,afade=t=out:st=<length-1.2>:d=1.2" \
      -c:a libmp3lame -b:a 96k choir-<take>.mp3

| Take | From, length | |
|---|---|---|
| `choir-a.mp3` | 23.0 s, 15.5 s | the strongest part only |
| `choir-b.mp3` | 23.0 s, 26.5 s | the second half, as the user asked; its end has the user's chuckle (46.5 s on: a breathy burst, a thump at 47.2 s, breath again from 48.4 s) |
| `choir-c.mp3` | 23.0 s, 23.3 s | B cut at the choir's phrase end (46.3 s), faded out over 1.0 s (`afade=t=out:st=22.3:d=1.0`), the chuckle left out (the user, 2026-12-09): **the game's**, copied to `assets/sound/choir.mp3` |

Played by `src/world/choir.js` through `sfx.loop` (looped, faded in over 0.25 s, out in 0.08 s; `CHOIR.gain` 0.9).
