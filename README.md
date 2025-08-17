# Face Recognition Attendance System

A comprehensive face recognition-based attendance system built with Python Flask and OpenCV. This system automatically recognizes faces and marks attendance in Excel format with timestamps.

## 🚀 Features

- **Real-time Face Recognition**: Uses OpenCV's LBPH face recognizer
- **Web Interface**: Clean and responsive web-based UI
- **Excel Attendance**: Automatically generates formatted Excel attendance sheets
- **Face Management**: Add new faces through webcam capture
- **Date-wise Tracking**: Separate attendance files for each date
- **Cross-platform**: Works on Windows, macOS, and Linux

## 🛠️ Tech Stack

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript
- **Computer Vision**: OpenCV with LBPH face recognition
- **Data Processing**: pandas, numpy
- **Excel Generation**: openpyxl
- **Web Server**: Flask development server

## 📋 Prerequisites

- Python 3.7 or higher
- Webcam (for face capture and recognition)
- pip (Python package manager)

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/face-recognition-attendance-system.git
cd face-recognition-attendance-system
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python app.py
```

### 4. Access the Application
Open your browser and navigate to: `http://localhost:5000`

## 🎯 Usage Guide

### Adding New Faces
1. Click on "Add New Face" in the web interface
2. Enter the person's name
3. Look at the camera - 30 images will be captured automatically
4. The system will train and save the face data

### Marking Attendance
1. Click on "Mark Attendance"
2. The system will recognize faces in real-time
3. Attendance will be automatically marked in Excel format
4. Check the "Attendance" folder for generated files

### Viewing Attendance
1. Click on "View Attendance" to see today's records
2. Excel files are saved in the "Attendance" folder with date stamps

## 📁 Project Structure

```
face-recognition-attendance-system/
├── app.py                          # Main Flask application
├── excel_attendance_system.py      # Attendance management system
├── face_recognizer.yml            # Trained face recognition model
├── index.html                     # Main web interface
├── requirements.txt               # Python dependencies
├── README.md                      # Project documentation
├── .gitignore                     # Git ignore rules
├── frontend/
│   ├── styles.css                 # CSS styling
│   ├── script.js                  # JavaScript functionality
│   ├── favicon.ico                # Website icon
│   └── requirements.txt           # Frontend dependencies
├── data/
│   ├── faces.pkl                  # Serialized face data
│   └── names.pkl                  # Serialized names data
└── Attendance/
    └── Attendance_DD-MM-YYYY.xlsx  # Generated attendance files
```

## 🔧 API Endpoints

- `GET /` - Main web interface
- `GET /add_face` - Add new face interface
- `POST /mark_attendance` - Mark attendance endpoint
- `GET /view_attendance` - View attendance records

## 🐛 Troubleshooting

### Common Issues

1. **Camera not working**: Ensure webcam is connected and not being used by another application
2. **Module not found**: Run `pip install -r requirements.txt` to install all dependencies
3. **Permission errors**: Run the application with appropriate permissions
4. **Face recognition accuracy**: Ensure good lighting and clear face images

### Performance Tips

- Use good lighting when adding faces
- Capture faces from different angles
- Keep the camera at eye level
- Ensure consistent background

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenCV community for face recognition algorithms
- Flask framework for web development
- Python community for excellent libraries

## 📞 Contact

For any questions or suggestions, please open an issue on GitHub or contact the project maintainer.

---

**Made with ❤️ by [Your Name]**
