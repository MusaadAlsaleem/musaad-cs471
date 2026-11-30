from django import forms

from .models import Book


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'price', 'edition']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Book title'}),
            'author': forms.TextInput(attrs={'placeholder': 'Author name(s)'}),
            'price': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'edition': forms.NumberInput(attrs={'min': '1'}),
        }

    def clean_price(self):
        price = self.cleaned_data['price']
        if price < 0:
            raise forms.ValidationError('Price cannot be negative.')
        return price

    def clean_edition(self):
        edition = self.cleaned_data['edition']
        if edition < 1:
            raise forms.ValidationError('Edition must be at least 1.')
        return edition
