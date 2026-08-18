from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'you@example.com',
    }))

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control', 'placeholder': 'Choose a username'
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control', 'placeholder': 'Create a password'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control', 'placeholder': 'Confirm password'
        })

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class EmailAnalysisForm(forms.Form):

    sender_email = forms.EmailField(
        required=False,
        label="Sender Email",
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "sender@example.com",
            }
        )
    )

    subject = forms.CharField(
        required=False,
        label="Subject",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter email subject",
            }
        )
    )

    body = forms.CharField(
        required=True,
        label="Email Body",
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "placeholder": "Paste the email content here...",
                "rows": 10,
            }
        )
    )

    def clean(self):
        cleaned_data = super().clean()

        sender = cleaned_data.get("sender_email", "")
        subject = cleaned_data.get("subject", "")
        body = cleaned_data.get("body", "")

        if not sender and not subject and not body:
            raise forms.ValidationError(
                "Please enter email content to analyze."
            )

        return cleaned_data