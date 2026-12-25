import csv, io, os, uuid, json
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, send_file, current_app
from werkzeug.utils import secure_filename
from app import db
from app.models import User, Analysis, AssessmentAttempt, RoadmapTask
from app.analyzer import analyze_resume, read_resume, ROLE_SKILLS
from app.assessment_data import QUESTION_BANK

main = Blueprint("main", __name__)

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "warning"); return redirect(url_for("main.login"))
        return view(*args, **kwargs)
    return wrapped

def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if session.get("role") not in roles:
                flash("You do not have permission to access that page.", "danger"); return redirect(url_for("main.dashboard"))
            return view(*args, **kwargs)
        return wrapped
    return decorator

def current_user(): return db.session.get(User, session.get("user_id"))

def ensure_roadmap(user, analysis):
    if RoadmapTask.query.filter_by(user_id=user.id).count(): return
    missing = [x.strip() for x in (analysis.missing_skills or "").split(",") if x.strip()]
    if not missing: missing = ["Advanced practice", "Portfolio project", "Mock interview"]
    for i, skill in enumerate(missing):
        desc = f"Learn {skill} fundamentals, complete a practical exercise and save evidence in your portfolio."
        db.session.add(RoadmapTask(user_id=user.id, skill=skill, description=desc, week=f"Week {i+1}"))
    db.session.commit()

@main.route("/")
def index():
    if session.get("user_id"): return redirect(url_for("main.dashboard"))
    return render_template("index.html")

@main.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name=request.form.get("name","").strip(); email=request.form.get("email","").strip().lower(); password=request.form.get("password",""); department=request.form.get("department","Computer Applications").strip()
        if not name or not email or len(password)<8:
            flash("Enter your name, email and a password of at least 8 characters.","danger"); return render_template("register.html")
        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.","danger"); return render_template("register.html")
        user=User(name=name,email=email,role="student",department=department); user.set_password(password); db.session.add(user); db.session.commit()
        flash("Registration successful. Please log in.","success"); return redirect(url_for("main.login"))
    return render_template("register.html")

@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method=="POST":
        user=User.query.filter_by(email=request.form.get("email"," ").strip().lower()).first()
        if user and user.check_password(request.form.get("password","")):
            session.clear(); session["user_id"]=user.id; session["role"]=user.role; session["name"]=user.name
            return redirect(url_for("main.dashboard"))
        flash("Invalid email or password.","danger")
    return render_template("login.html")

@main.route("/logout")
def logout(): session.clear(); flash("You have been logged out.","info"); return redirect(url_for("main.index"))

@main.route("/dashboard")
@login_required
def dashboard():
    user=current_user()
    if user.role=="student":
        analyses=Analysis.query.filter_by(user_id=user.id).order_by(Analysis.created_at.desc()).all(); latest=analyses[0] if analyses else None
        attempts=AssessmentAttempt.query.filter_by(user_id=user.id).order_by(AssessmentAttempt.created_at.desc()).all()
        tasks=RoadmapTask.query.filter_by(user_id=user.id).all()
        return render_template("student_dashboard.html",user=user,analyses=analyses,latest=latest,roles=list(ROLE_SKILLS),attempts=attempts,tasks=tasks)
    students=User.query.filter_by(role="student").all(); analyses=Analysis.query.order_by(Analysis.created_at.desc()).all()
    avg=round(sum(a.score for a in analyses)/len(analyses)) if analyses else 0
    attempts=AssessmentAttempt.query.order_by(AssessmentAttempt.created_at.desc()).all()
    return render_template("faculty_dashboard.html" if user.role=="faculty" else "placement_dashboard.html",user=user,students=students,analyses=analyses,avg=avg,attempts=attempts)

@main.route("/analyze",methods=["POST"])
@login_required
@role_required("student")
def analyze():
    user=current_user(); file=request.files.get("resume"); target_role=request.form.get("target_role","Data Analyst")
    if target_role not in ROLE_SKILLS: flash("Choose a valid target role.","danger"); return redirect(url_for("main.dashboard"))
    if not file or not file.filename: flash("Choose a resume file first.","danger"); return redirect(url_for("main.dashboard"))
    ext=file.filename.rsplit(".",1)[-1].lower() if "." in file.filename else ""
    if ext not in current_app.config["ALLOWED_EXTENSIONS"]: flash("Upload a PDF, DOCX or TXT file only.","danger"); return redirect(url_for("main.dashboard"))
    safe=secure_filename(file.filename); stored=f"{user.id}_{uuid.uuid4().hex}_{safe}"; path=os.path.join(current_app.config["UPLOAD_FOLDER"],stored); file.save(path)
    try:
        result=analyze_resume(read_resume(path),target_role)
        record=Analysis(user_id=user.id,target_role=target_role,filename=safe,extracted_skills=", ".join(result["found"]),matched_skills=", ".join(result["matched"]),missing_skills=", ".join(result["missing"]),score=result["score"])
        db.session.add(record); db.session.commit(); ensure_roadmap(user,record)
        return redirect(url_for("main.result",analysis_id=record.id))
    except Exception as exc:
        if os.path.exists(path): os.remove(path)
        flash(f"Could not read this resume. Please use a text-based PDF, DOCX or TXT file. Details: {exc}","danger"); return redirect(url_for("main.dashboard"))

