from django.db import models

# Create your models here.
class Pelicula(models.Model):
    titulo = models.CharField(max_length=100)
    director = models.CharField(max_length=100)
    genero = models.CharField(max_length=50)
    duracion = models.IntegerField()
    fecha_estreno = models.DateField()
    sinopsis = models.TextField()
    poster = models.ImageField(upload_to='posters/')

    def __str__(self):
        return self.titulo

class Funcion(models.Model):
    pelicula = models.ForeignKey(Pelicula, on_delete=models.CASCADE)
    fecha = models.DateField()
    hora = models.TimeField()
    sala = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.pelicula.titulo} - {self.fecha} {self.hora} - Sala: {self.sala}"



class Venta(models.Model):
    funcion = models.ForeignKey(Funcion, on_delete=models.CASCADE)
    cliente = models.CharField(max_length=100)
    email = models.EmailField()
    codigo_venta = models.CharField(max_length=20, unique=True)
    cantidad_entradas = models.IntegerField()
    total_original = models.DecimalField(max_digits=10, decimal_places=2)
    total_descuento = models.DecimalField(max_digits=10, decimal_places=2)
    total_final = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_venta = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Venta de {self.cantidad_entradas} entradas para {self.funcion.pelicula.titulo} - Total: {self.total}"