from multiprocessing import context

from django.http import FileResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required

from .models import Interview, UserProfile, Job

# from ai_recruitment_platform.core_system import settings
from .models import CompanyProfile, UserProfile, Job, Resume, Application
import pdfplumber
from django.core.mail import send_mail
from django.contrib import messages
import re
# # from django.core.mail import send_mail
from django.conf import settings
import PyPDF2
import io
from django.db.models import Q
from .models import Interview
from django.utils import timezone
from datetime import timedelta


# --- 1. DASHBOARD & AUTHENTICATION ---
def home(request):
    jobs_count = Job.objects.count()
    # Ithe 'base.html' chya jagi 'home.html' kara
    return render(request, 'home.html', {'jobs_count': jobs_count})                    


def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Check kara ki username pahilech aahe ka?
        if User.objects.filter(username=username).exists():
            messages.error(request, "Ha username pahilech ghetla aahe. Dusra nivada.")
            return render(request, 'signup.html')
        
        # Jar nasel tar create kara
        user = User.objects.create_user(username=username, email=email, password=password)
        # ... pudhcha code ...
        
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect('home')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})
    return render(request, 'login.html')

def user_logout(request):
    auth_logout(request)
    return redirect('login')

# --- 2. RESUME UPLOAD & PARSING ---

def extract_text_from_pdf(pdf_path):
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    except Exception as e:
        print(f"Extraction Error: {e}")
    return text


@login_required(login_url='login')
def upload_resume(request):
    if request.method == 'POST' and request.FILES.get('resume'):
        resume_file = request.FILES['resume']
        
        # 1. Database madhe resume save kara
        resume_obj = Resume.objects.create(user=request.user, file=resume_file)
        
        # 2. PDF madhun text baher kadha
        text = extract_text_from_pdf(resume_obj.file.path)
        resume_obj.extracted_text = text
        resume_obj.save()
        
        
        return redirect('job_list') 
    
    return render(request, 'upload.html')

# --- 3. JOB MANAGEMENT ---

@login_required(login_url='login')
def post_job(request):
    if request.method == 'POST':
        skills = request.POST.get('skills')
        Job.objects.create(
            company=request.user,
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            skills=skills,
        )
        return render(request, 'post_job.html', {'success': True})
    return render(request, 'post_job.html')

def job_list(request):
    jobs = Job.objects.all().order_by('-created_at')
    return render(request, 'job_list.html', {'jobs': jobs})

# --- 4. AI MATCHING & APPLICATIONS ---

def calculate_match_score(resume_text, job_skills):
    if not resume_text or not job_skills:
        return 0.0
    
    required_skills = [s.strip().lower() for s in job_skills.split(',')]
    resume_text = resume_text.lower()
    
    matched_skills = [skill for skill in required_skills if skill in resume_text]
    
    if not required_skills:
        return 0.0
        
    score = (len(matched_skills) / len(required_skills)) * 100
    return round(score, 2)



