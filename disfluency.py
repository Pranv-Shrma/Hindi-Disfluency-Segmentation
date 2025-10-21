import os
import re
import csv
import json
import requests
from pydub import AudioSegment
from time import sleep

# -------------------------------
# 1. User variables (no args)
# -------------------------------
metadata_csv = "data.csv"  # Input CSV with audio and transcription URLs
output_dir = "new_output_clips"  # Root output folder
batch_size = 2  # Number of recordings to download at once

# -------------------------------
# 2. Disfluency patterns
# -------------------------------
DISFLUENCY_PATTERNS = {
    "filled_pause": r"\b(अं|अँ|उम्|हम्|हम्म|उम्म|अह|ओके|अ अ|ह ह ह|ज़|हुह|ओह|उह|हुं हुं|हह|आह|उ उ|हूँ|हम्म्म|आं|आं…|अः|हां…|उहं)\b",
    
    "repetition": r"\b(मैं-मैं|वो-वो|ये-ये|जी-जी|उह उह|दो दो|हम्म हम्म|वो तो वो तो|हाँ-हाँ-हाँ-हाँ|हाँ यस सर – हाँ यस सर|आ रही आ रही आ रही|हम्म-हम्म-हम्म|हम्म-हम्म-हम्म-हम्म|वहीं-वहीं-वहीं|आप-आप|नहीं-नहीं|नहीं-नहीं-नहीं|हैलो हैलो|सर-सर|जी-जी-जी|जी-हाँ-हाँ-जी-हाँ|हा हा|नहीं-नहीं-नहीं-नहीं|हाँ-हाँ-हम्-हम्|लेकिन लेकिन|अच्छा-अच्छा|जी जी जी जी जी जी|अच्छा अच्छा हम्म हम्म|हम्म हम्म हम्म हम्म हम्म हम्म हम्म|नहीं नहीं नहीं नहीं नहीं नहीं नहीं|उम्म उम्म|मैंने मैंने|ओके ओके ओके|बिल्कुल बिल्कुल|ह ह ह ह ह|आ आ|बहुत बहुत|क्या-क्या|कभी-कभी|हां जी हां जी|अह अह अह|यस यस यस|राइट राइट|सारी सारी|ये ये ये|देखो देखो|बूँद बूँद|बिल्कुल बिल्कुल बिल्कुल|बहुत बढ़िया बहुत बढ़िया|किसी किसी किसी|जी जी जी हांजी बिल्कुल सही बात है|जी जी जी जी|तू-तू|वहीं-वहीं|अब-अब|हां-हां-हां|हम्म-हम्म-हम्म|हूँ हूँ)\b",
    
    "false_start": r"\b(जा—|कर—|ले—|कह—|वो तो|तब तक हां|आप अ|बोव|अच्छ|बचन|ज-ज|म मैंने मैंने|अच्-|बिल्-|लू—|ह ह ह|बिल|मम-|प-|न-|ह हम्म|अभी आई अभी आई|ऐह|क-|अरे|ओहो|वो वो|आ-|जैसे-अ वो|बग बग बग|मु—|बस बस|मुझे नहीं, मुझे लगता है|सु—|बन—|में—|अ—|म—|त—|व—|नही—|सर—|पर—|काम क—|हा ओ)\b",
    
    "prolongation": r"\b(अच्छ्छ्छा|हम्म्म|आाा|अरे रे रे|अह|नहीं नी नी नी|अ अ अ अ|रुकोओओ|नाआआ|हांआआ|नहींईईई|हाँआआआ|हूँ हूँ हूँ हूँ|हुं हुं हुं हुं हुं हुं|हूँ हूँ हूँ हूँ हूँ हूँ हूँ|अच्छ्छ्छा|हम्म्म|आाा|हाँाँाँ|ओोो|ईईई|रेेे|अरेेे|हांंं|उंंं|आंंं|अह्ह्ह)\b",
    
    "self_correction": r"\b(कल—|नहीं—|परसों—|माफ़—|नहीं तो हां तो ये|हम्म जी नहीं|पहले तो इतना मतलब|ये तो बाकी तो|मो मा में महाराष्ट्र|हां ये भी है ये है है ऐ|अ पे से|बट अगर मैं आपको फिर भी अगर बताऊँ|हम लोग ज्यादा कॉलेज में मतलब कॉलेज तभी|कुछ ना कुछ तो मेरे तो|ये__वो|मैं स्कूल__ कॉलेज|मैं सोच रहा हूँ नहीं|आज__कल|ये तो मैं भी मानता हूँ तो मतलब|एक्चुअली बनाते हुए मतलब मान के चलिए|सात आठ आठ साल|जो भी तरीका जो भी है|हाँ हाँ नहीं हाँ|वो ना वो जो|हाँ हूँ वो तो है वो तो है|हाँ बहुत हाँ वो भी है|मैंने सुना है__नहीं|यह आसान काम है नहीं कठिन|बचा- बताना|बिल बिलकुल|ब ब बरसात|चोर मा चोर|आज—|अभी—|नहीं तो—|मेरा—नहीं—|हाँ—नहीं—|ठीक—नहीं—|वो—नहीं—|आह—नहीं—|रहने दो—|हां—मतलब—)\b"
}

# -------------------------------
# 3. Helper functions
# -------------------------------
def detect_disfluencies(text):
    matches = []
    clean_text = text.strip()
    for dtype, pattern in DISFLUENCY_PATTERNS.items():
        if re.search(pattern, clean_text):
            matches.append(dtype)
    return matches

def clip_audio_segment(audio_path, start_time, end_time, out_path):
    audio = AudioSegment.from_wav(audio_path)
    clip = audio[start_time*1000:end_time*1000]
    clip.export(out_path, format="wav")

def download_file(url, out_path):
    if os.path.exists(out_path):
        return
    print(f"Downloading {url} ...")
    resp = requests.get(url)
    resp.raise_for_status()
    with open(out_path, "wb") as f:
        f.write(resp.content)

# -------------------------------
# 4. Main processing
# -------------------------------
def process_dataset(metadata_csv, output_dir, batch_size=2):
    os.makedirs(output_dir, exist_ok=True)

    with open(metadata_csv, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        records = list(reader)

    output_rows = []

    # Batch download 2 recordings at a time
    for i in range(0, len(records), batch_size):
        batch = records[i:i+batch_size]
        for r in batch:
            rec_id = r["recording_id"]
            audio_url = r["rec_url_gcp"]
            transcription_url = r["transcription_url_gcp"]

            audio_path = os.path.join(output_dir, f"{rec_id}.wav")
            trans_path = os.path.join(output_dir, f"{rec_id}.json")

            # Download audio & transcription
            download_file(audio_url, audio_path)
            download_file(transcription_url, trans_path)
            sleep(0.5)  # avoid overwhelming server

    # Now process all recordings
    for r in records:
        rec_id = r["recording_id"]
        audio_path = os.path.join(output_dir, f"{rec_id}.wav")
        trans_path = os.path.join(output_dir, f"{rec_id}.json")
        rec_folder = os.path.join(output_dir, str(rec_id))
        os.makedirs(rec_folder, exist_ok=True)

        # Load transcription
        with open(trans_path, encoding="utf-8") as tf:
            trans_data = json.load(tf)

        # JSON is a list of segments
        segments = trans_data

        clip_count = 1
        for seg in segments:
            text = seg.get("text", "")
            start = float(seg.get("start", 0))
            end = float(seg.get("end", 0))
            found_types = detect_disfluencies(text)

            if not found_types:
                continue  # skip segments with no disfluency

            for dtype in found_types:
                clip_name = f"{clip_count}.wav"
                clip_path = os.path.join(rec_folder, clip_name)

                # Clip audio segment
                clip_audio_segment(audio_path, start, end, clip_path)

                # Capture matched disfluency words
                pattern = DISFLUENCY_PATTERNS[dtype]
                matched_words = ", ".join(re.findall(pattern, text))

                output_rows.append({
                    "disfluency_type": dtype,
                    "audio_segment_url": os.path.abspath(clip_path),
                    "start_time (s)": start,
                    "end_time (s)": end,
                    "transcription_snippet": text,
                    "notes": matched_words
                })

                clip_count += 1

    # Write CSV
    if output_rows:
        out_csv = os.path.join(output_dir, "disfluency_dataset.csv")
        with open(out_csv, "w", newline="", encoding="utf-8") as cf:
            writer = csv.DictWriter(cf, fieldnames=output_rows[0].keys())
            writer.writeheader()
            writer.writerows(output_rows)
        print(f"\n✅ Disfluency dataset created: {out_csv}")
        print(f"🎧 Total disfluency clips: {len(output_rows)}")
    else:
        print("⚠️ No disfluencies detected.")

# -------------------------------
# 5. Run the script
# -------------------------------
if __name__ == "__main__":
    process_dataset(metadata_csv, output_dir, batch_size=batch_size)
