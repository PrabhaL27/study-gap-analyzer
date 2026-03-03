import os
import json
from flask import Flask, render_template, request, jsonify, send_file
from models import db, Student, Topic, Progress, GapAnalyzer, SubjectLoader
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime


app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'

# Initialize database
db.init_app(app)

with app.app_context():
    db.create_all()
    SubjectLoader.load_topics_to_db()


@app.route('/')
def index():
    """Landing page"""
    return render_template('home.html')


@app.route('/analyzer')
def analyzer():
    """Student input form page"""
    departments = SubjectLoader.get_departments()
    return render_template('analyzer.html', departments=departments)


@app.route('/features')
def features():
    """Features page"""
    return render_template('features.html')


@app.route('/how-it-works')
def how_it_works():
    """How it works page"""
    return render_template('how-it-works.html')


@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@app.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')


@app.route('/api/semesters/<department>')
def get_semesters(department):
    """API endpoint to get semesters for a department"""
    semesters = SubjectLoader.get_semesters(department)
    return jsonify({'semesters': semesters})


@app.route('/api/subjects/<department>/<int:semester>')
def get_subjects(department, semester):
    """API endpoint to get subjects for a department and semester"""
    subjects = SubjectLoader.get_subjects(department, semester)
    return jsonify({'subjects': subjects})


@app.route('/api/topics/<department>/<int:semester>/<subject>')
def get_topics(department, semester, subject):
    """API endpoint to get topics for a subject"""
    topics = SubjectLoader.get_topics(department, semester, subject)
    return jsonify({'topics': topics})


@app.route('/analyze', methods=['POST'])
def analyze():
    """Analyze student progress and generate results"""
    try:
        data = request.get_json()
        
        # Validate input
        if not data or 'department' not in data or 'semester' not in data or 'subject' not in data:
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Create student record
        student = Student(
            department=data['department'],
            semester=int(data['semester']),
            subject=data['subject']
        )
        db.session.add(student)
        db.session.flush()  # Get student.id without committing
        
        # Process topic assessments
        topic_assessments = data.get('topics', {})
        
        for topic_name, knowledge_level in topic_assessments.items():
            topic = Topic.query.filter_by(
                subject=data['subject'],
                topic_name=topic_name
            ).first()
            
            if not topic:
                topic = Topic(subject=data['subject'], topic_name=topic_name)
                db.session.add(topic)
                db.session.flush()
            
            progress = Progress(
                student_id=student.id,
                topic_id=topic.id,
                knowledge_level=knowledge_level
            )
            db.session.add(progress)
        
        db.session.commit()
        
        # Perform analysis
        analysis = GapAnalyzer.analyze_student_progress(student.id)
        
        if not analysis:
            return jsonify({'error': 'No topics to analyze'}), 400
        
        # Generate study plan
        study_plan = GapAnalyzer.generate_study_plan(
            analysis['weak_topics'],
            analysis['medium_topics']
        )
        
        # build quiz questions for client-side use
        quiz_questions = GapAnalyzer.generate_quiz(analysis['all_topics'])
        
        # Prepare chart data
        chart_data = GapAnalyzer.get_topic_data_for_chart(analysis['all_topics'])
        
        return jsonify({
            'student_id': student.id,
            'analysis': analysis,
            'study_plan': study_plan,
            'chart_data': chart_data,
            'quiz_questions': quiz_questions
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/dashboard/<int:student_id>')
def dashboard(student_id):
    """Display analysis results and study plan"""
    student = Student.query.get(student_id)
    
    if not student:
        return render_template('404.html'), 404
    
    analysis = GapAnalyzer.analyze_student_progress(student_id)
    
    if not analysis:
        return render_template('404.html'), 404
    
    study_plan = GapAnalyzer.generate_study_plan(
        analysis['weak_topics'],
        analysis['medium_topics']
    )
    
    # quiz questions (for student self‑assessment)
    quiz_questions = GapAnalyzer.generate_quiz(analysis['all_topics'])
    
    chart_data = GapAnalyzer.get_topic_data_for_chart(analysis['all_topics'])
    
    return render_template(
        'dashboard.html',
        student=student,
        analysis=analysis,
        study_plan=study_plan,
        chart_data=json.dumps(chart_data),
        quiz_questions=quiz_questions,
        risk_level=analysis['risk_level']
    )


@app.route('/download-pdf/<int:student_id>')
def download_pdf(student_id):
    """Generate and download PDF study plan"""
    student = Student.query.get(student_id)
    
    if not student:
        return jsonify({'error': 'Student not found'}), 404
    
    analysis = GapAnalyzer.analyze_student_progress(student_id)
    study_plan = GapAnalyzer.generate_study_plan(
        analysis['weak_topics'],
        analysis['medium_topics']
    )
    
    # Create PDF
    buffer = BytesIO()
    pdf = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a73e8'),
        spaceAfter=30,
        alignment=1
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#1a73e8'),
        spaceAfter=12,
        spaceBefore=12
    )
    
    # Title
    elements.append(Paragraph("Smart Study Gap Analyzer", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Student info
    student_info_data = [
        ['Department', student.department],
        ['Semester', str(student.semester)],
        ['Subject', student.subject],
        ['Analysis Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
    ]
    
    student_table = Table(student_info_data, colWidths=[2*inch, 3*inch])
    student_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f0fe')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    
    elements.append(student_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Analysis Overview
    elements.append(Paragraph("Analysis Overview", heading_style))
    overview_data = [
        ['Metric', 'Value'],
        ['Preparedness %', f"{analysis['percentage']:.2f}%"],
        ['Total Score', f"{analysis['total_score']}/{analysis['max_score']}"],
        ['Risk Level', analysis['risk_level']['level']]
    ]
    
    overview_table = Table(overview_data, colWidths=[2*inch, 3*inch])
    overview_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    
    elements.append(overview_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Study Plan
    elements.append(Paragraph("Recommended Study Plan", heading_style))
    
    for day_plan in study_plan:
        day_heading = Paragraph(
            f"Day {day_plan['day']} ({day_plan['total_hours']} hours)",
            ParagraphStyle('DayHeading', parent=styles['Heading3'], fontSize=12)
        )
        elements.append(day_heading)
        
        tasks_data = [['Topic', 'Priority', 'Hours']]
        for task in day_plan['tasks']:
            tasks_data.append([
                task['topic'],
                task['priority'],
                str(task['hours'])
            ])
        
        tasks_table = Table(tasks_data, colWidths=[2.5*inch, 1.5*inch, 1*inch])
        tasks_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f0f0f0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        
        elements.append(tasks_table)
        elements.append(Spacer(1, 0.2*inch))
    
    # Build PDF
    pdf.build(elements)
    buffer.seek(0)
    
    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'study_plan_{student_id}.pdf'
    )


@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
