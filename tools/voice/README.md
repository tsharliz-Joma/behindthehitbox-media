# Narration in Charles's voice

Behind the Hitbox videos are narrated in Charles's own voice, cloned with AI
(Chatterbox, MIT licence) with his consent, and posted with an AI label.
Use his voice only for the narration lines of Behind the Hitbox videos.

## The voice clip

The clip is NOT in this repo (this repo is public). It is stored privately in
the playbook doc's asset store:

- Artifact: https://claude.ai/artifact/LWjyHx6QVC1BznYSrmEjhX
- Asset id: c834cf94ab5853984952c5e6c7b0ccaa (an MP4 holding the audio)

Fetch it with the Artifact tool: action "read", url as above, path = the asset
id. It saves the file locally and says where. Keep it in the workspace only:
never commit it, upload it, or send it anywhere.

## Setup (once per session, about 3 minutes)

    bash tools/voice/setup_voice.sh

## Use

1. Find when each text card appears:

       ~/cbx/bin/python tools/voice/make_voice.py cards VIDEO.mp4

2. Write LINES.json: one line per text card, saying what the card says in
   natural spoken words, starting about 0.1 s after the card appears.
   About 3 words a second; each line must finish before the next card.

       [{"start": 0.05, "text": "Those slow elevator rides? They were secretly loading screens."},
        {"start": 3.6, "text": "In the first Mass Effect, elevator rides took forever."}]

3. Make and mix it (about a minute per line on CPU):

       ~/cbx/bin/python tools/voice/make_voice.py mix VIDEO.mp4 LINES.json VOICE_CLIP.mp4 OUT.mp4

4. Read the transcript it prints. Fix any line marked CHECK (reword or move
   it, or shorten the line) and run step 3 again. OUT.mp4 keeps the original
   picture and puts the voice over the music, levelled to -14 LUFS.

Optional: VOICE_EXAGGERATION (default 0.55, higher = more energy) and
VOICE_CFG (default 0.5, lower = slower and calmer).
