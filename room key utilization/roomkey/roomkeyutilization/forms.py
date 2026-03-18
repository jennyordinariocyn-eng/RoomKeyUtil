from django import forms
from django.contrib.auth import get_user_model
from . import models


class RoomForm(forms.ModelForm):
    class Meta:
        model = models.Room
        fields = ['room_no', 'building', 'room_type', 'capacity', 'status']
        widgets = {
            'room_no': forms.TextInput(attrs={'class': 'form-control'}),
            'building': forms.Select(attrs={'class': 'form-select'}),
            'room_type': forms.Select(attrs={'class': 'form-select'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class KeyForm(forms.ModelForm):
    class Meta:
        model = models.Key
        fields = ['code', 'room', 'status']
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'room': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class InstructorForm(forms.ModelForm):
    class Meta:
        model = models.Instructor
        fields = ['name', 'department', 'email', 'phone']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = models.Schedule
        fields = ['instructor', 'subject', 'room', 'days', 'start_time', 'end_time']
        widgets = {
            'instructor': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'room': forms.Select(attrs={'class': 'form-select'}),
            'days': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mon,Tue'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }


class BorrowForm(forms.Form):
    key = forms.ModelChoiceField(queryset=models.Key.objects.filter(status=models.Key.STATUS_AVAILABLE), required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    room = forms.ModelChoiceField(queryset=models.Room.objects.all(), required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    instructor = forms.ModelChoiceField(queryset=models.Instructor.objects.all(), required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    borrower_name = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'Enter full name of borrower'
        }),
        label='Borrower Name'
    )


class ReturnForm(forms.Form):
    transaction = forms.ModelChoiceField(queryset=models.TransactionLog.objects.filter(status=models.TransactionLog.STATUS_BORROWED), widget=forms.Select(attrs={'class': 'form-select'}))


class CreateUserForm(forms.Form):
    full_name = forms.CharField(max_length=150, required=False, widget=forms.TextInput(attrs={'class': 'form-control'}), label='Full name')
    username = forms.CharField(max_length=150, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Password')
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Confirm password')
    GROUP_CHOICES = [('', 'None'), ('Administrator', 'Administrator'), ('Staff', 'Staff')]
    group = forms.ChoiceField(choices=GROUP_CHOICES, required=False, widget=forms.Select(attrs={'class': 'form-select'}))

    def clean_username(self):
        username = self.cleaned_data['username']
        User = get_user_model()
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('A user with that username already exists.')
        return username

    def clean(self):
        data = super().clean()
        p1 = data.get('password1')
        p2 = data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Passwords do not match.')
        return data