@login_required(login_url='login')
def apply_now(request, job_id): 
    job = get_object_or_404(Job, id=job_id)
    resume_obj = Resume.objects.filter(user=request.user).last()
    
    if not resume_obj:
        messages.error(request, "Please upload your resume first!")
        return redirect('upload')

    extracted_text = ""
    try:
        # CORRECTION 1: 'resume_file' badlun fakt 'file' kara (Jar model madhe 'file' asel tar)
        with resume_obj.file.open('rb') as pdf_file: 
            reader = PyPDF2.PdfReader(pdf_file)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text.lower()
    except Exception as e:
        print(f"Error reading PDF: {e}") 
        # CORRECTION 2: 'extracted_text' model madhe naseal tar he line error deil
        # Jar model madhe field asel tarach he vapra, naitar empty string dya
        try:
            extracted_text = resume_obj.extracted_text.lower() if resume_obj.extracted_text else ""
        except AttributeError:
            extracted_text = ""

    # 2. SKILL EXTRACTION LOGIC
    # CORRECTION 3: 'required_skills' badlun 'skills' kara
    if job.skills:
        jd_skills_list = [s.strip().lower() for s in job.skills.split(',')]
    else:
        jd_skills_list = []
    
    jd_skills_set = set(jd_skills_list)
    
    # Resume madhle matches shodhne
    matched_skills = [skill for skill in jd_skills_list if skill in extracted_text]
    missing_skills = [skill for skill in jd_skills_list if skill not in matched_skills]

    # 3. SCORE CALCULATION
    if jd_skills_set:
        score = (len(matched_skills) / len(jd_skills_set)) * 100
    else:
        score = 0

    # 4. BASIC INFO EXTRACTION
    edu_match = re.search(r'(b\.tech|m\.tech|bca|mca|degree|be|graduate|diploma|bsc)', extracted_text)
    education = edu_match.group(0).upper() if edu_match else "Not Found"
    
    exp_match = re.search(r'(\d+)\+?\s*(year|yr|exp)', extracted_text)
    experience = int(exp_match.group(1)) if exp_match else 0

    # 5. SAVE APPLICATION
    Application.objects.create(
        job=job,
        student=request.user,
        resume=resume_obj,
        resume_content=extracted_text, 
        match_score=round(score, 2),
        matched_skills=", ".join(matched_skills),
        missing_skills=", ".join(missing_skills),
        experience_years=experience,
        education=education,
        status='Pending'
    )
    
    messages.success(request, f"Applied successfully! AI Score: {round(score, 2)}%")
    return redirect('student_dashboard')


@login_required(login_url='login')
def my_applications(request):
    apps = Application.objects.filter(student=request.user).order_by('-id')
    return render(request, 'my_applications.html', {
        'applications': apps
    })

@login_required
def company_dashboard(request):
    # Get jobs posted by this company (Tujhya adichya code pramane)
    my_jobs = Job.objects.filter(company=request.user)
    
    # Survatila fakt ya jobs che applications ghe
    applications = Application.objects.filter(job__in=my_jobs)
    
    # --- SEARCH & FILTER LOGIC START ---
    
    # 1. Job Dropdown Filter Logic
    selected_job_id = request.GET.get('job_filter')
    if selected_job_id:
        applications = applications.filter(job_id=selected_job_id)
        
    # 2. Search Box Logic (Candidate Name kiva Resume content madhe shodhayla)
    search_query = request.GET.get('search', '').strip() # UI madhe name="search" aahe
    if search_query:
        # Q vaprun aapan candidate chya navat KIVA resume madhe search karu shakto
        applications = applications.filter(
            Q(student__username__icontains=search_query) | 
            Q(resume_content__icontains=search_query) |
            Q(matched_skills__icontains=search_query)
        )
    # --- SEARCH & FILTER LOGIC END ---

    # Calculate statistics (He filter jhalelya applications varun calculate hotil)
    total_apps = applications.count()
    approved_count = applications.filter(status='Approved').count()
    pending_count = applications.filter(status='Pending').count()
    rejected_count = applications.filter(status='Rejected').count()
    
    high_match = applications.filter(match_score__gte=70).count()
    mid_match = applications.filter(match_score__gte=40, match_score__lt=70).count()
    low_match = applications.filter(match_score__lt=40).count()

    # Score nusar descending order madhe sort kara
    applications = applications.order_by('-match_score')

    # Temporary fix for the AttributeError (Tujha juna code)
    for app in applications:
        app.ai_score = 85  # Mock score for UI display
    
    company_profile, created = CompanyProfile.objects.get_or_create(user=request.user)
    
    context = {
        'applications': applications,
        'jobs': my_jobs,  # He UI madhlya dropdown sathi pathvane garjeche aahe
        'selected_job_id': selected_job_id, # UI madhe selected disnyasathi
        'total_apps': total_apps,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'rejected_count': rejected_count,
        'high_match': high_match,
        'mid_match': mid_match,
        'low_match': low_match,
        'company': company_profile,
    }
    return render(request, 'company_dashboard.html', context)

#     # 6. dashboard 
#     ('company_dashboard')

