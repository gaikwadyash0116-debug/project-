# # dashboard/urls.py
# from django.urls import path
# from . import views

# urlpatterns = [
#     path('', views.home, name='home'),
#     path('login/', views.user_login, name='login'),
#     path('signup/', views.signup, name='signup'),
#     path('logout/', views.user_logout, name='logout'),
#     path('upload/', views.upload_resume, name='upload'),
#     path('post-job/', views.post_job, name='post_job'),
#     path('jobs/', views.job_list, name='job_list'),
#     path('my-applications/', views.my_applications, name='my_applications'),
#     path('apply/<int:job_id>/', views.apply_now, name='apply_now'),
#     path('company-admin/', views.company_dashboard, name='company_admin'),
#     path('company/dashboard/', views.company_dashboard, name='company_dashboard'),
#     path('update-status/<int:app_id>/<str:new_status>/', views.update_status, name='update_status'),
#     path('view-resume/<int:resume_id>/', views.view_resume, name='view_resume'),
#     path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
#     path('job/<int:job_id>/', views.job_detail, name='job_detail'),
#     path('candidate/<int:app_id>/', views.candidate_detail, name='candidate_detail'),
#     path('interviews/', views.interview_list, name='interview_list'),
#     path('profile/edit/', views.company_profile_edit, name='company_profile_edit'),
#     path('student/interviews/', views.student_interviews, name='student_interviews'),
#     # path('give-feedback/<int:interview_id>/', views.give_feedback, name='give_feedback'),
#     # path('company/profile/', views.company_profile_view, name='company_profile'),
#     # path('company/feedbacks/', views.company_feedbacks_list, name='company_feedbacks'),
#     path('company/profile/', views.company_profile_view, name='company_profile'),
#     path('company/feedbacks/', views.company_feedbacks_list, name='company_feedbacks'),
#     path('company/profile/', views.company_profile_view, name='company_profile'),
#     path('company/profile/edit/', views.company_profile_edit, name='company_profile_edit'),
#     path('company/profile/', views.company_profile_view, name='company_profile'),
#     path('company/feedbacks/', views.company_feedbacks_list, name='company_feedbacks'),

  
# ]   

# from django.urls import path
# from . import views

# urlpatterns = [
#     # Auth & General
#     path('', views.home, name='home'),
#     path('login/', views.user_login, name='login'),
#     path('signup/', views.signup, name='signup'),
#     path('logout/', views.user_logout, name='logout'),

#     # Student URLs
#     path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
#     path('upload/', views.upload_resume, name='upload'),
#     path('jobs/', views.job_list, name='job_list'),
#     path('job/<int:job_id>/', views.job_detail, name='job_detail'),
#     path('apply/<int:job_id>/', views.apply_now, name='apply_now'),
#     path('my-applications/', views.my_applications, name='my_applications'),
#     path('student/interviews/', views.student_interviews, name='student_interviews'),

#     # Company/Recruiter URLs
#     path('company-admin/', views.company_dashboard, name='company_admin'),
#     path('company/dashboard/', views.company_dashboard, name='company_dashboard'),
#     path('post-job/', views.post_job, name='post_job'),
#     path('candidate/<int:app_id>/', views.candidate_detail, name='candidate_detail'),
#     path('update-status/<int:app_id>/<str:new_status>/', views.update_status, name='update_status'),
#     path('view-resume/<int:resume_id>/', views.view_resume, name='view_resume'),
#     # path('interviews/', views.interview_list, name='interview_list'),
#     # path('student/interviews/', views.interview_list, name='student_interviews'),
#     path('student/interviews/', views.interview_list, name='interview_list'),    
#     # Profile & Feedback (Missing functions in views)
# #     path('company/profile/', views.company_profile_view, name='company_profile'),
# #     path('company/profile/edit/', views.company_profile_edit, name='company_profile_edit'),
# #     path('company/feedbacks/', views.company_feedbacks_list, name='company_feedbacks'),
# ]

from django.urls import path
from . import views

urlpatterns = [
    # Auth & General
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.user_logout, name='logout'),

    # Student URLs
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('upload/', views.upload_resume, name='upload'),
    path('jobs/', views.job_list, name='job_list'),
    path('job/<int:job_id>/', views.job_detail, name='job_detail'),
    path('apply/<int:job_id>/', views.apply_now, name='apply_now'),
    path('my-applications/', views.my_applications, name='my_applications'),

    # INTERVIEWS (Common for Student & Recruiter)
    # Donhi sathi hech ek function vaprayche, logic aapan views madhe handle kele aahe
    path('student/interviews/', views.interview_list, name='interview_list'),

    # Company/Recruiter URLs
    path('company-admin/', views.company_dashboard, name='company_admin'),
    path('company/dashboard/', views.company_dashboard, name='company_dashboard'),
    path('post-job/', views.post_job, name='post_job'),
    path('candidate/<int:app_id>/', views.candidate_detail, name='candidate_detail'),
    path('update-status/<int:app_id>/<str:new_status>/', views.update_status, name='update_status'),
    path('view-resume/<int:resume_id>/', views.view_resume, name='view_resume'),
    
    # Profile & Feedback (Comments kadhle aahet, jar views banvle nastil tar error yeu shakto)
    # path('company/profile/', views.company_profile_view, name='company_profile'),
    # path('company/profile/edit/', views.company_profile_edit, name='company_profile_edit'),
    # path('company/feedbacks/', views.company_feedbacks_list, name='company_feedbacks'),
]