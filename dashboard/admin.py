# # from django.contrib import admin
# # from .models import UserProfile, Job, Resume, Application, CompanyProfile, Interview, Feedback

# # # Ekach vela register kara, double nako
# # admin.site.register(UserProfile)
# # admin.site.register(Resume)
# # admin.site.register(CompanyProfile)
# # admin.site.register(Interview)
# # admin.site.register(Feedback)


# # # Job ani Application sathi thodi 'Pro' setting (List madhe data disnyasathi)
# # @admin.register(Job)
# # class JobAdmin(admin.ModelAdmin):
# #     list_display = ('title', 'company', 'created_at') # Admin panel madhe he columns distil
# #     search_fields = ('title',)

# # @admin.register(Application)
# # class ApplicationAdmin(admin.ModelAdmin):
# #     list_display = ('student', 'job', 'match_score', 'status')
# #     list_filter = ('status', 'job') 
    

# # class FeedbackAdmin(admin.ModelAdmin):
# #     # Ithe list_display mhanje admin panel madhe kay kay disla pahije
# #     list_display = ('application', 'rating', 'created_at')
# #     # Search bar add kela mhanje tula student chya navane search karta yeil
# #     search_fields = ('application__student__username', 'comments')
    
# # # dashboard/admin.py
# # # class InterviewAdmin(admin.ModelAdmin):
# # #     list_display = ('id', 'user', 'date') # Ithe 'student' nasel tar 'user' taka

# # # dashboard/admin.py madhe he update kara
# # @admin.register(Interview)
# # class InterviewAdmin(admin.ModelAdmin):
# #     list_display = ('user', 'job', 'date', 'status') # 'application' kadhun 'user' ani 'job' taka
# #     list_filter = ('status', 'date')
# #     search_fields = ('user__username', 'job__title')
    

# from django.contrib import admin
# from .models import UserProfile, Job, Resume, Application, CompanyProfile, Interview, Feedback

# # 1. Sadhe Models (Fakt ekda register kara)
# admin.site.register(UserProfile)
# admin.site.register(Resume)
# admin.site.register(CompanyProfile)
# admin.site.register(Application)

# # 2. Feedback Inline (Interview chya aat Feedback bhornyasathi)
# class FeedbackInline(admin.TabularInline):
#     model = Feedback
#     extra = 1

# # 3. Interview Admin Setting
# # @admin.register vaprya nantar admin.site.register garaj naste
# @admin.register(Interview)
# class InterviewAdmin(admin.ModelAdmin):
#     list_display = ('user', 'job', 'date', 'status')
#     list_filter = ('status', 'date')
#     search_fields = ('user__username', 'job__title')
#     inlines = [FeedbackInline]

# # 4. Job Admin Setting
# @admin.register(Job)
# class JobAdmin(admin.ModelAdmin):
#     list_display = ('title', 'company', 'created_at')
#     search_fields = ('title',)

# # 5. Feedback Admin (Jar swatantra pane bghaycha asel tar)
# @admin.register(Feedback)
# class FeedbackAdmin(admin.ModelAdmin):
#     list_display = ('interview', 'rating', 'created_at')

from django.contrib import admin
from .models import UserProfile, Job, Resume, Application, CompanyProfile, Interview, Feedback

# 1. Simple Registrations
admin.site.register(UserProfile)
admin.site.register(Resume)
admin.site.register(CompanyProfile)
admin.site.register(Application)

# 2. Feedback Inline
class FeedbackInline(admin.TabularInline):
    model = Feedback
    extra = 1

# 3. Interview Admin
@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'job', 'date', 'status')
    inlines = [FeedbackInline]

# 4. Job Admin
@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'created_at')

# 5. Feedback Admin
@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('id', 'rating', 'created_at') # 'interview' ऐवजी 'id' वापरलाय सुरक्षिततेसाठी