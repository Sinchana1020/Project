from django.contrib import admin
import matplotlib.pyplot as plt
from users.models import *
from django.conf import settings 
plt.switch_backend('agg')
import pandas as pd

class phishingAnalysis(User):
    class Meta:
        proxy = True
        verbose_name = "phishing sites Analysis"
        

class phishingAnalysisAdmin(admin.ModelAdmin):
    list_display = ('analysis',)   
    change_list_template ="admin/analyse.html"
    
    def has_add_permission(self, request, obj=None):
        return False
 
    def __init__(self, *args, **kwargs):
        super(phishingAnalysisAdmin, self).__init__(*args, **kwargs)
        self.list_display_links = None   
        
    def analysis(self, obj):
        return ""    
        
    def changelist_view(self, request, extra_context=None):
        df= pd.read_csv(settings.URLSET) 
        
         
        extra_context = {'title': 'Phishing sites Analysis'}
        data = df 
        dcount=data.groupby(['label'])['label'].agg(list)
        datacount={}
        for i in dcount:
           if i[0]==0:
              datacount['Legitimate']=len(i)
           else:
              datacount['Phishing']=len(i)
        extra_context['datacount']=datacount     
        activities = []        
        slices = []  
        for k,p in datacount.items():
           activities.append(k)
           slices.append(p) 
        colors = ['g','r'] 
        plt.pie(slices, labels = activities, colors=colors, 
           startangle=90, shadow = True, explode = (0, 0),
           radius = 1.2, autopct = '%1.1f%%') 
           
        plt.legend( labels = activities, loc="upper right" )
        plt.savefig(settings.STATICFILES_DIRS[0]+'\\analysis\\visualize.png')  
        plt.close() 
        return super(phishingAnalysisAdmin, self).changelist_view(request, extra_context=extra_context)
        
admin.site.register(phishingAnalysis,phishingAnalysisAdmin) 


from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn import metrics
import itertools
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.feature_extraction.text import TfidfTransformer    
from sklearn.linear_model import LogisticRegression 
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
import numpy as np
from django.http import JsonResponse
def plot_confusion_matrix(atype,cm, classes,
                          normalize=False,
                          title='Confusion matrix',
                          cmap=plt.cm.Blues):
    
    plt.imshow(cm, interpolation='nearest', cmap=cmap)
    plt.title(title)
    plt.colorbar()
    tick_marks = np.arange(len(classes))
    plt.xticks(tick_marks, classes, rotation=45)
    plt.yticks(tick_marks, classes)
    if normalize:
        cm = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis] 
    
    thresh = cm.max() / 2.
        
    for i, j in itertools.product(range(cm.shape[0]), range(cm.shape[1])):
        plt.text(j, i, cm[i, j],
                 horizontalalignment="center",
                 color="white" if cm[i, j] > thresh else "black") 
                 
    plt.tight_layout()
    plt.ylabel('True label')
    plt.xlabel('Predicted label')
    if normalize: 
       plt.savefig(settings.STATICFILES_DIRS[0]+'\\analysis\\confusion_matrix_with_normalize_'+atype+'.png') 
    else:
       plt.savefig(settings.STATICFILES_DIRS[0]+'\\analysis\\confusion_matrix_without_normalize_'+atype+'.png') 
    plt.close()

class phishinglrAnalysis(User):
    class Meta:
        proxy = True
        verbose_name = "Logistic regression"
        

