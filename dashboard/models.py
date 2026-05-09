# # from django.db import models

# # # Create your models here.
# # # dashboard/models.py
# from django.db import models
# from django.contrib.auth.models import User

# # This links to Django's built-in User to add the 'role' field
# class UserProfile(models.Model):
#     ROLE_CHOICES = (
#         ('student', 'Student'),
#         ('company', 'Company'),
#     )
#     user = models.OneToOneField(User, on_delete=models.CASCADE)
#     role = models.CharField(max_length=10, choices=ROLE_CHOICES)

#     def __str__(self):
#         return f"{self.user.username} - {self.role}"
    
# # dashboard/models.py

# class Resume(models.Model):
#     user = models.ForeignKey(User, on_delete=models.CASCADE)
#     resume_file = models.FileField(upload_to='resumes/')
#     extracted_text = models.TextField(blank=True, null=True)
#     uploaded_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"Resume of {self.user.username}"

# # Add this to dashboard/models.py
# class Job(models.Model):
#     company = models.ForeignKey(User, on_delete=models.CASCADE)
#     title = models.CharField(max_length=200)
#     description = models.TextField() # The Job Description (JD)
#     required_skills = models.CharField(max_length=500) # e.g., "Python, Django, SQL"
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return self.title
    
# # dashboard/models.py
# # from django.db import models
# # from django.contrib.auth.models import User

# # ... your existing UserProfile, Job, and Resume models ...

# class Application(models.Model):
#     job = models.ForeignKey('Job', on_delete=models.CASCADE)
#     student = models.ForeignKey(User, on_delete=models.CASCADE)
#     resume = models.ForeignKey('Resume', on_delete=models.CASCADE)
#     match_score = models.FloatField(default=0.0)
#     status = models.CharField(max_length=20, default='Pending')
#     applied_at = models.DateTimeField(auto_now_add=True)
#     resume_content = models.TextField(null=True, blank=True)
#     match_score = models.IntegerField(default=0)
#     matched_skills = models.TextField(blank=True, null=True)
#     missing_skills = models.TextField(blank=True, null=True)
#     experience_years = models.CharField(max_length=100, blank=True, null=True)
#     education = models.CharField(max_length=255, blank=True, null=True) 
    
    
    
    
    
    
#     # 1. Company Profile: Recruiter chi detail mahiti
# class CompanyProfile(models.Model):
#     user = models.OneToOneField(User, on_delete=models.CASCADE)
#     company_name = models.CharField(max_length=200)
#     website = models.URLField(blank=True)
#     description = models.TextField()
#     location = models.CharField(max_length=100)
#     logo = models.ImageField(upload_to='company_logos/', blank=True)

# # 2. Interview Schedule: Selection nantar interview fix karnyasathi
# # class Interview(models.Model):
# #     application = models.OneToOneField('Application', on_delete=models.CASCADE)
# #     interview_date = models.DateTimeField()
# #     meeting_link = models.URLField(blank=True)
# #     note = models.TextField(blank=True)
# #     status = models.CharField(max_length=20, default='Scheduled')
# #     feedback_rating = models.IntegerField(null=True, blank=True)  # 1 te 5 stars sathi
# #     feedback_comment = models.TextField(blank=True)

# # # 3. Job Feedback: Candidate la reject/approve kelya var feedback denyasathi

# #     def __str__(self):
# #         return f"{self.student.username} - {self.job.title}"
    
#     # dashboard/models.py madhe Feedback class shodha

# # dashboard/models.py madhe hya paddhatine badal kara:

# class Interview(models.Model):
#     # Ithe 'user' field aahe, mhanun khali 'self.user' pahije
#     user = models.ForeignKey(User, on_delete=models.CASCADE)
#     job = models.ForeignKey('Job', on_delete=models.CASCADE)
#     date = models.DateTimeField()
#     link = models.URLField(max_length=500, blank=True, null=True)
#     status = models.CharField(
#         max_length=20, 
#         choices=[('Scheduled', 'Scheduled'), ('Completed', 'Completed'), ('Cancelled', 'Cancelled')],
#         default='Scheduled'
#     )

#     # HA SECTION DURUST KELA AAHE:
#     def __str__(self):
#         # 'self.student' chya jagi 'self.user' vapra
#         return f"Interview for {self.user.username} - {self.job.title}"
    
    
# class Feedback(models.Model):
#     application = models.ForeignKey(Application, on_delete=models.CASCADE)
#     rating = models.IntegerField()
#     comments = models.TextField()
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         # ERROR ITHE HOTA: self.student nahi, self.application vapra
#         return f"Feedback for {self.application.job.title} - Rating: {self.rating}"


from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=[('Student', 'Student'), ('Company', 'Company')])

    def __str__(self):
        return self.user.username

class CompanyProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    website = models.URLField(blank=True)

    def __str__(self):
        return self.name

class Job(models.Model):
    company = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    # skills = models.TextField()
    skills = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return self.title

class Resume(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='resumes/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    extracted_text = models.TextField(null=True, blank=True, default='')

# class Application(models.Model):
#     student = models.ForeignKey(User, on_delete=models.CASCADE)
#     job = models.ForeignKey(Job, on_delete=models.CASCADE)
#     match_score = models.FloatField(default=0)
#     status = models.CharField(max_length=20, default='Pending')
#     applied_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"{self.student.username} - {self.job.title}"

# class Application(models.Model):
#     student = models.ForeignKey(User, on_delete=models.CASCADE)
#     job = models.ForeignKey(Job, on_delete=models.CASCADE)
#     match_score = models.FloatField(default=0)
#     status = models.CharField(max_length=20, default='Pending')
#     # HE LINE ASHI LIHI (null=True ani blank=True add kela aahe):
#     applied_at = models.DateTimeField(auto_now_add=True, null=True, blank=True) 
    

#     def __str__(self):
#         return f"{self.student.username} - {self.job.title}"
class Application(models.Model):
    # Basic Relations
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    
    # 1. ADD THIS: Resume Relation (Foreign Key)
    # views.py madhe tu 'resume=resume_obj' pathavtoy mhanun he garjeche aahe
    resume = models.ForeignKey('Resume', on_delete=models.CASCADE, null=True, blank=True)
    
    # AI/ML & Extraction Fields (He missing hote mhanun error yet hota)
    resume_content = models.TextField(default='')
    match_score = models.FloatField(default=0)
    matched_skills = models.TextField(default='')
    missing_skills = models.TextField(default='')
    experience_years = models.IntegerField(default=0)
    education = models.CharField(max_length=255, default='Not Found')
    
    # Status & Date
    status = models.CharField(max_length=20, default='Pending')
    applied_at = models.DateTimeField(auto_now_add=True, null=True, blank=True) 

    def __str__(self):
        return f"{self.student.username} - {self.job.title}"

class Interview(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    date = models.DateTimeField()
    status = models.CharField(max_length=50, default='Scheduled')
    link = models.URLField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.job.title}"

class Feedback(models.Model):
    # HE FIELD MISSING HOTI:
    interview = models.ForeignKey(Interview, on_delete=models.CASCADE, related_name='feedbacks')
    rating = models.IntegerField(default=5)
    comments = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback for {self.interview.user.username}"