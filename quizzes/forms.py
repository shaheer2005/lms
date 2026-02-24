from django import forms
from django.db.models import Q
from apps.courses.models import Subject, Course

class CreateQuizForm(forms.Form):
    course = forms.ModelChoiceField(
        queryset=Course.objects.none(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.none(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    title = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    total_marks = forms.IntegerField(
        min_value=1,
        error_messages={'min_value': 'Total marks must be a positive number.', 'invalid': 'Total marks must be a valid integer.'},
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    time_limit = forms.IntegerField(
        min_value=1,
        error_messages={'min_value': 'Time limit must be a positive number of minutes.', 'invalid': 'Time limit must be a valid integer.'},
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, teacher=None, **kwargs):
        super().__init__(*args, **kwargs)
        
        if teacher:
            # Get all courses where the teacher is instructor or TA
            courses = Course.objects.filter(
                Q(instructor=teacher.user) | Q(ta=teacher.user)
            ).distinct()
            
            # Get all subjects for those courses
            subjects = Subject.objects.filter(
                course__in=courses
            ).distinct()
            
            # Set the querysets
            self.fields['course'].queryset = courses
            self.fields['subject'].queryset = subjects
        
        # Add CSS classes to all fields for consistent styling
        for field_name, field in self.fields.items():
            if field_name not in ['course', 'subject']:  # Already has class in widget
                if 'class' not in field.widget.attrs:
                    field.widget.attrs['class'] = 'form-control'
