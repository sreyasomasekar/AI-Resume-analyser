from flask import Flask, render_template, request, redirect, url_for, session
import pymysql
import bcrypt
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'resumeanalyser123'

# MySQL Connection
def get_db():
    db = pymysql.connect(
        host='127.0.0.1',
        user='root',
        password='root123',
        database='resume_analyser'
    )
    return db

# -------- HOME --------
@app.route('/')
def home():
    return render_template('index.html')

# -------- REGISTER --------
@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    email    = request.form['email']
    password = request.form['password']

    hashed = bcrypt.hashpw(
        password.encode('utf-8'),
        bcrypt.gensalt()).decode('utf-8')

    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            'INSERT INTO users (username, email, password) VALUES (%s, %s, %s)',
            (username, email, hashed))
        db.commit()
        return render_template('index.html',
        reg_success='Registered! Please login.')
    except Exception as e:
        print(e)
        return render_template('index.html',
        reg_error='Username or Email already exists!')
    finally:
        db.close()

# -------- LOGIN --------
@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        'SELECT * FROM users WHERE username=%s', (username,))
    user = cursor.fetchone()
    db.close()

    if user and bcrypt.checkpw(
        password.encode('utf-8'),
        user[3].encode('utf-8')):
        session['user'] = username
        return redirect(url_for('dashboard'))

    return render_template('index.html',
    login_error='Invalid username or password!')

# -------- DASHBOARD --------
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('home'))

    db = get_db()
    cursor = db.cursor()

    # Get user id
    cursor.execute(
        'SELECT id FROM users WHERE username=%s',
        (session['user'],))
    user = cursor.fetchone()
    user_id = user[0]

    # Total resumes (analyses)
    cursor.execute(
        'SELECT COUNT(*) FROM analyses WHERE user_id=%s',
        (user_id,))
    total_resumes = cursor.fetchone()[0]

    # Average score
    cursor.execute(
        'SELECT AVG(score) FROM analyses WHERE user_id=%s',
        (user_id,))
    avg_score = cursor.fetchone()[0]
    avg_score = round(avg_score) if avg_score else 0

    # Skills matched (latest resume score)
    cursor.execute(
        '''SELECT score FROM analyses WHERE user_id=%s
        ORDER BY uploaded_at DESC LIMIT 1''',
        (user_id,))
    latest = cursor.fetchone()
    skills_matched = latest[0] if latest else 0

    db.close()

    return render_template('dashboard.html',
        username=session['user'],
        total_resumes=total_resumes,
        avg_score=avg_score,
        skills_matched=skills_matched)

# -------- UPLOAD --------
@app.route('/upload')
def upload():
    if 'user' not in session:
        return redirect(url_for('home'))
    return render_template('upload.html',
    username=session['user'])

# Allowed files
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() \
        in ALLOWED_EXTENSIONS

