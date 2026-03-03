import os
import json
from datetime import datetime
from io import BytesIO

from flask import Flask, render_template, request, jsonify, send_file
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

from .models import db, Student, Topic, Progress, GapAnalyzer, SubjectLoader


# Flask App Configuration
app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

# IMPORTANT: Use /tmp for Vercel (only writable location)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:////tmp/study.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "production-secret-key"

db.init_app(app)


# Safe database initialization for serverless
@app.before_request
def initialize_database():
    db.create_all()


# -------------------- ROUTES --------------------

@app.route("/")
def index():
    return render_template("home.html")


@app.route("/analyzer")
def analyzer():
    departments = SubjectLoader.get_departments()
    return render_template("analyzer.html", departments=departments)


@app.route("/features")
def features():
    return render_template("features.html")


@app.route("/how-it-works")
def how_it_works():
    return render_template("how-it-works.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


# -------------------- API ROUTES --------------------

@app.route("/api/semesters/<department>")
def get_semesters(department):
    semesters = SubjectLoader.get_semesters(department)
    return jsonify({"semesters": semesters})


@app.route("/api/subjects/<department>/<int:semester>")
def get_subjects(department, semester):
    subjects = SubjectLoader.get_subjects(department, semester)
    return jsonify({"subjects": subjects})


@app.route("/api/topics/<department>/<int:semester>/<subject>")
def get_topics(department, semester, subject):
    topics = SubjectLoader.get_topics(department, semester, subject)
    return jsonify({"topics": topics})


@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "Invalid input"}), 400

        student = Student(
            department=data["department"],
            semester=int(data["semester"]),
            subject=data["subject"]
        )

        db.session.add(student)
        db.session.flush()

        topic_assessments = data.get("topics", {})

        for topic_name, knowledge_level in topic_assessments.items():
            topic = Topic.query.filter_by(
                subject=data["subject"],
                topic_name=topic_name
            ).first()

            if not topic:
                topic = Topic(
                    subject=data["subject"],
                    topic_name=topic_name
                )
                db.session.add(topic)
                db.session.flush()

            progress = Progress(
                student_id=student.id,
                topic_id=topic.id,
                knowledge_level=knowledge_level
            )

            db.session.add(progress)

        db.session.commit()

        analysis = GapAnalyzer.analyze_student_progress(student.id)

        study_plan = GapAnalyzer.generate_study_plan(
            analysis["weak_topics"],
            analysis["medium_topics"]
        )

        chart_data = GapAnalyzer.get_topic_data_for_chart(
            analysis["all_topics"]
        )

        return jsonify({
            "student_id": student.id,
            "analysis": analysis,
            "study_plan": study_plan,
            "chart_data": chart_data
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/dashboard/<int:student_id>")
def dashboard(student_id):
    student = Student.query.get(student_id)

    if not student:
        return render_template("404.html"), 404

    analysis = GapAnalyzer.analyze_student_progress(student_id)

    if not analysis:
        return render_template("404.html"), 404

    study_plan = GapAnalyzer.generate_study_plan(
        analysis["weak_topics"],
        analysis["medium_topics"]
    )

    chart_data = GapAnalyzer.get_topic_data_for_chart(
        analysis["all_topics"]
    )

    return render_template(
        "dashboard.html",
        student=student,
        analysis=analysis,
        study_plan=study_plan,
        chart_data=json.dumps(chart_data),
        risk_level=analysis["risk_level"]
    )


@app.route("/download-pdf/<int:student_id>")
def download_pdf(student_id):
    student = Student.query.get(student_id)

    if not student:
        return jsonify({"error": "Student not found"}), 404

    analysis = GapAnalyzer.analyze_student_progress(student_id)

    study_plan = GapAnalyzer.generate_study_plan(
        analysis["weak_topics"],
        analysis["medium_topics"]
    )

    buffer = BytesIO()
    pdf = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []

    styles = getSampleStyleSheet()

    elements.append(Paragraph("Smart Study Gap Analyzer", styles["Heading1"]))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph(f"Department: {student.department}", styles["Normal"]))
    elements.append(Paragraph(f"Semester: {student.semester}", styles["Normal"]))
    elements.append(Paragraph(f"Subject: {student.subject}", styles["Normal"]))
    elements.append(Spacer(1, 0.3 * inch))

    for day in study_plan:
        elements.append(Paragraph(f"Day {day['day']}", styles["Heading3"]))
        for task in day["tasks"]:
            elements.append(
                Paragraph(
                    f"- {task['topic']} ({task['hours']} hrs)",
                    styles["Normal"]
                )
            )
        elements.append(Spacer(1, 0.2 * inch))

    pdf.build(elements)
    buffer.seek(0)

    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"study_plan_{student_id}.pdf"
    )


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template("500.html"), 500