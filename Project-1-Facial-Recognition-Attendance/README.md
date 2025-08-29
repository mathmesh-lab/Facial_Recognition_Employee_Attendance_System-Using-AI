# Facial Recognition Based Attendance System

# Project Overview  
This project creates an automated employee attendance system using facial recognition technology. Instead of relying on manual entry or traditional biometric devices, this system uses computer vision and face recognition to identify authorized personnel in real-time. It securely marks attendance and prevents fraudulent or proxy attendance. The solution improves workplace security and provides timely attendance data to help manage the workforce and reporting.

# Features  
- Uses camera feed or video input to detect and recognize faces.  
- Matches detected faces against a trained database of known employee face encodings.  
- Allows configuration of recognition strictness through adjustable tolerance levels.  
- Implements cooldown timing to prevent multiple attendance marks for the same employee in a short time.  
- Logs attendance events into an SQLite database and daily CSV files for auditing and record-keeping.  
- Provides a user-friendly interface with real-time video display, highlighting recognized faces with labels.  
- Supports filtering authorized personnel through allowlists for better control.  

# Provided Scripts  
- app.py: This is the main attendance application that processes video input (webcam or file), performs face detection, recognizes against known encodings, applies cooldown logic, marks attendance, and displays results in a window.  
- encode_faces.py: This script prepares face encodings from a folder with employee photos. It detects faces in images, computes embeddings, and saves them for quick matching during attendance.  
- helpers.py: This file contains functions for initializing the attendance database, logging events, managing cooldown to avoid quick duplicate marking, and exporting attendance to CSV.  
- requirements.txt: This lists required Python libraries like opencv-python, numpy, pandas, and face_recognition for installation.  

# Setup and Installation  
*Install dependencies using:*  

```bash  
pip install -r requirements.txt  
```  
Make sure you have compatible versions of OpenCV and face_recognition packages installed.  

Usage Instructions  
Prepare a dataset of known faces organized into subfolders named after employees.  

*Run face encoding:*  

```bash  
python encode_faces.py --faces data/known_faces --out models/encodings.pkl  
```  
*Run the attendance app with webcam or video file input:*  

```bash  
python app.py --enc models/encodings.pkl --video "" --width 800 --tolerance 0.5 --cooldown 300 --authorized "Alice,Bob"  
```  
Use `--video ""` for the webcam; specify the file path for a video file.  

Adjust `--tolerance` to set the strictness of face matching (lower means stricter).  

Set `--cooldown` to control the minimum seconds between duplicate attendance marks.  

Use `--authorized` to limit attendance marking to specific people.  

Press 'q' to exit the interface.  

# Data Storage  
Attendance records are stored in:  

- SQLite database at data/attendance.db.  
- Daily CSV files named attendance_YYYY-MM-DD.csv for easy sharing and audits.