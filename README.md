# ObjectTrack AI — Fahim Raza

Live webcam object detection and approximate object tracking, built for Streamlit Community Cloud. Select one or more of the 80 COCO classes in the filter sidebar, start the webcam, and see bounding boxes, confidence, temporary tracking IDs, movement trails, current count, inference FPS and latency. Save an annotated snapshot locally.

## Run
Python 3.12 recommended.
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Open directly in Chrome or Edge and grant camera permission. First use downloads the AI libraries and pretrained model from public CDNs and Google model storage; network access is required. No API key and no secrets.toml.

## Deploy
Commit app.py, requirements.txt, README.md, LICENSE and .gitignore to a public GitHub repo. Create a Streamlit Community Cloud app using main branch, app.py and Python 3.12. Open the app directly in HTTPS, not an embedded preview. Webcam permission must be granted in the browser.

## Architecture
Streamlit v2 custom component serves HTML, CSS and JavaScript from a single app.py file. The browser uses getUserMedia (camera only, no microphone), TensorFlow.js 4.22.0 and COCO-SSD 2.2.3 with the lightweight MobileNet v2 backbone. Model inference and filtering happen client-side, not on the Streamlit server. Inference inputs are capped at 640 pixels on the longest edge and configured rate is an upper limit. The detector predicts supported classes, then filters to selected classes. Class-aware greedy IoU matching associates detections across frames with a 1.3-second expiry. Counts of tracks created are approximate, not counts of unique people. IDs can change after movement or occlusion, and reset per session. No biometric recognition, audio, automatic recording or server-side camera data. Snapshot download is explicit and stays local. Use only authorized footage.

Model and code attribution: TensorFlow.js COCO-SSD, https://github.com/tensorflow/tfjs-models/tree/master/coco-ssd (Apache-2.0). Model is pretrained, not trained by the project author. Project uses Apache-2.0 license. Model library and weights are loaded on the client, not included in the archive. Accuracy varies by lighting, distance and device.

## Limitations
COCO classes are fixed; no custom classes/PPE detector. Tracking is lightweight IoU association, not ByteTrack/DeepSORT. Real camera FPS varies by device/browser. A webcam and access to public model/CDN hosts are required. Actual hosted inference and Streamlit deployment must be verified with a real camera.

## Streamlit component compatibility
CSS is embedded in the trusted HTML string instead of the separate css parameter, avoiding path/glob interpretation of the inline stylesheet. No pyproject.toml is required.

## Detection troubleshooting
Start at 30% confidence (use 20–25% for difficult lighting). The model collects candidates down to 10% and the UI separately applies the selected classes and display threshold. Candidate diagnostics show the top scores before filtering; low-scoring candidates are uncertain predictions, not confirmed objects. High thresholds such as 90% may legitimately show no boxes.
