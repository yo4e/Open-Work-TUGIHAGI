# Shift subtitle timing

If a caption appears at 12.000 seconds but you hear the line at 12.350,
delay the subtitles by 350 milliseconds. From the repository root, run

```sh
python3 subtitles/shift_srt.py captions.srt 350 delayed.srt
```

If the captions appear half a second late, move them earlier instead.

```sh
python3 subtitles/shift_srt.py captions.srt -500 earlier.srt
```

Compare a line near the start and one near the end. If their delays differ,
a constant offset won't correct the drift.

## File handling

- Use Python 3.9+ with no extra packages. On Windows, use `py -3` in place of `python3`.
- Supply a UTF-8 SRT file with numbered cues separated by blank lines and timestamps like `00:00:12,000 --> 00:00:14,000`.
- The script reads the track into memory and writes a new local file. It never replaces an existing file and makes no network requests.
- A shift before zero or an invalid timing line stops conversion before output is created. No cues are clipped or dropped. Caption text, line endings and a UTF-8 byte order mark are preserved.

Run the tests with `python3 -m unittest discover -s subtitles -v`.
