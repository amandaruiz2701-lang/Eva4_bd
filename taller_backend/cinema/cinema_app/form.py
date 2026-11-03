from django import forms
from .models import Pelicula, Funcion, Venta


class FormVentas(forms.Form):
    LARGO_CODIGO = 9
    VALIDADOR_CODIGO = 37
    id_funcion = forms.CharField(widget=forms.HiddenInput())
    cliente = forms.CharField(max_length=100, label='Nombre del cliente')
    email = forms.EmailField(label='Correo electrónico')
    codigo_venta = forms.CharField(max_length=LARGO_CODIGO, label='Código de venta')
    entradas = forms.IntegerField(min_value=1, label='Cantidad de entradas')

    id_funcion.widget.attrs['class'] = 'form-control'
    cliente.widget.attrs['class'] = 'form-control'
    email.widget.attrs['class'] = 'form-control'
    codigo_venta.widget.attrs['class'] = 'form-control'
    entradas.widget.attrs['class'] = 'form-control'

    def clean_entradas(self):
        id_funcion = self.cleaned_data.get('id_funcion')
        entradas = self.cleaned_data.get('entradas')

        funcion = Funcion.objects.get(id=id_funcion)
        entradas_disponibles = funcion.entradas_disponibles()

        if entradas > entradas_disponibles:
            raise forms.ValidationError('No hay suficientes entradas disponibles.')

        return entradas
    def clean_codigo_venta(self):
        codigo = self.cleaned_data.get('codigo_venta')
        if codigo == "" : return codigo

        codigoErroneo = False
        if (len(codigo) != self.LARGO_CODIGO): codigoErroneo = True
        if not codigo.isnumeric(): codigoErroneo = True

        suma = 0
        for c in codigo:
            suma+=int(c)

        if suma != self.VALIDADOR_CODIGO: codigoErroneo = True
        if (codigoErroneo):
            raise forms.ValidationError('El código de venta es inválido.')

        return codigo