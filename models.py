from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


db = SQLAlchemy()


class Student(db.Model):
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    department = db.Column(db.String(50), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    progress = db.relationship('Progress', backref='student', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Student {self.id}>'


class Topic(db.Model):
    __tablename__ = 'topics'
    
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(100), nullable=False)
    topic_name = db.Column(db.String(255), nullable=False)
    
    progress = db.relationship('Progress', backref='topic', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Topic {self.topic_name}>'


class Progress(db.Model):
    __tablename__ = 'progress'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey('topics.id'), nullable=False)
    knowledge_level = db.Column(db.String(50), nullable=False)  # "Fully Known", "Partially Known", "Not Known"
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Progress {self.id}>'
    
    def get_score(self):
        """Get numerical score based on knowledge level"""
        scores = {
            "Fully Known": 2,
            "Partially Known": 1,
            "Not Known": 0
        }
        return scores.get(self.knowledge_level, 0)


class GapAnalyzer:
    """Gap analysis and study plan generation"""
    
    @staticmethod
    def analyze_student_progress(student_id):
        """Analyze student progress and calculate metrics"""
        student = Student.query.get(student_id)
        progress_records = Progress.query.filter_by(student_id=student_id).all()
        
        if not progress_records:
            return None
        
        total_score = sum(p.get_score() for p in progress_records)
        max_score = len(progress_records) * 2
        percentage = (total_score / max_score * 100) if max_score > 0 else 0
        
        # Categorize topics
        weak_topics = []
        strong_topics = []
        medium_topics = []
        
        for progress in progress_records:
            topic_data = {
                'name': progress.topic.topic_name,
                'level': progress.knowledge_level,
                'score': progress.get_score()
            }
            
            if progress.knowledge_level == "Not Known":
                weak_topics.append(topic_data)
            elif progress.knowledge_level == "Fully Known":
                strong_topics.append(topic_data)
            else:
                medium_topics.append(topic_data)
        
        # Sort by score
        weak_topics.sort(key=lambda x: x['score'])
        
        return {
            'percentage': round(percentage, 2),
            'total_score': total_score,
            'max_score': max_score,
            'weak_topics': weak_topics,
            'strong_topics': strong_topics,
            'medium_topics': medium_topics,
            'all_topics': [
                {'name': p.topic.topic_name, 'level': p.knowledge_level, 'score': p.get_score()}
                for p in progress_records
            ],
            'risk_level': GapAnalyzer.get_risk_level(percentage)
        }
    
    @staticmethod
    def get_risk_level(percentage):
        """Determine risk level based on preparedness percentage"""
        if percentage < 40:
            return {"level": "High Risk", "color": "danger", "message": "⚠️ High Priority: Intensive study required immediately"}
        elif percentage < 70:
            return {"level": "Moderate Risk", "color": "warning", "message": "📌 Moderate Priority: Focused revision needed"}
        else:
            return {"level": "Exam Ready", "color": "success", "message": "✅ Well Prepared: You're ready for the exam"}
    
    @staticmethod
    def generate_study_plan(weak_topics, medium_topics, max_hours_per_day=5):
        """Generate optimized daily study plan"""
        study_items = []
        
        # Add weak topics (3 hours each)
        for topic in weak_topics:
            study_items.append({
                'topic': topic['name'],
                'hours': 3,
                'priority': 'High',
                'level': 'Not Known'
            })
        
        # Add medium topics (1.5 hours each)
        for topic in medium_topics:
            study_items.append({
                'topic': topic['name'],
                'hours': 1.5,
                'priority': 'Medium',
                'level': 'Partially Known'
            })
        
        # Sort by priority and hours (descending)
        study_items.sort(key=lambda x: (x['priority'] != 'High', -x['hours']))
        
        # Distribute across days
        daily_plans = []
        current_day = 1
        current_day_hours = 0
        current_day_tasks = []
        
        for item in study_items:
            if current_day_hours + item['hours'] > max_hours_per_day:
                if current_day_tasks:
                    daily_plans.append({
                        'day': current_day,
                        'tasks': current_day_tasks,
                        'total_hours': round(current_day_hours, 1)
                    })
                    current_day += 1
                    current_day_hours = 0
                    current_day_tasks = []
            
            current_day_tasks.append(item)
            current_day_hours += item['hours']
        
        # Add remaining tasks
        if current_day_tasks:
            daily_plans.append({
                'day': current_day,
                'tasks': current_day_tasks,
                'total_hours': round(current_day_hours, 1)
            })
        
        return daily_plans
    
    @staticmethod
    def get_topic_data_for_chart(all_topics):
        """Prepare topic scores for chart visualization"""
        return {
            'labels': [t['name'] for t in all_topics],
            'scores': [t['score'] for t in all_topics]
        }


class SubjectLoader:
    """Load subject and syllabus data"""
    
    SYLLABUS_DATA = {
        'CSE': {
            1: {
                'Programming Fundamentals': [
                    'Variables and Data Types',
                    'Control Structures',
                    'Functions and Modular Programming',
                    'Arrays and Strings',
                    'Debugging Techniques'
                ],
                'Mathematics I': [
                    'Differential Calculus',
                    'Integral Calculus',
                    'Linear Algebra Basics',
                    'Vector Spaces',
                    'Applications of Calculus'
                ]
            },
            2: {
                'Data Structures': [
                    'Linked Lists',
                    'Stacks and Queues',
                    'Trees and Binary Search Trees',
                    'Graph Representations',
                    'Sorting and Searching Algorithms'
                ],
                'Digital Electronics': [
                    'Boolean Algebra',
                    'Logic Gates',
                    'Combinational Circuits',
                    'Sequential Circuits',
                    'Flip-Flops'
                ]
            }
        },
        'ECE': {
            1: {
                'Circuit Analysis': [
                    'Ohm\'s Law and Kirchhoff\'s Laws',
                    'Node and Mesh Analysis',
                    'Thevenin\'s and Norton\'s Theorems',
                    'AC Circuit Analysis',
                    'Power Factor and Resonance'
                ],
                'Signals and Systems': [
                    'Signal Classification',
                    'System Properties',
                    'Convolution',
                    'Laplace Transform',
                    'Fourier Series'
                ]
            },
            2: {
                'Electromagnetics': [
                    'Electrostatic Fields',
                    'Magnetic Fields',
                    'Maxwell\'s Equations',
                    'Wave Propagation',
                    'Poynting Vector'
                ],
                'Analog Electronics': [
                    'Diodes and Rectifiers',
                    'BJT Amplifiers',
                    'FET Amplifiers',
                    'Frequency Response',
                    'Feedback Amplifiers'
                ]
            }
        },
        'MECH': {
            1: {
                'Engineering Mechanics': [
                    'Free Body Diagrams',
                    'Equilibrium Conditions',
                    'Friction',
                    'Centroid and Moment of Inertia',
                    'Virtual Work'
                ],
                'Material Science': [
                    'Crystal Structure',
                    'Mechanical Properties',
                    'Phase Diagrams',
                    'Heat Treatment',
                    'Failure and Fracture'
                ]
            },
            2: {
                'Thermodynamics': [
                    'First Law of Thermodynamics',
                    'Second Law of Thermodynamics',
                    'Entropy and Exergy',
                    'Power Cycles',
                    'Refrigeration Cycles'
                ],
                'Fluid Mechanics': [
                    'Fluid Properties',
                    'Pressure Distribution',
                    'Fluid Kinematics',
                    'Fluid Dynamics',
                    'Boundary Layer'
                ]
            }
        }
    }
    
    @staticmethod
    def get_departments():
        """Get list of departments"""
        return list(SubjectLoader.SYLLABUS_DATA.keys())
    
    @staticmethod
    def get_semesters(department):
        """Get available semesters for a department"""
        return sorted(list(SubjectLoader.SYLLABUS_DATA.get(department, {}).keys()))
    
    @staticmethod
    def get_subjects(department, semester):
        """Get subjects for a department and semester"""
        return list(SubjectLoader.SYLLABUS_DATA.get(department, {}).get(semester, {}).keys())
    
    @staticmethod
    def get_topics(department, semester, subject):
        """Get topics for a subject"""
        return SubjectLoader.SYLLABUS_DATA.get(department, {}).get(semester, {}).get(subject, [])
    
    @staticmethod
    def load_topics_to_db():
        """Load all topics into database"""
        for department, semesters in SubjectLoader.SYLLABUS_DATA.items():
            for semester, subjects in semesters.items():
                for subject, topics in subjects.items():
                    for topic_name in topics:
                        existing = Topic.query.filter_by(
                            subject=subject,
                            topic_name=topic_name
                        ).first()
                        
                        if not existing:
                            topic = Topic(subject=subject, topic_name=topic_name)
                            db.session.add(topic)
        
        db.session.commit()
