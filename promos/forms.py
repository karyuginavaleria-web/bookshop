from django import forms

class PromoApplyForm(forms.Form):
    code = forms.CharField(
        label="Промокод", 
        max_length=50, 
        required=True,
        widget=forms.TextInput(attrs={"placeholder": "Введите код"})
    )