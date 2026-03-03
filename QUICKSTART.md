# Quick Start Guide

## Installation

```bash
# 1. Navigate to project directory
cd smart-study-gap-analyzer

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the application
python app.py
```

## Access the Application

Open your browser and navigate to:
```
http://localhost:5000
```

## How to Use

1. **Home Page** (/) - Select your profile
   - Choose Department (CSE, ECE, MECH)
   - Select Semester
   - Pick Subject

2. **Assessment** - Rate your knowledge
   - Click on each topic
   - Choose: Fully Known / Partially Known / Not Known

3. **Analysis** (/dashboard/<id>) - View results
   - See your preparedness percentage
   - View topic-wise breakdown
   - Study plan by day

4. **Export** - Download PDF
   - Click "Download Study Plan (PDF)"
   - Print or save for offline reference

## Project Contents

### Core Files
- `app.py` - Flask application with routes
- `models.py` - Database models and business logic
- `requirements.txt` - Python dependencies

### Templates (HTML)
- `base.html` - Base layout with navigation
- `index.html` - Student input and assessment form
- `dashboard.html` - Results and study plan
- `404.html` - Not found page
- `500.html` - Server error page

### Static Files
- `style.css` - Custom styling
- Chart.js - Embedded in templates

### Database
- `database.db` - Auto-created SQLite database

## Key Features

✅ **Department Coverage**
- CSE: Programming, Data Structures, Digital Electronics
- ECE: Circuits, Signals, Electromagnetics
- MECH: Mechanics, Thermodynamics, Fluid Dynamics

✅ **Scoring System**
- Fully Known = 2 points
- Partially Known = 1 point
- Not Known = 0 points

✅ **Study Plan**
- 3 hours for unknown topics
- 1.5 hours for partially known
- Max 5 hours per day
- Priority-based scheduling

✅ **Visual Dashboard**
- Topic-wise bar chart
- Readiness pie chart
- Color-coded heatmap
- Risk level indicator

✅ **PDF Export**
- Download personalized study plan
- Student info and analysis
- Day-by-day schedule

## Customization

### Add New Subject
Edit `models.py` → `SubjectLoader.SYLLABUS_DATA`:
```python
'DEPT': {
    SEMESTER: {
        'Subject Name': ['Topic1', 'Topic2', ...]
    }
}
```

### Change Study Hours
Edit `models.py` → `GapAnalyzer.generate_study_plan()`:
- Weak topics: Change `3` to desired hours
- Medium topics: Change `1.5` to desired hours

### Modify Colors
Edit `static/css/style.css` → `:root` section:
```css
--primary-color: #yourcolor;
--success-color: #yourcolor;
--warning-color: #yourcolor;
--danger-color: #yourcolor;
```

## Troubleshooting

### Port Already in Use
```bash
# Change port in app.py
app.run(debug=True, host='0.0.0.0', port=5001)  # Change 5000 to 5001
```

### Database Issues
```bash
# Delete database and restart
rm database.db
python app.py
```

### Import Errors
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

## Production Deployment

### Using Gunicorn
```bash
pip install gunicorn
gunicorn app:app --bind 0.0.0.0:5000 --workers 4
```

### Environment Variables
Create `.env` file:
```
FLASK_ENV=production
FLASK_SECRET_KEY=your-secret-key-here
```

### Database Backup
```bash
cp database.db database.db.backup
```

## Support

- Review README.md for full documentation
- Check app.py for available routes
- Modify models.py for business logic changes
- Update style.css for design customization

---

**Happy studying! 📚**
