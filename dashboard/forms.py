from django import forms
from .models import Feedback

class CompanyFeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['rating', 'comments']
        widgets = {
            'rating': forms.NumberInput(attrs={'class': 'w-full p-3 rounded-lg border', 'min': 1, 'max': 10}),
            'comments': forms.Textarea(attrs={'class': 'w-full p-3 rounded-lg border', 'rows': 4}),
        }