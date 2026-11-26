from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'rol', 'puntos_fidelidad', 'is_active')
    list_filter = ('rol', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Datos TecnoMarket', {
            'fields': ('rol', 'telefono', 'direccion', 'fecha_nacimiento',
                       'avatar', 'puntos_fidelidad'),
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Datos TecnoMarket', {'fields': ('rol', 'email')}),
    )