@login_required(login_url='login')
def update_status(request, app_id, new_status):
    # 1. Application ghyaycha
    application = get_object_or_404(Application, id=app_id)
    
    # 2. Status update karun save karaycha
    application.status = new_status
    application.save()

    # 3. Email cha content tharvaycha
    subject = f"Update: Your Application for {application.job.title}"
    
    if new_status == 'Approved':
        message = f"Congratulations {application.student.username}!\n\nYour application for {application.job.title} at {application.job.company.username} has been APPROVED. The recruiter will contact you soon for further rounds."
    else:
        message = f"Hello {application.student.username},\n\nThank you for your interest in the {application.job.title} position. After reviewing your profile, the company has decided not to move forward with your application at this time."

    # 4. Email pathvnya-sathi Try/Except block (jyamule error aala tri page crash honar nahi)
    try:
        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [application.student.email],
            fail_silently=False,
        )
        messages.success(request, f"Status updated to {new_status} and notification sent!")
    except Exception as e:
        # Jar settings.py madhe email setup nasel tar ha message disel
        messages.warning(request, f"Status updated to {new_status}, but email failed. Please check SMTP settings.")

    return redirect('company_dashboard')


@login_required(login_url='login')
def view_resume(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id)
    
    # PDF file open kara
    response = FileResponse(open(resume.resume_file.path, 'rb'), content_type='application/pdf')
    
    # 'inline' mule PDF browser chya navin tab madhe open hoil, download honar nahi
    response['Content-Disposition'] = 'inline; filename="resume.pdf"'
    
    return response 


@login_required(login_url='login')
def student_dashboard(request):
    # Fakt login aslelya student che applications ghyayche
    my_applications = Application.objects.filter(student=request.user).order_by('-applied_at')
    
    context = {
        'applications': my_applications,
        'total_applied': my_applications.count(),
        'approved_count': my_applications.filter(status='Approved').count()
    }
    return render(request, 'student_dashboard.html', context)

@login_required(login_url='login')
def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    # Check if the student has already applied to this job
    has_applied = Application.objects.filter(job=job, student=request.user).exists()
    
    context = {
        'job': job,
        'has_applied': has_applied
    }
    return render(request, 'job_detail.html', context)

@login_required
def candidate_detail(request, app_id):
    # Recruiter la candidate che purna darshan karva
    application = get_object_or_404(Application, id=app_id)
    
    # Fakt jya company cha job aahe, tyalacha he disle pahije (Security)
    if application.job.company != request.user:
        return redirect('home')

    return render(request, 'candidate_detail.html', {'app': application})


def schedule_interview(request, app_id):
    application = Application.objects.get(id=app_id)
    # Status change kelyavar automatic interview row banva
    interview, created = Interview.objects.get_or_create(
        application=application,
        defaults={
            'interview_date': timezone.now() + timedelta(days=2),
            'meeting_link': 'https://meet.google.com/abc-xyz',
            'note': 'Initial Technical Round'
        }
    )
    return redirect('company_dashboard')

@login_required
def company_profile_edit(request):
    profile, created = CompanyProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        profile.company_name = request.POST.get('name')
        profile.website = request.POST.get('website')
        profile.description = request.POST.get('desc')
        profile.save()
        return redirect('company_dashboard')
    return render(request, 'edit_profile.html', {'profile': profile})


# @login_required
# def interview_list(request):
#     # --- STEP 1: Handling Data Submission (Save Karne) ---
#     if request.method == 'POST':
#         student_id = request.POST.get('student')
#         job_id = request.POST.get('job')
#         interview_date = request.POST.get('date')

#         # Terminal madhe check karne (python manage.py runserver valya window madhe bagha)
#         print(f"DEBUG: Data Received - Student: {student_id}, Job: {job_id}, Date: {interview_date}")

#         if student_id and job_id and interview_date:
#             try:
#                 Interview.objects.create(
#                     user_id=student_id,
#                     job_id=job_id,
#                     date=interview_date,
#                     link="https://meet.google.com/new-interview",
#                     status="Scheduled"
#                 )
#                 print("DEBUG: Interview Saved Successfully!")
#                 return redirect('interview_list')
#             except Exception as e:
#                 print(f"DEBUG ERROR: {e}")

