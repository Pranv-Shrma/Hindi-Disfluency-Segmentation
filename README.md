# Hindi Speech Disfluency Segmentation

This project is designed to identify and segment various speech disfluencies from a 10-hour Hindi audio dataset. The goal is to create a structured dataset of these disfluencies, including the segmented audio clips and detailed metadata.

## Methodology

The approach to identifying and segmenting disfluencies is systematic and follows the steps outlined below.

### 1. Disfluency Detection

Disfluency detection is performed on the transcription data associated with each audio recording. The process is as follows:

- **Pattern Matching**: A predefined set of regular expression (regex) patterns is used to identify disfluencies within the text of each transcribed segment.
- **Categorization**: The patterns are categorized into the following five types of disfluencies:
    1.  **Filled Pauses**: Common fillers like "अं", "उम्", "अह", etc.
    2.  **Repetitions**: Repeated words or phrases like "मैं-मैं", "वो-वो", "जी-जी".
    3.  **False Starts**: Incomplete or self-interrupted words like "जा—", "कर—", "वो तो".
    4.  **Prolongations**: Stretched or elongated sounds in words like "अच्छ्छ्छा", "हम्म्म", "आाा".
    5.  **Self-Corrections**: Phrases where the speaker corrects themselves, such as "कल— नहीं— परसों—".
- **Implementation**: The Python script iterates through each segment's transcription and applies these regex patterns. If a match is found, the segment is flagged as containing a disfluency.

### 2. Audio Clipping

For each segment where a disfluency is detected, the corresponding audio is clipped from the full recording.

- **Timestamp-Based Segmentation**: The transcription metadata for each segment includes precise `start` and `end` timestamps.
- **Audio Library**: The `pydub` library in Python is used to handle the audio processing. It loads the full audio recording and slices it based on the timestamps of the identified segment.
- **Output**: The resulting audio clip, which contains only the segment with the disfluency, is exported as a separate `.wav` file.

### 3. Preprocessing and Normalization

The primary preprocessing is focused on the textual data. No audio normalization (like volume leveling) is applied.

- **Text Cleaning**: Basic cleaning is performed on the transcription text by stripping leading/trailing whitespace before applying the regex patterns.
- **Data Handling**: The script downloads the audio and transcription files from URLs provided in the input `data.csv` and processes them locally.

## Output Dataset

The final output consists of a structured CSV file and a directory of segmented audio clips.

### 1. Sheet Format (`disfluency_dataset.csv`)

A single CSV file is generated, where each row corresponds to a single detected disfluency occurrence. The schema is as follows:

| Column                  | Description                                                                 |
| ----------------------- | --------------------------------------------------------------------------- |
| `disfluency_type`       | The type of disfluency detected (e.g., `filled_pause`, `repetition`).       |
| `audio_segment_url`     | The absolute local path to the segmented `.wav` audio clip.                 |
| `start_time (s)`        | The start time of the segment in the original recording (in seconds).       |
| `end_time (s)`          | The end time of the segment in the original recording (in seconds).         |
| `transcription_snippet` | The full transcription text of the segment containing the disfluency.       |
| `notes`                 | The specific word(s) within the snippet that matched the disfluency pattern. |

### 2. Segmented Audio Files

The segmented audio clips are organized in the `new_output_clips/` directory.

- A sub-directory is created for each `recording_id`.
- Inside each sub-directory, the clipped `.wav` files are stored, named sequentially (e.g., `1.wav`, `2.wav`, etc.).

## How to Run the Script

1.  **Prerequisites**: Ensure you have Python installed, along with the necessary libraries.
    ```bash
    pip install pydub requests
    ```
2.  **Configuration**: Before running, you can modify the user variables at the top of the `disfluency.py` script:
    - `metadata_csv`: Path to the input CSV file containing recording metadata.
    - `output_dir`: Name of the directory where the output clips and dataset will be saved.
    - `batch_size`: Number of recordings to download simultaneously.

3.  **Execution**: Run the script from your terminal.
    ```bash
    python disfluency.py
    ```

The script will download the data, process it, and generate the `disfluency_dataset.csv` file and audio clips in the specified output directory.
