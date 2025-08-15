from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    role = forms.ModelChoiceField(
        queryset=Group.objects.filter(name__in=['Étudiant', 'Chercheur', 'Administrateur']),
        label="Rôle",
        help_text="Choisissez 'Chercheur' si vous êtes enseignant ou chercheur",
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label=None,
        required=True
    )
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'votre@email.com'}),
        required=True,
        label="Adresse email"
    )
    
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
        required=True,
        max_length=30,
        label="Prénom"
    )
    
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}),
        required=True,
        max_length=30,
        label="Nom"
    )
    
    username = forms.CharField(
        widget=forms.HiddenInput(),
        required=False
    )

    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name', 'password1', 'password2', 'role')
        
        widgets = {
            'password1': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'}),
            'password2': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '••••••••'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set initial role to 'Étudiant' group
        if not self.initial.get('role'):
            etudiant_group = Group.objects.filter(name='Étudiant').first()
            if etudiant_group:
                self.initial['role'] = etudiant_group
        
        if self.initial.get('email'):
            self.initial['username'] = self.initial['email']
        
        self.fields['password1'].help_text = """
            <ul class="form-text text-muted small">
                <li>Votre mot de passe ne peut pas être trop similaire à vos autres informations personnelles.</li>
                <li>Votre mot de passe doit contenir au moins 8 caractères.</li>
                <li>Votre mot de passe ne peut pas être un mot de passe couramment utilisé.</li>
                <li>Votre mot de passe ne peut pas être entièrement numérique.</li>
            </ul>
        """
        self.fields['password2'].help_text = "Entrez le même mot de passe que précédemment, pour vérification."
        self.fields['password2'].label = "Confirmation du mot de passe"

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("Un utilisateur avec cet email existe déjà.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        
        if commit:
            user.save()
            # Add user to selected group
            group = self.cleaned_data['role']
            user.groups.add(group)
            
        return user

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email', 'address', 'profile_picture')
        
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
        }
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Cet email est déjà utilisé par un autre compte.")
        return email