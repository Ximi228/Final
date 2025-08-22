from django import forms
from .models import Review, FAQ, Course
from django.core.exceptions import ValidationError

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating','text','attachment']

    def clean_rating(self):
        r = self.cleaned_data['rating']
        if not 1 <= r <= 5:
            raise ValidationError("Рейтинг должен быть от 1 до 5")
        return r

class FAQForm(forms.ModelForm):
    class Meta:
        model = FAQ
        fields = ['question']

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title','cover','short_desc','price','category','level']
