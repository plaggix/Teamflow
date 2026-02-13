from django.contrib import admin
from django.contrib.auth.admin import UserAdmin



class CustomUserAdmin(UserAdmin):
   
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('avatar', 'role')}),
    )
