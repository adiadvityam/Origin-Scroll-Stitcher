# Scroll Stitcher

Scroll Stitcher is a memory-safe, cross-platform tool designed to convert video recordings of scrolling content into high-quality, paginated PDF documents. It is built using Python, KivyMD, and OpenCV.

## Features
- V10 Phase Correlation: Uses frequency-domain analysis for sub-pixel stitching accuracy.
- Memory Efficiency: Processes video as a stream to handle long recordings without high RAM usage.
- Cross-Platform: Supports Android (via Buildozer), Linux, and Windows (via PyInstaller).
- Interactive Cropping: Built-in UI to remove static headers and footers that interfere with stitching.
- Android SAF Integration: Uses Storage Access Framework for secure file picking and exporting on modern Android versions.

## Installation
1. Clone the repository:
   git clone https://github.com/adiadvityam/Origin-Scroll-Stitcher.git
   cd Origin-Scroll-Stitcher

2. Install dependencies:
   pip install -r requirements.txt

## Compilation
- Android: buildozer android debug deploy run
- Linux: pyinstaller ScrollStitcher.spec
- Windows: pyinstaller ScrollStitcher.spec

## Usage Instructions
1. Load Video: Select a video recording of a continuous scroll.
2. Crop: Draw a box around the area that actually moves. You MUST exclude static parts like the status bar or fixed navigation buttons.
3. Configure:
   - Min Motion: Ignore movements smaller than this (prevents jitter).
   - Confidence: How strictly the frames must match (0.15 is recommended).
4. Process: Start the processing and wait for the PDF export dialog (on Android) or the finished file (on Desktop).

## Author
ADIV (adiadvityam@gmail.com)

## License
This project is licensed under the MIT License.
