from django.contrib import admin
from .models import Categoria, Producto, ImagenProducto, Reseña


class ImagenProductoInline(admin.TabularInline):
    model = ImagenProducto
    extra = 1


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'activa', 'fecha_creacion')
    list_filter = ('activa',)
    search_fields = ('nombre',)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('sku', 'nombre', 'marca', 'categoria', 'precio',
                    'stock', 'disponible', 'activo')
    list_filter = ('activo', 'categoria', 'marca')
    search_fields = ('sku', 'nombre', 'marca')
    inlines = [ImagenProductoInline]
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion')


@admin.register(Reseña)
class ReseñaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'producto', 'calificacion', 'fecha_creacion')
    list_filter = ('calificacion',)
    search_fields = ('usuario__username', 'producto__sku', 'titulo')