@main.route("/result/<int:analysis_id>")
@login_required
def result(analysis_id):
    record=Analysis.query.get_or_404(analysis_id)
    if session.get("role")=="student" and record.user_id!=session["user_id"]: flash("You cannot view another student's report.","danger"); return redirect(url_for("main.dashboard"))
    required=ROLE_SKILLS.get(record.target_role,[]); matched=[x.strip() for x in record.matched_skills.split(",") if x.strip()]; missing=[x.strip() for x in record.missing_skills.split(",") if x.strip()]; found=[x.strip() for x in record.extracted_skills.split(",") if x.strip()]
    return render_template("result.html",record=record,required=required,matched=matched,missing=missing,found=found)

@main.route("/recommendations")
@login_required
@role_required("student")
def recommendations():
    user=current_user(); latest=Analysis.query.filter_by(user_id=user.id).order_by(Analysis.created_at.desc()).first()
    skills=[]
    if latest: skills=[x.strip().lower() for x in latest.extracted_skills.split(",") if x.strip()]
    ranking=[]
    for role,required in ROLE_SKILLS.items():
        hits=[s for s in required if s.lower() in skills]; score=round(100*len(hits)/len(required))
        ranking.append({"role":role,"score":score,"matched":hits,"missing":[s for s in required if s not in hits]})
    ranking.sort(key=lambda x:x["score"],reverse=True)
    return render_template("recommendations.html",ranking=ranking,latest=latest)

@main.route("/assessment",methods=["GET","POST"])
@login_required
@role_required("student")
def assessment():
    categories=list(QUESTION_BANK)
    category=request.values.get("category","Python")
    if category not in QUESTION_BANK: category="Python"
    questions=QUESTION_BANK[category]
    if request.method=="POST":
        correct=0; answers={}
        for i,q in enumerate(questions):
            val=request.form.get(f"q{i}"); answers[str(i)]=val
            if val is not None and val.isdigit() and int(val)==q["answer"]: correct+=1
        attempt=AssessmentAttempt(user_id=session["user_id"],category=category,score=correct,total=len(questions),answers_json=json.dumps(answers))
        db.session.add(attempt); db.session.commit()
        return redirect(url_for("main.assessment_result",attempt_id=attempt.id))
    return render_template("assessment.html",categories=categories,category=category,questions=questions)

@main.route("/assessment/result/<int:attempt_id>")
@login_required
@role_required("student")
def assessment_result(attempt_id):
    attempt=AssessmentAttempt.query.get_or_404(attempt_id)
    if attempt.user_id!=session["user_id"]: flash("This assessment belongs to another student.","danger"); return redirect(url_for("main.dashboard"))
    answers=json.loads(attempt.answers_json or "{}")
    return render_template("assessment_result.html",attempt=attempt,questions=QUESTION_BANK.get(attempt.category,[]),answers=answers)

@main.route("/roadmap")
@login_required
@role_required("student")
def roadmap():
    user=current_user(); latest=Analysis.query.filter_by(user_id=user.id).order_by(Analysis.created_at.desc()).first()
    tasks=RoadmapTask.query.filter_by(user_id=user.id).order_by(RoadmapTask.id).all()
    if latest and not tasks: ensure_roadmap(user,latest); tasks=RoadmapTask.query.filter_by(user_id=user.id).order_by(RoadmapTask.id).all()
    done=sum(1 for t in tasks if t.completed); progress=round(100*done/len(tasks)) if tasks else 0
    return render_template("roadmap.html",tasks=tasks,progress=progress,latest=latest)

@main.route("/roadmap/toggle/<int:task_id>",methods=["POST"])
@login_required
@role_required("student")
def toggle_task(task_id):
    task=RoadmapTask.query.get_or_404(task_id)
    if task.user_id!=session["user_id"]: flash("You cannot change another student's roadmap.","danger")
    else: task.completed=not task.completed; db.session.commit(); flash("Roadmap progress updated.","success")
    return redirect(url_for("main.roadmap"))

@main.route("/export")
@login_required
@role_required("faculty","placement")
def export():
    analyses=Analysis.query.order_by(Analysis.created_at.desc()).all(); output=io.StringIO(); writer=csv.writer(output)
    writer.writerow(["Student","Email","Department","Target Role","Readiness Score","Matched Skills","Missing Skills","Date"])
    for a in analyses: writer.writerow([a.student.name,a.student.email,a.student.department,a.target_role,a.score,a.matched_skills,a.missing_skills,a.created_at.strftime("%Y-%m-%d %H:%M")])
    mem=io.BytesIO(output.getvalue().encode("utf-8-sig")); mem.seek(0)
    return send_file(mem,mimetype="text/csv",as_attachment=True,download_name="careersync_readiness_report.csv")

@main.errorhandler(413)
def too_large(error): flash("File is too large. Maximum upload size is 5 MB.","danger"); return redirect(url_for("main.dashboard"))