# -------- ANALYSE RESUME --------
@app.route('/analyse', methods=['POST'])
def analyse():
    if 'user' not in session:
        return redirect(url_for('home'))

    # Get job role
    job_role = request.form['jobRole']

    # Get uploaded file
    file = request.files['fileInput']

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(
            app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Extract text from resume
        text = extract_text(filepath, filename)

        # Analyse resume
        result = analyse_resume(text, job_role)

        # Save to database
        db = get_db()
        cursor = db.cursor()
        
        # Get actual logged-in user id
        cursor.execute('SELECT id FROM users WHERE username=%s', (session['user'],))
        user_row = cursor.fetchone()
        user_id = user_row[0] if user_row else 1

        cursor.execute(
            '''INSERT INTO analyses
            (user_id, filename, job_role, score)
            VALUES (%s, %s, %s, %s)''',
            (user_id, filename, job_role, result['score']))
        db.commit()
        db.close()

        # Store result in session
        session['result'] = result
        session['job_role'] = job_role

        return redirect(url_for('result'))

    return redirect(url_for('upload'))

# -------- EXTRACT TEXT --------
def extract_text(filepath, filename):
    text = ""
    ext = filename.rsplit('.', 1)[1].lower()

    if ext == 'pdf':
        import fitz
        doc = fitz.open(filepath)
        for page in doc:
            text += page.get_text()

    elif ext in ['doc', 'docx']:
        from docx import Document
        doc = Document(filepath)
        for para in doc.paragraphs:
            text += para.text + "\n"

    return text.lower()

# -------- ANALYSE RESUME --------
def analyse_resume(text, job_role):
    # Skills database for different job roles
    skills_db = {
    # IT FIELD
    'python developer': ['python','flask','django','mysql','rest api','git','docker','aws','html','css'],
    'java developer': ['java','spring boot','hibernate','mysql','maven','git','rest api','microservices','junit','docker'],
    'web developer': ['html','css','javascript','react','nodejs','mysql','git','bootstrap','php','mongodb'],
    'full stack developer': ['html','css','javascript','python','flask','mysql','react','nodejs','git','rest api'],
    'android developer': ['java','kotlin','android','xml','firebase','git','rest api','sqlite','retrofit','mvvm'],
    'data analyst': ['python','sql','excel','tableau','power bi','statistics','pandas','numpy','matplotlib','machine learning'],
    'machine learning engineer': ['python','tensorflow','keras','scikit-learn','pandas','numpy','deep learning','nlp','opencv','git'],
    'devops engineer': ['docker','kubernetes','jenkins','aws','git','linux','terraform','ansible','ci cd','python'],
    'cloud engineer': ['aws','azure','gcp','docker','kubernetes','terraform','linux','python','networking','ci cd'],
    'cybersecurity analyst': ['networking','linux','python','ethical hacking','firewalls','penetration testing','cryptography','siem','nmap','wireshark'],
    'database administrator': ['mysql','postgresql','oracle','mongodb','redis','sql','backup','performance tuning','replication','indexing'],
    'ui ux designer': ['figma','adobe xd','photoshop','illustrator','wireframing','prototyping','html','css','user research','sketch'],
    'network engineer': ['cisco','networking','tcp ip','routing','switching','firewall','vpn','linux','network security','troubleshooting'],

    # MEDICAL FIELD
    'doctor': ['mbbs','patient care','diagnosis','clinical skills','medical ethics','pharmacology','anatomy','surgery','communication','ehr'],
    'nurse': ['patient care','medical terminology','first aid','communication','teamwork','iv administration','ehr','critical thinking','medication','documentation'],
    'pharmacist': ['pharmacology','drug dispensing','patient counseling','drug interactions','inventory','prescription review','communication','ms office','clinical pharmacy','documentation'],
    'medical lab technician': ['blood analysis','microscopy','lab equipment','quality control','specimen collection','hematology','microbiology','biochemistry','documentation','safety protocols'],
    'physiotherapist': ['anatomy','exercise therapy','patient assessment','rehabilitation','manual therapy','communication','documentation','medical terminology','teamwork','patient care'],
    'dentist': ['dental surgery','patient care','oral health','x-ray','dental instruments','communication','sterilization','dental materials','clinical skills','documentation'],
    'radiologist': ['x-ray','mri','ct scan','ultrasound','radiology','medical imaging','diagnosis','reporting','patient care','medical terminology'],

    # FINANCE FIELD
    'accountant': ['tally','excel','gst','taxation','accounting','balance sheet','audit','tds','financial reporting','ms office'],
    'ca': ['chartered accountancy','taxation','audit','financial reporting','tally','ms office','gst','income tax','company law','ifrs'],
    'cma': ['cost accounting','management accounting','financial analysis','budgeting','taxation','audit','excel','tally','ifrs','reporting'],
    'financial analyst': ['excel','financial modeling','valuation','bloomberg','sql','python','accounting','reporting','ms office','communication'],
    'banking': ['banking operations','ms office','communication','customer service','financial products','loans','excel','cash handling','compliance','risk management'],
    'investment banker': ['financial modeling','valuation','excel','powerpoint','mergers acquisitions','capital markets','accounting','bloomberg','communication','due diligence'],

    # ENGINEERING FIELD
    'civil engineer': ['autocad','staad pro','ms project','surveying','structural analysis','construction management','revit','estimation','soil testing','drafting'],
    'mechanical engineer': ['autocad','solidworks','matlab','thermodynamics','manufacturing','cad cam','ansys','ms office','project management','quality control'],
    'electrical engineer': ['circuit design','autocad','matlab','plc','power systems','electrical drawing','troubleshooting','ms office','project management','safety'],
    'aircraft maintenance engineer': ['aircraft maintenance','avionics','troubleshooting','technical documentation','safety protocols','regulatory compliance','hydraulics','electrical systems','inspection','dgca'],
    'chemical engineer': ['process design','autocad','matlab','safety protocols','quality control','thermodynamics','chemical processes','ms office','project management','documentation'],

    # BUSINESS FIELD
    'business analyst': ['excel','sql','power bi','tableau','requirements gathering','uml','jira','agile','communication','documentation'],
    'project manager': ['project management','agile','scrum','ms project','communication','risk management','budgeting','jira','leadership','stakeholder management'],
    'marketing': ['seo','social media','google analytics','content writing','email marketing','photoshop','ms office','communication','crm','advertising'],
    'hr manager': ['recruitment','payroll','communication','ms office','employee relations','performance management','training','hrms','compliance','onboarding'],
    'sales manager': ['sales','crm','communication','negotiation','ms office','target achievement','customer relationship','presentation','leadership','market analysis'],

    # EDUCATION FIELD
    'teacher': ['communication','lesson planning','ms office','classroom management','curriculum development','assessment','e-learning','patience','subject knowledge','reporting'],
    'professor': ['research','subject expertise','communication','ms office','curriculum development','publication','mentoring','critical thinking','assessment','documentation'],

    # LEGAL FIELD
    'lawyer': ['legal research','communication','drafting','litigation','contract law','ms office','critical thinking','negotiation','legal documentation','court procedures'],
    'legal advisor': ['legal research','contract drafting','compliance','communication','ms office','corporate law','negotiation','documentation','critical thinking','advisory'],

    # AVIATION FIELD
    'pilot': ['flight operations','navigation','aircraft systems','communication','meteorology','safety protocols','crew resource management','instrument rating','regulatory compliance','decision making'],
    'air traffic controller': ['communication','radar operations','navigation','safety protocols','decision making','teamwork','stress management','aviation regulations','ms office','reporting'],
}


    # Find matching skills list
    matched_list = skills_db.get('python developer')
    for key in skills_db:
        if key in job_role.lower():
            matched_list = skills_db[key]
            break

    # Check matched and missing skills
    matched = []
    missing = []
    for skill in matched_list:
        if skill in text:
            matched.append(skill)
        else:
            missing.append(skill)

    # Calculate score
    score = int((len(matched) / len(matched_list)) * 100)

    # Generate suggestions
    suggestions = []
    for skill in missing[:4]:
        suggestions.append(
            f'Learn {skill.title()} to improve your profile')

    if score < 50:
        suggestions.append(
            'Add more relevant projects to your resume')
    if score >= 70:
        suggestions.append(
            'Your resume is strong! Add GitHub profile link')

    return {
        'score': score,
        'matched': matched,
        'missing': missing,
        'suggestions': suggestions,
        'job_role': job_role
    }

# -------- RESULT --------
@app.route('/result')
def result():
    if 'user' not in session:
        return redirect(url_for('home'))
    return render_template('result.html',
    username=session['user'])

# -------- FORGOT / RESET PASSWORD --------
@app.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json() or {}
    username = data.get('username')
    new_password = data.get('password')

    if not username or not new_password:
        return {'success': False, 'message': 'Please fill all fields!'}, 400

    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute('SELECT id FROM users WHERE username=%s', (username,))
        user = cursor.fetchone()
        if not user:
            return {'success': False, 'message': 'Username not found!'}, 404

        hashed = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute('UPDATE users SET password=%s WHERE id=%s', (hashed, user[0]))
        db.commit()
        return {'success': True, 'message': 'Password reset successfully! You can login now.'}
    except Exception as e:
        print(e)
        return {'success': False, 'message': str(e)}, 500
    finally:
        db.close()

# -------- ADMIN --------
@app.route('/admin-login', methods=['POST'])
def admin_login():
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')
    if username == 'admin' and password == 'admin123':
        session['user'] = 'admin'
        return {'success': True}
    return {'success': False, 'message': 'Invalid credentials'}, 401

@app.route('/admin')
def admin():
    if session.get('user') != 'admin':
        return redirect(url_for('home'))  # redirects if not admin

    db = get_db()
    cursor = db.cursor()

    # Get users list with their total resumes count
    cursor.execute('''
        SELECT u.id, u.username, u.email, u.created_at, COUNT(a.id) AS total_resumes
        FROM users u
        LEFT JOIN analyses a ON u.id = a.user_id
        GROUP BY u.id
    ''')
    users = cursor.fetchall()

    # Get resumes (analyses) with username join
    cursor.execute('''
        SELECT a.id, u.username, a.job_role, a.score, a.uploaded_at
        FROM analyses a
        JOIN users u ON a.user_id = u.id
        ORDER BY a.uploaded_at DESC
    ''')
    resumes = cursor.fetchall()

    # Overall stats
    cursor.execute('SELECT COUNT(*) FROM users')
    total_users = cursor.fetchone()[0]

    cursor.execute('SELECT COUNT(*) FROM analyses')
    total_resumes = cursor.fetchone()[0]

    cursor.execute('SELECT AVG(score) FROM analyses')
    avg_score_val = cursor.fetchone()[0]
    avg_score = round(avg_score_val) if avg_score_val is not None else 0

    # Analysed today
    import datetime
    today = datetime.date.today()
    cursor.execute('SELECT COUNT(*) FROM analyses WHERE DATE(uploaded_at) = %s', (today,))
    analysed_today = cursor.fetchone()[0]

    # Most Applied Role
    cursor.execute('''
        SELECT job_role, COUNT(*) as cnt 
        FROM analyses 
        GROUP BY job_role 
        ORDER BY cnt DESC 
        LIMIT 1
    ''')
    most_applied_res = cursor.fetchone()
    most_applied = most_applied_res[0].title() if most_applied_res else "None"

    # Highest Score
    cursor.execute('SELECT MAX(score) FROM analyses')
    max_score_res = cursor.fetchone()
    max_score = max_score_res[0] if max_score_res and max_score_res[0] is not None else 0

    # Lowest Score
    cursor.execute('SELECT MIN(score) FROM analyses')
    min_score_res = cursor.fetchone()
    min_score = min_score_res[0] if min_score_res and min_score_res[0] is not None else 0

    db.close()

    return render_template('admin.html',
        users=users,
        resumes=resumes,
        total_users=total_users,
        total_resumes=total_resumes,
        analysed_today=analysed_today,
        avg_score=avg_score,
        most_applied=most_applied,
        max_score=max_score,
        min_score=min_score)

@app.route('/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if session.get('user') != 'admin':
        return {'success': False, 'message': 'Unauthorized'}, 403
    db = get_db()
    cursor = db.cursor()
    try:
        # Delete user's analysis logs first to preserve referential integrity
        cursor.execute('DELETE FROM analyses WHERE user_id=%s', (user_id,))
        cursor.execute('DELETE FROM users WHERE id=%s', (user_id,))
        db.commit()
        return {'success': True}
    except Exception as e:
        print(e)
        return {'success': False, 'message': str(e)}, 500
    finally:
        db.close()

@app.route('/delete_analysis/<int:analysis_id>', methods=['POST'])
def delete_analysis(analysis_id):
    if session.get('user') != 'admin':
        return {'success': False, 'message': 'Unauthorized'}, 403
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute('DELETE FROM analyses WHERE id=%s', (analysis_id,))
        db.commit()
        return {'success': True}
    except Exception as e:
        print(e)
        return {'success': False, 'message': str(e)}, 500
    finally:
        db.close()

    
# -------- LOGOUT --------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))

# -------- DOWNLOAD REPORT PDF --------
@app.route('/download_report')
def download_report():
    if 'user' not in session:
        return redirect(url_for('home'))

    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib import colors
    import io

    result = session.get('result', {})
    job_role = session.get('job_role', 'Unknown')

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Title
    c.setFillColor(colors.HexColor('#7494ec'))
    c.rect(0, height-80, width, 80, fill=True, stroke=False)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(50, height-50, "AI Resume Analyser - Report")

    # Content
    c.setFillColor(colors.black)
    y = height - 120

    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, f"Name: {session['user']}")
    y -= 30
    c.drawString(50, y, f"Job Role: {job_role}")
    y -= 30
    c.setFillColor(colors.HexColor('#7494ec'))
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, y, f"Score: {result.get('score', 0)}%")
    y -= 40

    # Matched Skills
    c.setFillColor(colors.HexColor('#27AE60'))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Matched Skills:")
    y -= 25
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 12)
    matched = result.get('matched', [])
    c.drawString(50, y, ', '.join(matched) if matched else 'None')
    y -= 40

    # Missing Skills
    c.setFillColor(colors.HexColor('#E74C3C'))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "Missing Skills:")
    y -= 25
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 12)
    missing = result.get('missing', [])
    c.drawString(50, y, ', '.join(missing) if missing else 'None')
    y -= 40

    # Suggestions
    c.setFillColor(colors.HexColor('#7494ec'))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, "AI Suggestions:")
    y -= 25
    c.setFillColor(colors.black)
    c.setFont("Helvetica", 11)
    for sug in result.get('suggestions', []):
        c.drawString(50, y, f"• {sug}")
        y -= 22

    c.save()
    buffer.seek(0)

    from flask import send_file
    return send_file(
        buffer,
        as_attachment=True,
        download_name='resume_report.pdf',
        mimetype='application/pdf'
    )
   # -------- PROFILE --------
@app.route('/profile')
def profile():
    if 'user' not in session:
        return redirect(url_for('home'))

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        'SELECT * FROM users WHERE username=%s',
        (session['user'],))
    user = cursor.fetchone()

    cursor.execute(
        'SELECT COUNT(*) FROM resumes WHERE user_id=%s',
        (user[0],))
    total = cursor.fetchone()[0]
    db.close()

    return render_template('profile.html',
        username=user[1],
        email=user[2],
        created_at=str(user[4]) if user[4] else 'N/A',
        total_resumes=total)

# -------- ABOUT --------
@app.route('/about')
def about():
    is_logged_in = 'user' in session
    username = session.get('user') if is_logged_in else None
    return render_template('about.html', is_logged_in=is_logged_in, username=username)

if __name__ == "__main__":
    app.run(debug=True)