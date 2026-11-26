from django.contrib import admin
from .models import Orden, ItemOrden


class ItemOrdenInline(admin.TabularInline):
    model = ItemOrden
    extra = 0
    readonly_fields = ('nombre_producto', 'precio_unitario', 'subtotal')
    can_delete = False


@admin.register(Orden)
class OrdenAdmin(admin.ModelAdmin):
    list_display = ('numero_orden', 'usuario', 'estado', 'metodo_pago',
                    'total', 'fecha_creacion')
    list_filter = ('estado', 'metodo_pago', 'fecha_creacion')
    search_fields = ('numero_orden', 'usuario__username',
                     'numero_seguimiento')
    readonly_fields = ('numero_orden', 'fecha_creacion',
                       'fecha_actualizacion', 'numero_seguimiento')
    inlines = [ItemOrdenInline]
    date_hierarchy = 'fecha_creacion'


@admin.register(ItemOrden)
class ItemOrdenAdmin(admin.ModelAdmin):
    list_display = ('orden', 'nombre_producto', 'cantidad',
                    'precio_unitario', 'subtotal')
    search_fields = ('orden__numero_orden', 'nombre_producto')