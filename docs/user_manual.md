# Hum-to-Song User Manual

## Open the app

Follow the [README](../README.md) to install the dependencies and start Streamlit. Open the local URL it prints. Select **English**, **中文**, or **Español** from the language menu.

## Add a language

1. Open **More languages**. Click **Download JSON · Français** for a ready-to-use French pack. Click **Download JSON · Language template** to translate the interface into another language.
2. If you use the template, change `name` to the language name and translate the `messages` values. Keep each key and the two formatting fields `{rate:,}` and `{duration:.2f}`. Save the file as UTF-8 JSON.
3. Select the downloaded or edited JSON under **Upload a language pack**. Click **Use this language** to add and select it. The pack is available in the current session. Keep the file to import it in a later session.

## Choose a melody

1. Select **Record Humming**, allow microphone access if prompted, and record at least four clear notes. Alternatively, select **Upload Audio** and choose a WAV, FLAC, or OGG file up to 15 MiB.
2. Play the preview to check that the melody is audible. Select **Analyze Melody**. The app processes up to the first 30 seconds.
3. Play **Prepared Audio** and **After Noise Reduction** to compare them. Both WAV downloads are mono, 22,050 Hz, 16-bit PCM. The pitch chart shows pitch in Hz over time. Download the pitch CSV to inspect each time point and its voiced flag.
4. Read the song matches in the order shown. A short, noisy, or unfamiliar hum can produce no close match. Try a longer excerpt with clear notes, or check that the song is in your local catalog.

**Try a Demo Melody** provides four example clips. Select one, analyze it, and verify that its title appears first in **Song Matches**. Use the [database guide](database_design.md) to import your own reference melodies.

## Verify in the browser

- Allow real microphone access, record and play back a hum, then analyze and download the result. Repeat with a WAV, FLAC, and OGG upload.
- Process one valid clip. Change the file, change the input mode, or submit a damaged WAV. Verify that the prior output cannot be played or downloaded after the input changes, and that an invalid clip displays an error.
- Analyze a noisy hum. Compare the prepared and denoised versions and verify that the melody is still audible. Try a hum with a pause and check that the pitch CSV marks the pause as unvoiced.
- Repeat a successful submission and a validation error in the three built-in languages. Switch languages while viewing a result and check that the headings change and the result stays associated with the same input. Download and import the optional French pack. The browser controls microphone permission prompts.
- Try a melody from the intended client catalog and one outside it. Record the expected title and the displayed results for acceptance review.
