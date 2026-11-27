# SochSaathi

A voice-first fraction tutor for Telugu-speaking students in Classes 6–8. This Round 2 inclusive education prototype extends the Round 1 idea. Each student explains their reasoning, confirms what the tutor heard, and gets a roti-sharing prompt when their explanation suggests a misconception.

## Start the app

From a fresh checkout with Docker Compose installed:

```sh
docker compose up --build
```

Open **http://localhost:3000**. No keys or .env file are required. Use Chrome on localhost or HTTPS, allow microphone access, tap the mic and say “Help me practise fractions.” The tutor asks five questions. If browser recognition or microphone permission is unavailable, choose **Start with keyboard**, then type the same explanations.

## Try the first conversation

1. For the first comparison, say “One-third is bigger because three is bigger than two.”
2. Confirm the read-back with “అవును” or **Yes**. Rejecting it lets you try the explanation again.
3. Explain who gets a bigger piece when two equal rotis are shared by different numbers of friends.
4. For the new comparison say “One-fourth is bigger because fewer equal pieces make bigger pieces.” Confirm the read-back.
5. Open **Teacher view**, enter the demo PIN **1234**, and inspect the original explanation, English interpretation, follow-up and transfer check. Each completed question is saved in SQLite. Docker preserves the database in a named volume.

## Voice and data

Browser speech recognition handles Telugu dictation and may use the browser vendor’s network service. Docker includes eSpeak NG for keyless Telugu speech output. A browser Telugu voice or bilingual captions take over when server audio is unavailable. The tutor uses deterministic rules for the five question families. With no translation key, the English field gives a rule-based interpretation of Telugu reasoning.

To enable optional providers, copy `.env.example` to `.env`, fill the desired settings and restart Compose. Sarvam can synthesize Telugu and transcribe recorded clips in browsers without speech recognition. Gemini translates confirmed-candidate explanations into English. Provider failures fall back to local rules, local speech, or text input. Use fictional responses on public demo deployments. Teacher records contain transcripts. Set a private `TEACHER_PIN` before a supervised pilot.

## Run locally with Python 3.12

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn backend.main:app --port 3000
```

## Round 2 materials

- [Pitch deck (PDF)](docs/SochSaathi-pitch.pdf)
- [54-second captioned walkthrough (MP4, keyboard fallback)](docs/SochSaathi-demo.mp4)
- [Demo recording script](docs/demo-script.md)
- [Optional HTTPS deployment guide](docs/deploy.md)

