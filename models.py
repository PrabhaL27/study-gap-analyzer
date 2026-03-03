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

    @staticmethod
    def generate_quiz(all_topics, num_questions=5):
        """Generate a small, varied quiz based on the list of topics."""
        import random
        if not all_topics:
            return []

        templates = [
            "Briefly describe {}.",
            "What are the main components of {}?",
            "Explain the significance of {} in this subject.",
            "How does {} relate to other topics?",
            "List key formulas or principles associated with {}.",
            "Why is {} important for exams?",
            "Give an example where {} would be used."
        ]

        questions = []
        sampled = random.sample(all_topics, min(num_questions, len(all_topics)))
        for topic in sampled:
            tmpl = random.choice(templates)
            questions.append(tmpl.format(topic['name']))
        return questions


class SubjectLoader:
    """Load subject and syllabus data"""
    
    SYLLABUS_DATA = {
        'CSE': {
            1: {
                'Programming Fundamentals': [
                    'Variables and Data Types', 'Control Structures', 'Functions and Modular Programming',
                    'Arrays and Strings', 'Debugging Techniques', 'File Handling', 'Object-Oriented Basics'
                ],
                'Mathematics I': [
                    'Differential Calculus', 'Integral Calculus', 'Linear Algebra Basics', 'Vector Spaces',
                    'Applications of Calculus', 'Series and Sequences', 'Limits and Continuity'
                ],
                'Digital Logic': [
                    'Number Systems', 'Boolean Algebra', 'Logic Gates', 'Simplification Techniques',
                    'Combinational Circuits', 'Sequential Circuits', 'Minimization'
                ]
            },
            2: {
                'Data Structures': [
                    'Linked Lists', 'Stacks and Queues', 'Trees and Binary Search Trees',
                    'Graph Representations', 'Sorting and Searching Algorithms', 'Hashing', 'Heaps'
                ],
                'Discrete Mathematics': [
                    'Set Theory', 'Logic and Propositions', 'Combinatorics', 'Graph Theory Basics',
                    'Relations and Functions', 'Boolean Algebra', 'Counting Principles'
                ],
                'Computer Organization': [
                    'CPU Architecture', 'Memory Hierarchy', 'I/O Systems', 'Instruction Sets',
                    'Pipelining', 'Cache Design', 'Assembly Language'
                ]
            },
            3: {
                'Database Management': [
                    'Database Concepts', 'Relational Model', 'SQL Basics', 'Query Processing',
                    'Normalization', 'Transactions', 'Indexing'
                ],
                'Operating Systems': [
                    'Process Management', 'Memory Management', 'File Systems', 'Synchronization',
                    'Deadlock Handling', 'Scheduling Algorithms', 'Disk Management'
                ],
                'Computer Networks': [
                    'OSI Model', 'TCP/IP', 'Routing and Switching', 'Network Protocols',
                    'Wireless Networks', 'Network Devices', 'Network Security Basics'
                ]
            },
            4: {
                'Web Development': [
                    'HTML and CSS', 'JavaScript Basics', 'Frontend Frameworks', 'Backend Development',
                    'REST APIs', 'Web Security', 'Performance Optimization'
                ],
                'Software Engineering': [
                    'SDLC Models', 'Requirements Analysis', 'Design Patterns', 'Testing Strategies',
                    'Version Control', 'Project Management', 'Quality Assurance'
                ],
                'Mobile Computing': [
                    'Android Development', 'iOS Development', 'Responsive Design',
                    'App Deployment', 'Mobile Security', 'Cross-platform Tools', 'UX Principles'
                ]
            },
            5: {
                'Machine Learning': [
                    'Supervised Learning', 'Unsupervised Learning', 'Neural Networks', 'Deep Learning',
                    'Feature Engineering', 'Model Evaluation', 'Hyperparameter Tuning'
                ],
                'Artificial Intelligence': [
                    'Search Algorithms', 'Expert Systems', 'Natural Language Processing', 'Computer Vision',
                    'Knowledge Representation', 'Problem Solving', 'Game Theory'
                ],
                'Data Science Fundamentals': [
                    'Data Wrangling', 'Exploratory Analysis', 'Visualization Techniques',
                    'Statistical Methods', 'Big Data Tools', 'Ethics in Data'
                ]
            },
            6: {
                'Cloud Computing': [
                    'Cloud Architecture', 'AWS Services', 'Azure Services', 'Virtualization',
                    'Containerization', 'Microservices', 'Cloud Security'
                ],
                'Network Security': [
                    'Cryptography', 'Network Protocols', 'Firewalls', 'Intrusion Detection',
                    'Penetration Testing', 'Secure Coding', 'SSL/TLS'
                ],
                'Blockchain Basics': [
                    'Distributed Ledger', 'Cryptoeconomics', 'Smart Contracts',
                    'Ethereum', 'Consensus Algorithms', 'Use Cases', 'Security'
                ]
            },
            7: {
                'Emerging Technologies': [
                    'IoT', 'AR/VR', 'Quantum Computing', 'Edge Computing',
                    '5G Networks', 'Robotics', 'Ethical Hacking'
                ],
                'Entrepreneurship': [
                    'Startup Ecosystem', 'Pitching', 'Business Models',
                    'Funding Strategies', 'Lean Startup', 'Product-Market Fit', 'Growth Hacking'
                ]
            }
        },

        'ECE': {
            1: {
                'Circuit Analysis': [
                    'Ohm\'s Law and Kirchhoff\'s Laws', 'Node and Mesh Analysis', 'Thevenin\'s and Norton\'s Theorems',
                    'AC Circuit Analysis', 'Power Factor and Resonance', 'Transient Analysis', 'Two-Port Networks'
                ],
                'Signals and Systems': [
                    'Signal Classification', 'System Properties', 'Convolution', 'Laplace Transform',
                    'Fourier Series', 'Frequency Response', 'Stability Analysis'
                ]
            },
            2: {
                'Electromagnetics': [
                    'Electrostatic Fields', 'Magnetic Fields', 'Maxwell\'s Equations', 'Wave Propagation',
                    'Poynting Vector', 'Antenna Theory', 'Transmission Lines'
                ],
                'Analog Electronics': [
                    'Diodes and Rectifiers', 'BJT Amplifiers', 'FET Amplifiers', 'Frequency Response',
                    'Feedback Amplifiers', 'Oscillators', 'Power Amplifiers'
                ]
            },
            3: {
                'Digital Electronics': [
                    'Boolean Algebra', 'Logic Gates', 'Combinational Circuits', 'Sequential Circuits',
                    'Flip-Flops', 'Counters', 'Multiplexers and Decoders'
                ],
                'Microprocessors': [
                    '8085 Architecture', 'Assembly Language', 'Instruction Set', 'Memory Addressing',
                    'Interrupts', 'I/O Operations', 'Interfacing'
                ]
            },
            4: {
                'Communication Systems': [
                    'AM Modulation', 'FM Modulation', 'Digital Modulation', 'Channel Capacity',
                    'Noise Analysis', 'Source Coding', 'Error Correction'
                ],
                'Control Systems': [
                    'Time Domain Analysis', 'Frequency Domain Analysis', 'Stability', 'Compensators',
                    'State Space Methods', 'Digital Control', 'Feedback Systems'
                ]
            },
            5: {
                'Power Systems': [
                    'Power Generation', 'Transmission and Distribution', 'Load Flow', 'Fault Analysis',
                    'Protection Schemes', 'Stability Analysis', 'Power Electronics'
                ],
                'Signal Processing': [
                    'DFT and FFT', 'Digital Filters', 'IIR Filters', 'FIR Filters',
                    'Adaptive Filters', 'Multirate Processing', 'Wavelets'
                ],
                'VLSI Systems': [
                    'CMOS Logic', 'Layout Techniques', 'Fabrication',
                    'Testing Methodologies', 'Low-Power Design', 'On-Chip Interconnects', 'SoC'
                ]
            },
            6: {
                'Microwave Engineering': [
                    'Waveguide Theory', 'Microwave Networks', 'S-Parameters',
                    'Antenna Design', 'Radar Systems', 'RFICs', 'Microwave Measurements'
                ],
                'Optical Fiber Communication': [
                    'Fiber Types', 'Signal Attenuation', 'Dispersion',
                    'Optical Amplifiers', 'WDM Techniques', 'Photonic Devices', 'Fiber Sensors'
                ],
                'Embedded Systems': [
                    'Microcontroller Architectures', 'RTOS Concepts', 'Firmware Development',
                    'IoT Protocols', 'Hardware/Software Co-design', 'Low-Power Techniques', 'Sensor Integration'
                ]
            },
            7: {
                'Advanced Communication': [
                    '5G/6G Technologies', 'Massive MIMO', 'Millimeter Waves',
                    'Software Defined Radio', 'Cognitive Radio', 'Network Slicing', 'IoT Communication'
                ],
                'Robotics and Automation': [
                    'Kinematics', 'Dynamics', 'Control Algorithms',
                    'Sensors and Actuators', 'Path Planning', 'Machine Vision', 'Industrial Automation'
                ]
            }
        },
        'IT': {
            1: {
                'Fundamentals of IT': [
                    'Introduction to Computers', 'Operating Systems Basics', 'File Management',
                    'Software Installation', 'Basic Networking', 'Cyber Hygiene'
                ],
                'Mathematics for Computing': [
                    'Discrete Mathematics', 'Logic', 'Sets and Relations',
                    'Functions', 'Graphs', 'Probability Basics'
                ]
            },
            2: {
                'Web Technologies': [
                    'HTML/CSS', 'JavaScript', 'Responsive Design',
                    'Web Standards', 'Client-Server Model', 'APIs'
                ],
                'Database Principles': [
                    'Relational Model', 'SQL Queries', 'Normalization',
                    'ER Diagrams', 'Transactions', 'NoSQL Overview'
                ]
            },
            3: {
                'Object-Oriented Programming': [
                    'Classes and Objects', 'Inheritance', 'Polymorphism',
                    'Encapsulation', 'UML Basics', 'Design Patterns'
                ],
                'System Analysis and Design': [
                    'Requirement Gathering', 'Use Cases', 'Data Flow Diagrams',
                    'Prototyping', 'Feasibility Study', 'Documentation'
                ]
            },
            4: {
                'Networking Fundamentals': [
                    'OSI Model', 'IP Addressing', 'Routing Protocols',
                    'Switching', 'Wireless Networks', 'Network Security Basics'
                ],
                'Software Engineering': [
                    'SDLC Models', 'Agile Methodologies', 'Testing',
                    'Version Control', 'Project Management', 'Quality Assurance'
                ]
            },
            5: {
                'Mobile App Development': [
                    'Android Basics', 'iOS Basics', 'Cross-platform',
                    'UI/UX Principles', 'App Deployment', 'App Security'
                ],
                'Cloud Computing': [
                    'Cloud Concepts', 'AWS Fundamentals', 'Azure Basics',
                    'Virtualization', 'Containers', 'Serverless'
                ]
            },
            6: {
                'Cyber Security': [
                    'Threat Analysis', 'Encryption', 'Network Security',
                    'Ethical Hacking', 'Security Policies', 'Forensics'
                ],
                'Data Analytics': [
                    'Data Mining', 'Visualization', 'Statistical Tools',
                    'Big Data Overview', 'Machine Learning Intro'
                ]
            }
        },


        'MECH': {
            1: {
                'Engineering Mechanics': [
                    'Free Body Diagrams', 'Equilibrium Conditions', 'Friction', 'Centroid and Moment of Inertia',
                    'Virtual Work', 'System of Forces', 'Kinematics', 'Kinetics'
                ],
                'Material Science': [
                    'Crystal Structure', 'Mechanical Properties', 'Phase Diagrams', 'Heat Treatment',
                    'Failure and Fracture', 'Metallurgy', 'Deformation Mechanisms'
                ]
            },
            2: {
                'Thermodynamics': [
                    'First Law of Thermodynamics', 'Second Law of Thermodynamics', 'Entropy and Exergy',
                    'Power Cycles', 'Refrigeration Cycles', 'Combined Cycles', 'Psychrometry'
                ],
                'Fluid Mechanics': [
                    'Fluid Properties', 'Pressure Distribution', 'Fluid Kinematics', 'Fluid Dynamics',
                    'Boundary Layer', 'Turbulence', 'Compressible Flow'
                ]
            },
            3: {
                'Heat Transfer': [
                    'Conduction', 'Convection', 'Radiation', 'Heat Exchangers', 'Fin Analysis',
                    'Transient Heat Conduction', 'Mass Transfer'
                ],
                'Manufacturing Processes': [
                    'Casting', 'Welding', 'Machining', 'Forming', 'Assembly', 'Quality Control',
                    'Production Planning'
                ]
            },
            4: {
                'Machine Design': [
                    'Stress and Strain', 'Failure Theories', 'Fatigue Analysis', 'Springs',
                    'Bearings', 'Gears', 'Belts and Chains'
                ],
                'Dynamics of Machines': [
                    'Kinematics of Mechanisms', 'Dynamics of Rigid Bodies', 'Vibrations', 'Balancing',
                    'Flywheels', 'Governors', 'Cams'
                ]
            },
            5: {
                'Mechanical Vibrations': [
                    'Free Vibrations', 'Forced Vibrations', 'Damping Effects', 'Multi-DOF Systems',
                    'Continuous Systems', 'Isolation', 'Measurement and Analysis'
                ],
                'Industrial Engineering': [
                    'Work Study', 'Production Planning', 'Scheduling', 'Inventory Management',
                    'Quality Management', 'Cost Analysis', 'Operations Research'
                ]
            }
        },
        'CIVIL': {
            1: {
                'Strength of Materials': [
                    'Stress and Strain', 'Torsion', 'Shear and Bending Moment', 'Deflection of Beams',
                    'Combined Stresses', 'Columns and Struts', 'Energy Methods'
                ],
                'Engineering Mechanics': [
                    'Statics', 'Dynamics', 'Friction', 'Center of Gravity', 'Moment of Inertia',
                    'Equilibrium', 'Virtual Work'
                ]
            },
            2: {
                'Structural Analysis': [
                    'Determinate Structures', 'Indeterminate Structures', 'Method of Joints',
                    'Method of Sections', 'Influence Lines', 'Matrix Methods', 'Finite Element Method'
                ],
                'Fluid Mechanics': [
                    'Properties of Fluids', 'Fluid Statics', 'Fluid Kinematics', 'Energy Equation',
                    'Momentum Equation', 'Pipe Flow', 'Open Channel Flow'
                ]
            },
            3: {
                'Concrete Technology': [
                    'Cement', 'Aggregates', 'Mix Design', 'Fresh Concrete', 'Hardened Concrete',
                    'Compressive Strength', 'Durability'
                ],
                'Geotechnical Engineering': [
                    'Soil Mechanics', 'Foundations', 'Earth Pressure', 'Slope Stability',
                    'Consolidation', 'Permeability', 'Bearing Capacity'
                ]
            },
            4: {
                'Transportation Engineering': [
                    'Highway Design', 'Pavement Design', 'Traffic Engineering', 'Railroad Engineering',
                    'Airport Engineering', 'Bridge Engineering', 'Mass Transit'
                ],
                'Water Resources Engineering': [
                    'Hydrology', 'Dam Design', 'Irrigation', 'Hydropower', 'Flood Control',
                    'Water Supply', 'Wastewater Management'
                ]
            }
        },
        'ELECTRICAL': {
            1: {
                'Electrical Circuits': [
                    'Basic Circuit Elements', 'Network Theorems', 'AC Circuits', 'Transient Analysis',
                    'Three-Phase Circuits', 'Power Analysis', 'Complex Networks'
                ],
                'Electrical Machines': [
                    'DC Machines', 'Transformers', 'Induction Motors', 'Synchronous Machines',
                    'Single-Phase Motors', 'Motor Starters', 'Protection Devices'
                ]
            },
            2: {
                'Power Systems': [
                    'Generation', 'Transmission', 'Distribution', 'Load Flow', 'Fault Analysis',
                    'Stability', 'System Protection', 'Economics'
                ],
                'Power Electronics': [
                    'Semiconductors', 'Rectifiers', 'Inverters', 'Choppers', 'Cycloconverters',
                    'Voltage Regulators', 'AC Drives', 'DC Drives'
                ]
            },
            3: {
                'Control Systems': [
                    'System Models', 'Time Domain Analysis', 'Stability Analysis', 'Root Locus',
                    'Frequency Domain', 'Compensators', 'State Space', 'Digital Control'
                ],
                'Electrical Installation': [
                    'Wiring', 'Earthing', 'Lighting', 'Power Distribution', 'Switchgear',
                    'Safety Equipment', 'Testing and Commissioning'
                ]
            }
        },
        'BIOMEDICAL': {
            1: {
                'Biomedical Signals': [
                    'ECG', 'EEG', 'EMG', 'Signal Processing', 'Filtering', 'Feature Extraction',
                    'Classification', 'Artifact Removal'
                ],
                'Medical Imaging': [
                    'X-ray', 'CT Scan', 'MRI', 'Ultrasound', 'PET', 'Image Reconstruction',
                    'Image Enhancement', 'Image Analysis'
                ]
            },
            2: {
                'Biomechanics': [
                    'Human Anatomy', 'Skeletal System', 'Muscular Systems', 'Joint Mechanics',
                    'Gait Analysis', 'Movement Analysis', 'Injury Mechanics'
                ],
                'Biomedical Instrumentation': [
                    'Sensors', 'Amplifiers', 'Transducers', 'Recording Devices', 'Telemetry',
                    'Patient Monitoring', 'Calibration'
                ]
            }
        },
        'PRODUCTION': {
            1: {
                'Manufacturing Processes': [
                    'Casting', 'Forming', 'Machining', 'Welding', 'Assembly', 'Finishing',
                    'Quality Control', 'Cost Analysis'
                ],
                'Production Management': [
                    'Planning', 'Scheduling', 'Inventory Control', 'Process Design',
                    'Layout Design', 'Material Handling', 'Optimization'
                ]
            },
            2: {
                'Industrial Engineering': [
                    'Work Study', 'Ergonomics', 'Quality Management', 'Maintenance Engineering',
                    'Supply Chain', 'Logistics', 'Lean Manufacturing', 'Six Sigma'
                ],
                'Operations Research': [
                    'Linear Programming', 'Networks', 'Queuing Theory', 'Simulation',
                    'Decision Analysis', 'Integer Programming', 'Dynamic Programming'
                ]
            }
        },
        'CHEMICAL': {
            1: {
                'Chemical Engineering': [
                    'Unit Operations', 'Fluid Flow', 'Heat Transfer', 'Mass Transfer',
                    'Chemical Reactions', 'Thermodynamics', 'Reactor Design'
                ],
                'Process Engineering': [
                    'Process Flows', 'Material Balances', 'Energy Balances', 'Separation Processes',
                    'Equipment Design', 'Control Systems', 'Optimization'
                ]
            },
            2: {
                'Chemical Technology': [
                    'Petroleum Refining', 'Petrochemicals', 'Polymers', 'Fertilizers',
                    'Water Treatment', 'Environmental Chemistry', 'Safety'
                ],
                'Plant Engineering': [
                    'Piping Design', 'Pressure Vessels', 'Pumps', 'Compressors', 'Turbines',
                    'Heat Exchangers', 'Reactors'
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