class phishinglrAnalysisAdmin(admin.ModelAdmin):
    list_display = ('analysis',)   
    change_list_template ="admin/analyse-matrix.html"
    
    def has_add_permission(self, request, obj=None):
        return False
 
    def __init__(self, *args, **kwargs):
        super(phishinglrAnalysisAdmin, self).__init__(*args, **kwargs)
        self.list_display_links = None   
        
    def analysis(self, obj):
        return ""    
        
    def changelist_view(self, request, extra_context=None):
        df= pd.read_csv(settings.URLSET) 
        
         
        extra_context = {'title': 'Logistic regression','atype':'lr'}
        df['label'] = df['label'].replace([0,1], ['Legitimate','Phishing']) #"Phishing" if int(df['label'])==1 else "Legitimate"
        data = df 
        dcount=data.groupby(['label'])['label'].agg(list)
        datacount={}
        for i in dcount:
           datacount[i[0]]=len(i)
             
        extra_context['datacount']=datacount.items()      
        X_train,X_test,y_train,y_test = train_test_split(data['domain'], data.label, test_size=0.2, random_state=42) 
        pipe = Pipeline([('vect', CountVectorizer()),
                 ('tfidf', TfidfTransformer()),
                 ('model', LogisticRegression())])# Fitting the model
                 
      
       
        model = pipe.fit(X_train, y_train)# Accuracy
        prediction = model.predict(X_test) 
        extra_context['accuracy']= format(round(metrics.accuracy_score(y_test, prediction)*100,2))+"%" 
    
        cm = metrics.confusion_matrix(y_test, prediction) 
        
        plot_confusion_matrix('lr',cm, classes=[ 'Phishing','Legitimate']) 
        plot_confusion_matrix('lr',cm, classes=[ 'Phishing','Legitimate'],normalize=True) 
        extra_context['cm']=cm 
        
        return super(phishinglrAnalysisAdmin, self).changelist_view(request, extra_context=extra_context)
        
admin.site.register(phishinglrAnalysis,phishinglrAnalysisAdmin)         


class phishingdtcAnalysis(User):
    class Meta:
        proxy = True
        verbose_name = "Decision Tree Classifier"
        

class phishingdtcAnalysisAdmin(admin.ModelAdmin):
    list_display = ('analysis',)   
    change_list_template ="admin/analyse-matrix.html"
    
    def has_add_permission(self, request, obj=None):
        return False
 
    def __init__(self, *args, **kwargs):
        super(phishingdtcAnalysisAdmin, self).__init__(*args, **kwargs)
        self.list_display_links = None   
        
    def analysis(self, obj):
        return ""    
        
    def changelist_view(self, request, extra_context=None):
        df= pd.read_csv(settings.URLSET) 
        
         
        extra_context = {'title': 'Decision Tree Classifier','atype':'dtc'}
        df['label'] = df['label'].replace([0,1], ['Legitimate','Phishing']) #"Phishing" if int(df['label'])==1 else "Legitimate"
        data = df 
        dcount=data.groupby(['label'])['label'].agg(list)
        datacount={}
        for i in dcount:
           datacount[i[0]]=len(i)
             
        extra_context['datacount']=datacount.items()     
        
        X_train,X_test,y_train,y_test = train_test_split(data['domain'], data.label, test_size=0.2, random_state=42) 
        pipe = Pipeline([('vect', CountVectorizer()),
                 ('tfidf', TfidfTransformer()),
                 ('model', DecisionTreeClassifier(criterion= 'entropy',
                                           max_depth = 20, 
                                           splitter='best', 
                                           random_state=42))])
      # Fitting the model
        model = pipe.fit(X_train, y_train)# Accuracy
        prediction = model.predict(X_test)
        extra_context['accuracy']=format(round(metrics.accuracy_score(y_test, prediction)*100,2)) 
        
        cm = metrics.confusion_matrix(y_test, prediction) 
        
        plot_confusion_matrix('dtc',cm, classes=[ 'Phishing','Legitimate']) 
        plot_confusion_matrix('dtc',cm, classes=[ 'Phishing','Legitimate'],normalize=True) 
        extra_context['cm']=cm 
        
        return super(phishingdtcAnalysisAdmin, self).changelist_view(request, extra_context=extra_context)
        
admin.site.register(phishingdtcAnalysis,phishingdtcAnalysisAdmin)  


class phishingrfcAnalysis(User):
    class Meta:
        proxy = True
        verbose_name = "Random Forest Classifier"
        

