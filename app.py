import cv2
import numpy as np
import os
import pandas as pd
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from flask import Flask, render_template, Response, request, redirect, url_for, jsonify

# --- Initialization ---
app = Flask(__name__)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
recognizer = cv2.face.LBPHFaceRecognizer_create()
attendance_dir = "Attendance"
os.makedirs(attendance_dir, exist_ok=True)

# --- Global Variables to store state ---
# In a real-world app, you might use a database or a more robust state management
known_faces = {} # Dictionary to map label ID to name
capture_mode = False # To control the capture process
capture_name = ""
capture_count = 0

# --- Helper Functions (from your original class) ---

def load_known_faces():
    """Load known faces from the recognizer file and create a name mapping."""
    global known_faces
    if os.path.exists('face_recognizer.yml'):
        recognizer.read('face_recognizer.yml')
        # This is a simplification. A real app needs a persistent name-to-label mapping.
        # For now, we'll rely on a separate file or a simple logic.
        # Let's assume you save names in a text file for simplicity.
        if os.path.exists('known_faces.txt'):
            with open('known_faces.txt', 'r') as f:
                for line in f:
                    label, name = line.strip().split(',')
                    known_faces[int(label)] = name
    else:
        known_faces = {}


def create_excel_attendance():
    """Create a new Excel attendance file for the day."""
    date_str = datetime.now().strftime("%d-%m-%Y")
    excel_file = os.path.join(attendance_dir, f"Attendance_{date_str}.xlsx")

    if os.path.exists(excel_file):
        return excel_file

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Attendance"
    
    headers = ["S.No", "Name", "Time", "Date", "Status"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")

    column_widths = [5, 20, 15, 15, 15]
    for col, width in enumerate(column_widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = width
    
    wb.save(excel_file)
    return excel_file

def get_existing_names_from_excel(excel_file):
    """Get a set of names already marked present in today's excel file."""
    if not os.path.exists(excel_file):
        return set()
    
    wb = openpyxl.load_workbook(excel_file)
    ws = wb.active
    existing_names = set()
    for row in range(2, ws.max_row + 1):
        name = ws.cell(row=row, column=2).value
        if name:
            existing_names.add(name)
    return existing_names

# --- Video Streaming and Face Processing ---

def generate_frames_for_add_face():
    """Generate video frames for adding a new face."""
    global capture_count, capture_mode, known_faces
    
    cap = cv2.VideoCapture(0)
    faces_to_train = []
    labels_to_train = []
    
    # Assign a new label ID
    new_label = len(known_faces)

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces_detected = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces_detected:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            if capture_mode and capture_count < 30:
                faces_to_train.append(gray[y:y+h, x:x+w])
                labels_to_train.append(new_label)
                capture_count += 1
        
        # Display capture status on the frame
        status_text = f"Capturing: {capture_count}/30" if capture_mode else "Ready to capture"
        cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, f"Name: {capture_name}", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        if capture_count >= 30:
            # Train and save the model
            if os.path.exists('face_recognizer.yml'):
                recognizer.read('face_recognizer.yml')
                recognizer.update(faces_to_train, np.array(labels_to_train))
            else:
                recognizer.train(faces_to_train, np.array(labels_to_train))

            recognizer.save('face_recognizer.yml')
            
            # Save the name-label mapping
            with open('known_faces.txt', 'a') as f:
                f.write(f"{new_label},{capture_name}\n")
            
            load_known_faces() # Reload the known faces
            
            # Reset capture state
            capture_mode = False
            capture_count = 0

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    cap.release()

def generate_frames_for_attendance():
    """Generate video frames and mark attendance."""
    cap = cv2.VideoCapture(0)
    excel_file = create_excel_attendance()
    existing_names = get_existing_names_from_excel(excel_file)
    load_known_faces()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            id, confidence = recognizer.predict(gray[y:y+h, x:x+w])
            name = "Unknown"
            color = (0, 0, 255) # Red for unknown

            if confidence < 100:
                name = known_faces.get(id, "Unknown")
                if name != "Unknown":
                    color = (0, 255, 0) # Green for known
                    
                    if name not in existing_names:
                        # Mark attendance in Excel
                        wb = openpyxl.load_workbook(excel_file)
                        ws = wb.active
                        row_num = ws.max_row + 1
                        time_str = datetime.now().strftime("%H:%M:%S")
                        date_str = datetime.now().strftime("%d-%m-%Y")

                        ws.cell(row=row_num, column=1, value=row_num-1)
                        ws.cell(row=row_num, column=2, value=name)
                        ws.cell(row=row_num, column=3, value=time_str)
                        ws.cell(row=row_num, column=4, value=date_str)
                        ws.cell(row=row_num, column=5, value="Present")

                        for col in range(1, 6):
                            ws.cell(row=row_num, column=col).alignment = Alignment(horizontal="center")
                        
                        wb.save(excel_file)
                        existing_names.add(name)
                        print(f"✅ Marked attendance for {name}")

            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, name, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    
    cap.release()

# --- Flask Routes ---

@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')

@app.route('/add_face')
def add_face_page():
    """Render the page for adding new faces."""
    return render_template('add_face.html')

@app.route('/start_capture', methods=['POST'])
def start_capture():
    """Starts the face capture process."""
    global capture_mode, capture_name, capture_count
    
    name = request.form.get('name')
    if not name:
        return jsonify({"status": "error", "message": "Name is required."}), 400
        
    capture_mode = True
    capture_name = name
    capture_count = 0
    
    return jsonify({"status": "success", "message": f"Starting capture for {name}."})

@app.route('/video_feed_add')
def video_feed_add():
    """Video streaming route for adding faces."""
    return Response(generate_frames_for_add_face(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/mark_attendance')
def mark_attendance_page():
    """Video streaming route for marking attendance."""
    return Response(generate_frames_for_attendance(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/view_attendance')
def view_attendance_page():
    """Display today's attendance from the Excel file."""
    date_str = datetime.now().strftime("%d-%m-%Y")
    excel_file = os.path.join(attendance_dir, f"Attendance_{date_str}.xlsx")
    
    if os.path.exists(excel_file):
        df = pd.read_excel(excel_file)
        # Convert dataframe to HTML table, remove index
        html_table = df.to_html(classes='table table-striped', index=False)
        return render_template_string("""
            <!doctype html>
            <html lang="en">
              <head>
                <meta charset="utf-8">
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <title>View Attendance</title>
                <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
              </head>
              <body>
                <div class="container mt-5">
                    <h1 class="text-center mb-4">Attendance for {{ date }}</h1>
                    {% if table %}
                        {{ table|safe }}
                    {% else %}
                        <p class="text-center">No attendance recorded today.</p>
                    {% endif %}
                    <div class="text-center mt-4">
                        <a href="/" class="btn btn-primary">Back to Home</a>
                    </div>
                </div>
              </body>
            </html>
        """, table=html_table, date=date_str)
    else:
        return "<h3>No attendance file found for today.</h3><a href='/'>Back to Home</a>"


# This special function is needed to render templates with variables without a dedicated file
def render_template_string(template_string, **context):
    from jinja2 import Environment, FileSystemLoader
    env = Environment(loader=FileSystemLoader('templates/'))
    template = env.from_string(template_string)
    return template.render(context)

if __name__ == '__main__':
    load_known_faces()
    app.run(debug=True)