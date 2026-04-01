from django import forms
from .models import ProfileMedia

class ProfileMediaForm(forms.ModelForm):
    class Meta:
        model = ProfileMedia
        fields = ['file', 'caption', 'is_primary']
        widgets = {
            'caption': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Add a caption...'
            }),
        }