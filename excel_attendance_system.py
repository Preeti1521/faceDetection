import cv2
import numpy as np
import os
import pandas as pd
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

class ExcelAttendanceSystem:
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.known_faces = {}
        self.attendance_dir = "Attendance"
        os.makedirs(self.attendance_dir, exist_ok=True)
        
    def add_face(self, name):
        """Add a new face to the system"""
        print(f"\n📸 Adding face for: {name}")
        cap = cv2.VideoCapture(0)
        faces = []
        labels = []
        
        count = 0
        while count < 30:  # Capture 30 images
            ret, frame = cap.read()
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces_detected = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces_detected:
                faces.append(gray[y:y+h, x:x+w])
                labels.append(len(self.known_faces))
                count += 1
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                cv2.putText(frame, f"Capturing {count}/30", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            
            cv2.imshow('Adding Face', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        if faces:
            self.recognizer.train(faces, np.array(labels))
            self.known_faces[name] = len(self.known_faces)
            self.recognizer.save('face_recognizer.yml')
            print(f"✅ Successfully added {name}")
            return True
        return False
    
    def create_excel_attendance(self):
        """Create Excel attendance file with formatting"""
        date_str = datetime.now().strftime("%d-%m-%Y")
        excel_file = os.path.join(self.attendance_dir, f"Attendance_{date_str}.xlsx")
        
        # Create workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Attendance"
        
        # Headers
        headers = ["S.No", "Name", "Time", "Date", "Status"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
        
        # Set column widths
        column_widths = [5, 20, 15, 15, 15]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = width
        
        wb.save(excel_file)
        return excel_file
    
    def mark_attendance_excel(self):
        """Mark attendance and save to Excel"""
        if not os.path.exists('face_recognizer.yml'):
            print("❌ No trained faces found. Please add faces first.")
            return
            
        self.recognizer.read('face_recognizer.yml')
        cap = cv2.VideoCapture(0)
        
        # Create Excel file
        date_str = datetime.now().strftime("%d-%m-%Y")
        excel_file = os.path.join(self.attendance_dir, f"Attendance_{date_str}.xlsx")
        
        if not os.path.exists(excel_file):
            excel_file = self.create_excel_attendance()
        
        # Load existing Excel
        wb = openpyxl.load_workbook(excel_file)
        ws = wb.active
        
        # Get existing names
        existing_names = set()
        for row in range(2, ws.max_row + 1):
            name = ws.cell(row=row, column=2).value
            if name:
                existing_names.add(name)
        
        print(f"\n📋 Excel Attendance System Running")
        print(f"📊 Already marked: {len(existing_names)} people")
        print("Press 'q' to quit")
        
        while True:
            ret, frame = cap.read()
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                id, confidence = self.recognizer.predict(gray[y:y+h, x:x+w])
                
                if confidence < 100:
                    name = list(self.known_faces.keys())[id] if id < len(self.known_faces) else "Unknown"
                    
                    if name != "Unknown" and name not in existing_names:
                        # Add to Excel
                        row_num = ws.max_row + 1
                        time_str = datetime.now().strftime("%H:%M:%S")
                        
                        ws.cell(row=row_num, column=1, value=row_num-1)  # S.No
                        ws.cell(row=row_num, column=2, value=name)  # Name
                        ws.cell(row=row_num, column=3, value=time_str)  # Time
                        ws.cell(row=row_num, column=4, value=date_str)  # Date
                        ws.cell(row=row_num, column=5, value="Present")  # Status
                        
                        # Style the new row
                        for col in range(1, 6):
                            cell = ws.cell(row=row_num, column=col)
                            cell.alignment = Alignment(horizontal="center")
                        
                        wb.save(excel_file)
                        existing_names.add(name)
                        print(f"✅ Marked attendance for {name} at {time_str}")
                    
                    color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                    cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                    cv2.putText(frame, f"{name} ({confidence:.1f}%)", (x, y-10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
                else:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                    cv2.putText(frame, "Unknown", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
            
            # Show info
            info_text = f"Marked: {len(existing_names)}/{len(self.known_faces)}"
            cv2.putText(frame, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow('Excel Attendance System', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        # Show summary
        print(f"\n📊 Attendance Summary:")
        print(f"Total known faces: {len(self.known_faces)}")
        print(f"Marked today: {len(existing_names)}")
        print(f"Excel file saved to: {excel_file}")
        
        # Show Excel data
        self.view_excel_attendance()
    
    def view_excel_attendance(self):
        """View today's Excel attendance"""
        date_str = datetime.now().strftime("%d-%m-%Y")
        excel_file = os.path.join(self.attendance_dir, f"Attendance_{date_str}.xlsx")
        
        if os.path.exists(excel_file):
            df = pd.read_excel(excel_file)
            if len(df) > 0:
                print("\n📋 Today's Excel Attendance:")
                print(df.to_string(index=False))
                print(f"\n📁 File location: {excel_file}")
            else:
                print("❌ No attendance recorded today")
        else:
            print("❌ No Excel attendance file found for today")

# Main menu
def main():
    system = ExcelAttendanceSystem()
    
    while True:
        print("\n🎯 Excel Attendance System")
        print("1. Add new face")
        print("2. Mark attendance (Excel)")
        print("3. View Excel attendance")
        print("4. Exit")
        
        choice = input("\nEnter choice (1-4): ")
        
        if choice == "1":
            name = input("Enter person name: ")
            system.add_face(name)
        elif choice == "2":
            system.mark_attendance_excel()
        elif choice == "3":
            system.view_excel_attendance()
        elif choice == "4":
            break
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    # Install required package
    try:
        import openpyxl
    except ImportError:
        print("Installing openpyxl...")
        os.system("pip install openpyxl")
    
    main()

# export = ExcelAttendanceSystem:
