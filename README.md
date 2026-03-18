# Scroll Stitcher

Scroll Stitcher is a memory-safe, cross-platform tool designed to convert video recordings of scrolling content into high-quality, paginated PDF documents. It is built using Python, KivyMD, and OpenCV.

## Features
- **V10 Phase Correlation:** Uses frequency-domain analysis for sub-pixel stitching accuracy.
- **Memory Efficiency:** Processes video as a stream to handle long recordings without high RAM usage.
- **Cross-Platform:** Runs natively via Python on Windows, macOS, and Linux. Can be compiled to an APK for Android.
- **Interactive Cropping:** Built-in UI to remove static headers and footers that interfere with stitching.
- **Android SAF Integration:** Uses Storage Access Framework for secure file picking and exporting on modern Android versions.

## Desktop Installation (Windows, macOS, Linux)
The most reliable way to run Scroll Stitcher on desktop is directly from the source code.

1. Clone the repository:
   git clone https://github.com/adiadvityam/Origin-Scroll-Stitcher.git
   cd Origin-Scroll-Stitcher

2. Install dependencies:
   pip install -r requirements.txt

3. Run the application:
   python main.py
   *(Note: You may need to use `python3` instead of `python` depending on your OS environment).*

## Android Compilation
To build an APK for Android, ensure you are in a Linux environment with Buildozer installed:
buildozer android debug

## Usage Instructions
1. **Load Video:** Select a video recording of a continuous scroll (unidirectional only).
2. **Crop:** Draw a box around the area that actually moves. You **MUST** exclude static parts like the status bar, clocks, or fixed navigation buttons.
3. **Configure Parameters:**
   - **Min Motion:** Ignore pixel movements smaller than this (Default: 10). This prevents minor camera jitter from ruining the stitch.
   - **Confidence:** How strictly the frames must match (0.15 is recommended).
   - **Frame Skip:** Skip specific frames to speed up processing.
4. **Process:** Start the processing and wait for the PDF export dialog (on Android) or the finished file (on Desktop).

## Author
ADIV (adiadvityam@gmail.com)

## License
This project is licensed under the MIT License.
