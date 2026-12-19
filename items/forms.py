from django import forms
from core.models import Area, Category
from .models import Item


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['name', 'category', 'condition', 'description', 'area', 'locality', 'max_days', 'pickup_notes', 'status']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(is_active=True)
        self.fields['area'].queryset = Area.objects.filter(is_active=True)
