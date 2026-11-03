from urllib import request

from django.shortcuts import render, redirect
from cinema_app.models import Pelicula, Funcion, Venta
from cinema_app.form import FormVentas
import datetime


# Create your views here.

def index(request):
    funciones = Funcion.objects.all()
    data = {'funciones': funciones,}
    return render(request, 'index.html', data)

def ticket(request,id):
    venta=Venta.objects.get(id=id)
    data = {'venta': venta,}
    return render(request, 'ticket.html', data)

def comprar(request, id):
    DESCUENTO = 37
    form =FormVentas()
    form.fields['id_funcion'].initial = id
    if request.method == 'POST':
        form = FormVentas(request.POST)
        if form.is_valid():
            funcion = Funcion.objects.get(id=id)
            cantidad = form.cleaned_data['entradas']
            funcion.asientos_disponibles -= cantidad
            funcion.asientos_vendidos += cantidad
            funcion.save()

            venta = Venta()
            venta.funcion = funcion
            venta.cliente = form.cleaned_data['cliente']
            venta.email = form.cleaned_data['email']
            venta.codigo_venta = form.cleaned_data['codigo_venta']
            venta.cantidad_entradas = cantidad
            venta.fecha_venta = datetime.datetime.now()

            descuento = DESCUENTO if venta.codigo_venta != "" else 0

            valor_entrada = funcion.precio
            total_original = valor_entrada * cantidad
            total_descuento = total_original * (descuento / 100)    
            total_final = total_original - total_descuento

            venta.total_original = total_original
            venta.total_descuento = total_descuento
            venta.total_final = total_final
            venta.save()

            return redirect('ticket', id=venta.id)

    funcion = Funcion.objects.get(id=id)
    data = {'form': form, 'funcion': funcion}
    return render(request, 'comprar.html', data)