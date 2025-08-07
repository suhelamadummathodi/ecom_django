
from django import forms
from store.models import ProductReview  

class ProductReviewForm(forms.ModelForm):
    
    class Meta:
        model = ProductReview # Assuming ProductReviewImage is a related model for images
        fields = ['title', 'rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4, 'cols': 40}),
            'rating': forms.Select(choices=[(i, str(i)) for i in range(1, 6)]),
        }
        labels = {
            'rating': 'Rating',
            'comment': 'Your Review',
        }
        help_texts = {
            'rating': 'Rate the product from 1 to 5 stars.',
        }
    
    def clean_title(self):
        title = self.cleaned_data.get('title')
        if not title:
            raise forms.ValidationError("Title is required.")
        return title
    
    def clean_comment(self):
        comment = self.cleaned_data.get('comment')
        if not comment:
            raise forms.ValidationError("Comment is required.")
        return comment
    
   