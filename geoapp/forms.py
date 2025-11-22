from django import forms

class ContinentForm(forms.Form):
    CONTINENT_CHOICES = [
        ('', 'Select a continent'),
        ('Africa', 'Africa'),
        ('Americas', 'Americas'),
        ('Asia', 'Asia'),
        ('Europe', 'Europe'),
        ('Oceania', 'Oceania'),
    ]
    
    continent = forms.ChoiceField(choices=CONTINENT_CHOICES, required=True)
