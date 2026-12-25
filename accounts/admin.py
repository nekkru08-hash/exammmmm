from django.contrib import admin
from .models import User, EmailCode
from django.contrib.auth.admin import UserAdmin


class CustomerUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role']
    fieldsets = UserAdmin.fieldsets + (
        ('Profile', {'fields':(
            'role','phone','bio','avatar'
        )}),
    )


admin.site.register(User, CustomerUserAdmin)    

@admin.register(EmailCode)
class EmailCodeAdmin(admin.ModelAdmin):
    list_display = ['user','code', 'created_at', 'purpose', ]

