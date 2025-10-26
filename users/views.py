from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, PasswordResetView, PasswordChangeView
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.views import View
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .forms import *
import time
from .URLFeatureExtraction import   *


def home(request):
    return render(request, 'users/home.html')


class RegisterView(View):
    form_class = RegisterForm
    initial = {'key': 'value'}
    template_name = 'users/register.html'

    def dispatch(self, request, *args, **kwargs):
        # will redirect to the home page if a user tries to access the register page while logged in
        if request.user.is_authenticated:
            return redirect(to='/checkwebsite/')

        # else process dispatch as it otherwise normally would
        return super(RegisterView, self).dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        form = self.form_class(initial=self.initial)
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)

        if form.is_valid():
            form.save()

            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}')

            return redirect(to='login')

        return render(request, self.template_name, {'form': form})


# Class based view that extends from the built in login view to add a remember me functionality
class CustomLoginView(LoginView):
    form_class = LoginForm

    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')

        if not remember_me:
            # set session expiry to 0 seconds. So it will automatically close the session after the browser is closed.
            self.request.session.set_expiry(0)

            # Set session as modified to force data updates/cookie to be saved.
            self.request.session.modified = True

        # else browser session will be as long as the session cookie time "SESSION_COOKIE_AGE" defined in settings.py
        return super(CustomLoginView, self).form_valid(form)


class ResetPasswordView(SuccessMessageMixin, PasswordResetView):
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    subject_template_name = 'users/password_reset_subject'
    success_message = "We've emailed you instructions for setting your password, " \
                      "if an account exists with the email you entered. You should receive them shortly." \
                      " If you don't receive an email, " \
                      "please make sure you've entered the address you registered with, and check your spam folder."
    success_url = reverse_lazy('users-home')


class ChangePasswordView(SuccessMessageMixin, PasswordChangeView):
    template_name = 'users/change_password.html'
    success_message = "Successfully Changed Your Password"
    success_url = reverse_lazy('users-home')


@login_required
def profile(request):
    if request.method == 'POST':
        user_form = UpdateUserForm(request.POST, instance=request.user)
        profile_form = UpdateProfileForm(request.POST, request.FILES, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect(to='users-profile')
    else:
        user_form = UpdateUserForm(instance=request.user)
        profile_form = UpdateProfileForm(instance=request.user.profile)

    return render(request, 'users/profile.html', {'user_form': user_form, 'profile_form': profile_form})
    
    
@login_required
def feedback(request):
    if request.method == 'POST': 
        feedback_form = FeedbackForm(request.POST) 
        if feedback_form.is_valid():
            f=Feedback()
            f.user=request.user
            f.message=feedback_form.cleaned_data['message']
            f.save()
            messages.success(request, 'Your feedback is sent successfully')
            return redirect(to='feedback')
        else:
                messages.error(request,feedback_form.errors  )            
    else:
        feedback_form =FeedbackForm() 

    return render(request, 'users/feedback.html', {'feedbackForm': feedback_form})    



@login_required
def checkwebsite(request): 
    return render(request, 'users/checkwebsite.html')   
 
import pandas as pd  

@login_required
def checkurl(request): 
    
    response_data = {'success':0}
    if request.method == 'GET': 
       if request.GET.get('website'): 
          obj = FeatureExtraction(request.GET.get('website'))
          details=None#obj.checkpagerankdetails()     
          if details==None: 
             details=""          
          pred=str(obj)
          checkprofile= pd.read_csv("urlset.csv", encoding= 'ANSI') 
          url=request.GET.get('website')
          url=url.replace("http://","").replace("https://","")
          pred=""#FeatureExtraction(url).df.to_html(classes='table table-responsive timecard',index=False)
          row=checkprofile.query('domain == "'+url+'"')  
          if row.shape[0]==0:
                row=checkprofile.query('domain == "'+url.replace("http://","").replace("https://","")+'"')  
          if row.shape[0]>0:
             pred=row.to_html(classes="table table-responsive found")   
          if row.shape[0]>0 and int(row["label"].iat[0])==0: 
              response_data={'success':1,'message':'The Given URL is  safe. You can go for  further any activity'}
          elif row.shape[0]>0 and int(row["label"].iat[0])==1:      
              response_data={'success':0,'message':'The Given URL is not safe. Dont go further any activity'}  
          else: 
              response_data={'success':-1,'message':'URL Not found in dataset'}
               
          response_data['pred']=pred+details;    
       else:
           response_data={'success':0,'message':'Please provice valid URL!','pred':{}} 
    else:
           response_data={'success':0,'message':'Please provice valid URL!','pred':{}}     
    time.sleep(4)           
    return JsonResponse(response_data)
