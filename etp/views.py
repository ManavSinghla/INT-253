from django.shortcuts import render
from django.contrib.auth import authenticate, login

# Create your views here.
def login_page(request):
    if(request.method == 'POST'):
        form = UserAuthenticateForm(request.POST)
        user = authenticate(request, form.cleaned_data)
        login(request,user)
        return render('dashboard',form.cleaned_data)
    return render(request, 'login.html')

def logout(request):
    if(login):
        logout(request)
    redirect (login)
    
def dashboard_page(request):
    if(login):
        form=UserAuthenticateForm(request.POST)
        return render('dashboard',form.cleaned_data)
    else:
        raise("Only for authrize users")
    redirect (login)