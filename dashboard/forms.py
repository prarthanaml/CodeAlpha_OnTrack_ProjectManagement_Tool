
from django import forms
from django.contrib.auth import get_user_model
import re

from .models import Project, Task

User = get_user_model()


# ==========================================
# PROJECT FORM
# ==========================================

class ProjectForm(forms.ModelForm):

    class Meta:
        model = Project

        fields = [
            'title',
            'description',
            'status',
            'start_date',
            'due_date',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter project title'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe your project',
                'rows': 4
            }),

            'status': forms.Select(attrs={
                'class': 'form-control'
            }),

            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }


# ==========================================
# TASK FORM
# ==========================================

class TaskForm(forms.ModelForm):

    class Meta:
        model = Task

        fields = [
            'project',
            'title',
            'description',
            'priority',
            'status',
            'due_date',
        ]

        widgets = {
            'project': forms.Select(attrs={
                'class': 'form-control'
            }),

            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter task title'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe your task',
                'rows': 4
            }),

            'priority': forms.Select(attrs={
                'class': 'form-control'
            }),

            'status': forms.Select(attrs={
                'class': 'form-control'
            }),

            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields['project'].queryset = Project.objects.filter(
                owner=user
            )
        else:
            self.fields['project'].queryset = Project.objects.none()


# ==========================================
# USER REGISTRATION FORM
# ==========================================

class RegistrationForm(forms.ModelForm):

    username = forms.CharField(
        label="Username",
        max_length=150,
        strip=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Choose a username'
        })
    )

    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a password'
        })
    )

    password2 = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'email']

        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your email address'
            })
        }

    # Bypass Django's default username validator.
    # Our custom username rules are applied below.

    def _get_validation_exclusions(self):
        exclusions = super()._get_validation_exclusions()
        exclusions.add('username')
        return exclusions

    def clean_username(self):
        username = self.cleaned_data['username']

        if not username or not username[0].isascii() or not username[0].isalpha():
            raise forms.ValidationError(
                "Username must start with an English letter."
            )

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                "This username is already taken."
            )

        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists."
            )

        return email

    def clean_password1(self):
        password = self.cleaned_data.get('password1', '')

        if not 8 <= len(password) <= 15:
            raise forms.ValidationError(
                "Password must be between 8 and 15 characters."
            )

        if not re.search(r'[A-Za-z]', password):
            raise forms.ValidationError(
                "Password must contain at least one letter."
            )

        if not re.search(r'\d', password):
            raise forms.ValidationError(
                "Password must contain at least one number."
            )

        if not re.search(r'[^A-Za-z0-9]', password):
            raise forms.ValidationError(
                "Password must contain at least one special character."
            )

        return password

    def clean(self):
        cleaned_data = super().clean()

        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error(
                'password2',
                "The passwords do not match."
            )

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])

        if commit:
            user.save()

        return user


# ==========================================
# PROFILE FORM
# ==========================================

class ProfileForm(forms.ModelForm):

    username = forms.CharField(
        label="Username",
        max_length=150,
        strip=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your username'
        })
    )

    class Meta:
        model = User
        fields = ['username']

    # Bypass Django's default username validator.
    # Our custom username rules are applied below.

    def _get_validation_exclusions(self):
        exclusions = super()._get_validation_exclusions()
        exclusions.add('username')
        return exclusions

    def clean_username(self):
        username = self.cleaned_data['username']

        if not username or not username[0].isascii() or not username[0].isalpha():
            raise forms.ValidationError(
                "Username must start with an English letter."
            )

        existing_user = User.objects.filter(
            username__iexact=username
        ).exclude(pk=self.instance.pk)

        if existing_user.exists():
            raise forms.ValidationError(
                "This username is already taken."
            )

        return username
