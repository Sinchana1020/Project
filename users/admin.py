from django.contrib import admin
from .models import *

class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('user',  'message', 'created_date',) 
    ordering = ('-created_date',)
    
    class Meta: 
        verbose_name = "Feedback"
    
    def has_add_permission(self, request, obj=None):
        return False
 
    def has_delete_permission(self, request, obj=None):
        return False 
        
    def __init__(self, *args, **kwargs):
        super(FeedbackAdmin, self).__init__(*args, **kwargs)
        self.list_display_links = None 
        
    def changelist_view(self, request, extra_context=None):
        extra_context = {'title': 'Feedback'}
        return super(FeedbackAdmin, self).changelist_view(request, extra_context=extra_context) 
 
 

admin.site.register(Profile)
admin.site.register(Feedback,FeedbackAdmin)