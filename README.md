# Smart Study Gap Analyzer

A comprehensive web application that analyzes students' syllabus coverage, identifies weak areas, and generates personalized study plans.

## Features

- **Student Input Form**: Select department, semester, and subject with dynamic topic loading
- **Gap Analysis**: Intelligent analysis of knowledge levels across topics
- **Study Plan Generation**: Automated daily study plans based on weak areas
- **Visual Dashboards**: Bar charts, pie charts, and heatmap tables
- **PDF Export**: Download personalized study plans as PDF
- **Risk Assessment**: Categorizes students into High Risk, Moderate Risk, or Exam Ready
- **Responsive Design**: Works on desktop and mobile devices

## Tech Stack

- **Backend**: Python 3.8+, Flask 2.3.2
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **Visualization**: Chart.js 4.4.0
- **PDF Generation**: ReportLab 4.0.4

## Project Structure

```
smart-study-gap-analyzer/
├── app.py                  # Main Flask application
├── models.py              # Database models and business logic
├── requirements.txt       # Python dependencies
├── database.db            # SQLite database (auto-created)
├── templates/
│   ├── base.html          # Base template with navigation
│   ├── index.html         # Student input form
│   ├── dashboard.html     # Analysis results and study plan
│   ├── 404.html           # Not found page
│   └── 500.html           # Server error page
├── static/
│   ├── css/
│   │   └── style.css      # Custom CSS styles
│   └── js/
│       └── chart.js       # Chart configurations (inline in templates)
└── README.md              # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Steps

1. **Clone/Download the project**
   ```bash
   cd smart-study-gap-analyzer
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open in browser**
   Navigate to `http://localhost:5000`

## Usage

### Step 1: Select Your Profile
- Choose your department (CSE, ECE, MECH)
- Select your semester (1-2 currently available)
- Pick your subject

### Step 2: Assess Your Knowledge
For each topic, select your knowledge level:
- **Fully Known** (2 points): You can teach this topic
- **Partially Known** (1 point): You understand the basics
- **Not Known** (0 points): You need to study this

### Step 3: Get Your Analysis
The system provides:
- **Preparedness Percentage**: Overall readiness score
- **Topic Classification**: Strong, medium, and weak topics
- **Visual Charts**: Bar chart of topic scores, pie chart of distribution
- **Risk Level**: High Risk, Moderate Risk, or Exam Ready

### Step 4: Study Plan
- Receive a day-by-day study plan
- Weak topics allocated 3 hours each
- Medium topics allocated 1.5 hours each
- Max 5 hours per day
- Download as PDF for offline access

## Scoring System

| Knowledge Level | Score | Study Hours |
|---|---|---|
| Fully Known | 2 | 0 (No need to study) |
| Partially Known | 1 | 1.5 hours |
| Not Known | 0 | 3 hours |

### Risk Assessment

| Preparedness % | Risk Level | Recommendation |
|---|---|---|
| < 40% | High Risk | Intensive study required immediately |
| 40-70% | Moderate Risk | Focused revision needed |
| > 70% | Exam Ready | Well prepared for exam |

## Available Departments & Subjects

### Computer Science & Engineering (CSE)
- **Semester 1**: Programming Fundamentals, Mathematics I
- **Semester 2**: Data Structures, Digital Electronics

### Electronics & Communication Engineering (ECE)
- **Semester 1**: Circuit Analysis, Signals and Systems
- **Semester 2**: Electromagnetics, Analog Electronics

### Mechanical Engineering (MECH)
- **Semester 1**: Engineering Mechanics, Material Science
- **Semester 2**: Thermodynamics, Fluid Mechanics

## Database Schema

### students table
- `id` (Primary Key)
- `department`
- `semester`
- `subject`
- `created_at`

### topics table
- `id` (Primary Key)
- `subject`
- `topic_name`

### progress table
- `id` (Primary Key)
- `student_id` (Foreign Key)
- `topic_id` (Foreign Key)
- `knowledge_level`
- `created_at`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Home page with input form |
| GET | `/api/semesters/<department>` | Get semesters for department |
| GET | `/api/subjects/<dept>/<sem>` | Get subjects for dept & semester |
| GET | `/api/topics/<dept>/<sem>/<subject>` | Get topics for a subject |
| POST | `/analyze` | Analyze student progress |
| GET | `/dashboard/<student_id>` | View analysis results |
| GET | `/download-pdf/<student_id>` | Download PDF study plan |

## Customization

### Add New Department/Subject
Edit `SubjectLoader.SYLLABUS_DATA` in `models.py`:

```python
'NEW_DEPT': {
    1: {
        'Subject Name': [
            'Topic 1',
            'Topic 2',
            # ... more topics
        ]
    }
}
```

### Change Study Hours
Modify in `GapAnalyzer.generate_study_plan()`:
- `Not Known` topics: Change `3` to desired hours
- `Partially Known` topics: Change `1.5` to desired hours
- Max daily hours: Change `max_hours_per_day=5` parameter

### Customize Colors
Edit CSS variables in `static/css/style.css`:
```css
:root {
    --primary-color: #1a73e8;
    --success-color: #28a745;
    --warning-color: #ffc107;
    --danger-color: #dc3545;
}
```

## Production Deployment

### Before Production
1. Change `SECRET_KEY` in `app.py`
2. Set `debug=False` in `app.run()`
3. Use a production WSGI server (Gunicorn, uWSGI)
4. Set up proper database backup strategy

### Deploy with Gunicorn
```bash
pip install gunicorn
gunicorn app:app --bind 0.0.0.0:5000
```

### Environment Setup
Create a `.env` file:
```
FLASK_ENV=production
FLASK_SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///database.db
```

## Technologies Used

- **Flask**: Lightweight Python web framework
- **SQLAlchemy**: ORM for database operations
- **Jinja2**: Template engine
- **Bootstrap 5**: Responsive CSS framework
- **Chart.js**: Interactive data visualization
- **ReportLab**: PDF generation
- **Font Awesome**: Icon library

## Features Implemented

✅ Clean Architecture (Separation of concerns)
✅ Production-Ready Code (Error handling, validation)
✅ Responsive UI (Mobile-friendly design)
✅ Database Integration (SQLite with proper schema)
✅ API Endpoints (RESTful routes)
✅ Data Visualization (Charts and heatmaps)
✅ PDF Export (Study plan download)
✅ Dynamic Content Loading (AJAX for dropdowns)
✅ Risk Assessment (Smart recommendations)
✅ Study Plan Generation (Optimized scheduling)

## Future Enhancements

- User authentication and profiles
- Progress tracking over time
- Peer comparison analytics
- AI-powered topic recommendations
- Email notifications for study reminders
- Integration with learning management systems
- Mobile app version

## License

MIT License - Feel free to use for educational purposes

## Support

For issues or feature requests, please create an issue in the repository.

---

**Made with ❤️ for students**