#     # --- STEP 2: Fetching Data for Dropdowns (Dropdown bharne) ---
#     interviews = Interview.objects.filter(job__company=request.user)
    
#     # Check kara: UserProfile madhe 'role' chi spelling 'STUDENT' ashich aahe ka?
#     student_profiles = UserProfile.objects.filter(role='STUDENT')
#     students = [profile.user for profile in student_profiles]
    
#     # Recruiter che jobs
#     jobs = Job.objects.filter(company=request.user)

#     # Terminal var check kara ki data kharach baher yetoy ka
#     print(f"DEBUG: Found {len(students)} students and {len(jobs)} jobs.")

#     context = {
#         'interviews': interviews,
#         'students': students,
#         'jobs': jobs
#     }
#     return render(request, 'interview_list.html', context)
    
# @login_required
# def student_interviews(request):
#     # He Student sathi aahe
#     interviews = Interview.objects.filter(user=request.user)
#     # He tujhi original file 'interview_list.html' (Blue cards wali)
#     return render(request, 'interview_list.html', {'interviews': interviews})

# @login_required
# def interview_list(request):
#     from .models import Interview, UserProfile, Job
#     from django.contrib.auth.models import User

#     # 1. User cha role dukanatun (UserProfile) kadha
#     try:
#         user_profile = UserProfile.objects.get(user=request.user)
#         user_role = user_profile.role # 'STUDENT' kiva 'RECRUITER'
#     except UserProfile.DoesNotExist:
#         user_role = 'STUDENT' # Default

#     if request.method == 'POST' and user_role == 'RECRUITER':
#         # Interview Save Logic
#         student_id = request.POST.get('student')
#         job_id = request.POST.get('job')
#         interview_date = request.POST.get('date')
#         if student_id and job_id and interview_date:
#             Interview.objects.create(
#                 user_id=student_id, job_id=job_id,
#                 date=interview_date, link="https://meet.google.com/xyz",
#                 status="Scheduled"
#             )
#             # return redirect('interview_list')
#             return render(request, 'interview_list.html', context) # 'request' pathvane garjeche aahe

#     # Data for Recruiter
#     interviews = Interview.objects.all().order_by('-date')
#     student_profiles = UserProfile.objects.filter(role='STUDENT')
#     students = [p.user for p in student_profiles]
#     jobs = Job.objects.filter(company=request.user)

#     return render(request, 'interview_list.html', {
#         'interviews': interviews,
#         'students': students,
#         'jobs': jobs,
#         'user_role': user_role # HE KHUP MHATVACHA AAHE
#     })
# from django.shortcuts import render, redirect
# from django.contrib.auth.decorators import login_required
# from .models import Interview, UserProfile, Job
# from django.contrib.auth.models import User

# @login_required
# def interview_list(request):
#     # 1. User cha Role detect kara
#     user_role = 'STUDENT'  # Default role
#     try:
#         user_profile = UserProfile.objects.get(user=request.user)
#         user_role = user_profile.role.upper() # 'RECRUITER' kiva 'STUDENT'
#     except UserProfile.DoesNotExist:
#         # Jar profile nasel tar to staff/admin aahe ka check kara
#         if request.user.is_staff:
#             user_role = 'RECRUITER'

#     # 2. Recruiter sathi Interview Save karnyache Logic (POST request)
#     if request.method == 'POST' and user_role == 'RECRUITER':
#         student_id = request.POST.get('student')
#         job_id = request.POST.get('job')
#         interview_date = request.POST.get('date')
        
#         if student_id and job_id and interview_date:
#             Interview.objects.create(
#                 user_id=student_id, 
#                 job_id=job_id,
#                 date=interview_date, 
#                 link="https://meet.google.com/xyz", # Tu hyala dynamic pan karu shakto
#                 status="Scheduled"
#             )
#             return redirect('interview_list') # Data save zalyavar page refresh kara

