from django import forms
from .models import Rating

class RatingForm(forms.ModelForm):
    class Meta:
        model = Rating
        fields = ["score", "comment"]
        widgets = {
            "score": forms.RadioSelect(choices=Rating.SCORE_CHOICES),
            "comment": forms.Textarea(attrs={"rows": 3, "placeholder": "Viết cảm nhận của bạn (tuỳ chọn)..."}),
        }
        labels = {
            "score": "Chọn điểm (1–5)",
            "comment": "Bình luận",
        }
