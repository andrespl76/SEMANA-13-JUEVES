from django.contrib import admin
from .models import Carrito, ItemCarrito


class ItemCarritoInline(admin.TabularInline):
    model = ItemCarrito
    extra = 0
    readonly_fields = ('fecha_agregado',)


@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = ('id', 'usuario', 'activo', 'cantidad_items',
                    'subtotal', 'total', 'fecha_actualizacion')
    list_filter = ('activo',)
    search_fields = ('usuario__username',)
    inlines = [ItemCarritoInline]
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion')


@admin.register(ItemCarrito)
class ItemCarritoAdmin(admin.ModelAdmin):
    list_display = ('carrito', 'producto', 'cantidad', 'subtotal')
    search_fields = ('producto__nombre', 'carrito__usuario__username')