#     # 3. Data Filtering (Role nusar badal)
#     if user_role == 'RECRUITER':
#         # Recruiter la saglyanche interviews distil
#         interviews = Interview.objects.all().order_by('-date')
#     else:
#         # Student la fakt tyache swatache interviews distil
#         interviews = Interview.objects.filter(user=request.user).order_by('-date')

#     # 4. Dropdowns sathi data (Fakt Recruiter la lagto)
#     student_profiles = UserProfile.objects.filter(role='STUDENT')
#     students = [p.user for p in student_profiles]
    
#     # Jobs filter: Jar Recruiter asel tar tyachya company che jobs
#     if user_role == 'RECRUITER':
#         jobs = Job.objects.all() # Kiva Job.objects.filter(company=request.user) jar tuji company link asel tar
#     else:
#         jobs = None

#     # 5. Final Render
#     context = {
#         'interviews': interviews,
#         'students': students,
#         'jobs': jobs,
#         'user_role': user_role
#     }
    
#     return render(request, 'interview_list.html', context)
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Interview, UserProfile, Job
from django.contrib.auth.models import User
from django.db.models import Q

@login_required
def interview_list(request):
    # 1. User cha Role detect kara (Ekdum safe padhatine)
    user_role = 'STUDENT' 
    try:
        user_profile = UserProfile.objects.get(user=request.user)
        # .strip().upper() mhanje space kadhun sagle Capital karel
        user_role = user_profile.role.strip().upper() 
    except UserProfile.DoesNotExist:
        if request.user.is_staff:
            user_role = 'RECRUITER'

    # 2. Recruiter sathi Interview Save karnyache Logic
    if request.method == 'POST' and user_role == 'RECRUITER':
        student_id = request.POST.get('student')
        job_id = request.POST.get('job')
        interview_date = request.POST.get('date')
        
        if student_id and job_id and interview_date:
            Interview.objects.create(
                user_id=student_id, 
                job_id=job_id,
                date=interview_date, 
                link="https://meet.google.com/xyz", 
                status="Scheduled"
            )
            return redirect('interview_list')

    # 3. Data Filtering (Role nusar)
    if user_role == 'RECRUITER':
        interviews = Interview.objects.all().order_by('-date')
        
        # DROPDOWN FIX: 'iexact' vaprun student/STUDENT kasehi asle tari okhle jatil
        student_profiles = UserProfile.objects.filter(role__iexact='STUDENT')
        students = [p.user for p in student_profiles if p.user]
        
        # Jobs list
        jobs = Job.objects.all()
    else:
        # Student portal sathi logic
        interviews = Interview.objects.filter(user=request.user).order_by('-date')
        students = []
        jobs = []

    # 4. Final Render
    context = {
        'interviews': interviews,
        'students': students,
        'jobs': jobs,
        'user_role': user_role
    }
    
    return render(request, 'interview_list.html', context)


def submit_feedback(request, interview_id):
    if request.method == 'POST':
        from .models import Interview
        interview = Interview.objects.get(id=interview_id)
        
        interview.feedback_rating = request.POST.get('rating')
        interview.feedback_comment = request.POST.get('comment')
        interview.status = 'Completed' 
        interview.save()
        
        return redirect('interview_schedule') 
    
    from django.shortcuts import render, redirect, get_object_or_404
from .models import Interview, Feedback
from .forms import CompanyFeedbackForm

def give_feedback(request, interview_id):
    interview = get_object_or_404(Interview, id=interview_id)
    
    if request.method == 'POST':
        form = CompanyFeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.application = interview.application # Interview shi connect kela
            feedback.save()
            return redirect('company_dashboard') # Feedback dilya nantar kuthe jaycha
    else:
        form = CompanyFeedbackForm()
        
    return render(request, 'dashboard/give_feedback.html', {'form': form, 'interview': interview})


def company_profile_view(request):
    return render(request, 'dashboard/company_profile.html')

def company_feedbacks_list(request):
    return render(request, 'dashboard/company_feedbacks.html')