from django.contrib import admin

# Register your models here.
from cinema_app.models import Pelicula, Funcion, Venta

class PeliculaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'director', 'genero', 'duracion', 'fecha_estreno')
    search_fields = ('titulo', 'director', 'genero')

class FuncionAdmin(admin.ModelAdmin):
    list_display = ('pelicula', 'fecha', 'hora', 'sala')

class VentaAdmin(admin.ModelAdmin):
    list_display = ('funcion', 'cliente', 'email', 'codigo_venta', 'cantidad_entradas', 'total_original', 'total_descuento', 'total_final', 'fecha_venta')
    search_fields = ('funcion__pelicula__titulo', 'cliente', 'email', 'codigo_venta')


admin.site.register(Pelicula, PeliculaAdmin)
admin.site.register(Funcion, FuncionAdmin)
admin.site.register(Venta, VentaAdmin)