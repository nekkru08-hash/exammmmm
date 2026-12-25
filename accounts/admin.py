from django.contrib import admin
from .models import User
from django.contrib.auth.admin import UserAdmin


class CustomerUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role']
    fieldsets = UserAdmin.fieldsets + (
        ('Profile', {'fields':(
            'role','phone','bio','avatar'
        )}),
    )


admin.site.register(User, CustomerUserAdmin)    
    
    