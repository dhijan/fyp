from django import forms
from core.models import Area
from .models import NeedRequest


class NeedForm(forms.ModelForm):
    class Meta:
        model = NeedRequest
        fields = ['title', 'description', 'area', 'locality', 'from_date', 'to_date']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['area'].queryset = Area.objects.filter(is_active=True)

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('from_date')
        end = cleaned.get('to_date')
        if start and end and end < start:
            raise forms.ValidationError('The end date cannot be before the start date.')
        return cleaned
