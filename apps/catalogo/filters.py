import django_filters
from .models import Producto

class ProductoFilter(django_filters.FilterSet):
    # Campo virtual basado en el stock
    disponible = django_filters.BooleanFilter(
        field_name='stock', 
        method='filtrar_disponible'
    )

    class Meta:
        model = Producto
        fields = {
            'categoria__nombre': ['exact'],
            'marca': ['exact', 'icontains'],
            'precio': ['gte', 'lte'],
        }

    def filtrar_disponible(self, queryset, name, value):
        if value is True:
            return queryset.filter(stock__gt=0)
        elif value is False:
            return queryset.filter(stock=0)
        return queryset