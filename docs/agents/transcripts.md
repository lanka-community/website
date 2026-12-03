# Transcripts

The owner records talks and Drills. A transcript turns a recording into text with timestamps, so a lesson can quote the exact minute.

## Make a transcript

`pnpm transcribe "<recording>"` (video or audio). It runs Whisper `large-v3` (faster-whisper) on the NVIDIA GPU and writes `<recording>.txt` next to the recording, one `[hh:mm:ss] text` line per segment. The first run downloads the model (about 3 GB). It stops when the `.txt` exists already, so an old transcript is never overwritten.

Transcripts and recordings stay out of the repo. A page quotes the time (for example 00:24:40) and says the idea in our own words.

## Known Whisper errors

Whisper writes game words wrong. Read them as:

| Whisper writes                   | Means           |
| -------------------------------- | --------------- |
| складний                         | SL              |
| тімліт                           | FTL             |
| колеметник                       | кулеметник (MG) |
| гп                               | гранатометник   |
| стандартна / універсальна ходьба | Клин (Wedge)    |
| файл                             | Колона (Column) |

Add a new error here when you find one.
