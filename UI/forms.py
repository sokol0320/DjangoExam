from django import forms
from .models import Order

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        # Залишаємо ТІЛЬКИ коментар, покупець більше не обирає менеджера
        fields = ['comment']
        widgets = {
            'comment': forms.Textarea(attrs={'class': 'w-full p-2 border rounded-lg', 'rows': 3, 'placeholder': 'Ваші побажання або адреса доставки...'}),
        }

    def clean_comment(self):
        comment = self.cleaned_data.get('comment', '')
        if '???' in comment:
            raise forms.ValidationError('Будь ласка, сформулюйте коментар без трьох знаків питання.')
        return comment