class phishingrfcAnalysisAdmin(admin.ModelAdmin):
    list_display = ('analysis',)   
    change_list_template ="admin/analyse-matrix.html"
    
    def has_add_permission(self, request, obj=None):
        return False
 
    def __init__(self, *args, **kwargs):
        super(phishingrfcAnalysisAdmin, self).__init__(*args, **kwargs)
        self.list_display_links = None   
        
    def analysis(self, obj):
        return ""    
        
    def changelist_view(self, request, extra_context=None):
        df= pd.read_csv(settings.URLSET) 
        
         
        extra_context = {'title': 'Random Forest Classifier','atype':'rfc'}
        df['label'] = df['label'].replace([0,1], ['Legitimate','Phishing']) #"Phishing" if int(df['label'])==1 else "Legitimate"
        data = df 
        dcount=data.groupby(['label'])['label'].agg(list)
        datacount={}
        for i in dcount:
           datacount[i[0]]=len(i)
            
           '''if i[0]==0:
              datacount['Legitimate']=len(i)
           else:
              datacount['Phishing']=len(i)'''
        extra_context['datacount']=datacount.items()     
        activities = []        
        slices = []  
        for k,p in datacount.items():
           activities.append(k)
           slices.append(p) 
        colors = ['g','r']  
        X_train,X_test,y_train,y_test = train_test_split(data['domain'], data.label, test_size=0.2, random_state=42) 
        pipe =  Pipeline([('vect', CountVectorizer()),
                 ('tfidf', TfidfTransformer()),
                 ('model', RandomForestClassifier(n_estimators=50, criterion="entropy"))])
                 
      
       
        model = pipe.fit(X_train, y_train)# Accuracy
        prediction = model.predict(X_test) 
        extra_context['accuracy']= format(round(metrics.accuracy_score(y_test, prediction)*100,2))+"%" 
    
        cm = metrics.confusion_matrix(y_test, prediction) 
        
        plot_confusion_matrix('rfc',cm, classes=[ 'Phishing','Legitimate']) 
        plot_confusion_matrix('rfc',cm, classes=[ 'Phishing','Legitimate'],normalize=True) 
        extra_context['cm']=cm 
        
        return super(phishingrfcAnalysisAdmin, self).changelist_view(request, extra_context=extra_context)
        
admin.site.register(phishingrfcAnalysis,phishingrfcAnalysisAdmin)  



from django.urls import path, include

from datetime import datetime
import shutil
import os 
class UrlsetUpload(User):
    class Meta:
        proxy = True
        verbose_name = "URL dataset Reupload"
        

class UrlsetUploadAdmin(admin.ModelAdmin):
    list_display = ('analysis',)   
    change_list_template ="admin/reuploadfile.html"
    
    def has_add_permission(self, request, obj=None):
        return False
 
    def __init__(self, *args, **kwargs):
        super(UrlsetUploadAdmin, self).__init__(*args, **kwargs)
        self.list_display_links = None   
        
    def analysis(self, obj):
        return ""    
        
    def get_urls(self):
       urls = super().get_urls()
       my_urls = [
        path('savefile/', self.savefile), 
       ] 
       return my_urls + urls    
       
    def savefile(self,request): 
       try:
          file=request.FILES['file1']  
          output_file = open(  settings.URLSET+"temp", "wb")           
          output_file.write(file.read()) 
          output_file.close()
          
          columns = list(map(lambda x: list(x.columns), [pd.read_csv(settings.URLSET_SAMPLE),pd.read_csv(settings.URLSET+"temp")]))
          data = pd.DataFrame(columns)
          data = data.fillna("")
          data.drop_duplicates(keep="first", inplace=True)
          if len(data) > 1:
                  return JsonResponse({"success":0,"message":"DIFFERENT COLUMNS"})
          else:             
                  shutil.copyfile( settings.URLSET+"temp",settings.URLSET)          
          
          dt_epoch = datetime.now().timestamp() 
          os.utime(settings.URLSET, (dt_epoch, dt_epoch))   
          return JsonResponse({"success":1,"message":"File Uploaded Successfully."});     
       except Exception as e:
          return JsonResponse({"success":0,"message":str(e)});      
        
    def changelist_view(self, request, extra_context=None): 
        extra_context = {'title': "URL dataset Reupload"}
        
        
        df= pd.read_csv(settings.URLSET_SAMPLE)   
        extra_context["head"]= [] 
        
        for v in df.head().to_dict('records'):
               extra_context['head'].append(v.items())  
        
        
        df= pd.read_csv(settings.URLSET)   
        data = df 
        dcount=data.groupby(['label'])['label'].agg(list)
        datacount={}
        for i in dcount:
           if i[0]==0:
              datacount['Legitimate']=len(i)
           else:
              datacount['Phishing']=len(i)
        extra_context['datacount']=datacount     
 
        return super(UrlsetUploadAdmin, self).changelist_view(request, extra_context=extra_context)
        
admin.site.register(UrlsetUpload,UrlsetUploadAdmin)     