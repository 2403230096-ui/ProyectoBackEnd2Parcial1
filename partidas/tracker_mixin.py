from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Categoria, Item, Mazmorra, Partida, ProgresoMazmorra, ProgresoPartida


def calcular_porcentaje(partida):
    """Porcentaje de progreso de la historia.
    - simple: cuenta 1 si cantidad >= 1
    - mejora: cuenta nivel_actual / niveles
    - mazmorra: mapa, llave del jefe y llaves pequeñas (fracción)
    - contador (insectos y tesoros): NO cuenta, son coleccionables."""
    cantidades = dict(
        ProgresoPartida.objects.filter(partida=partida).values_list('item_id', 'cantidad')
    )
    total = 0.0
    logrado = 0.0

    for it in Item.objects.filter(categoria__juego=partida.juego).exclude(tipo='contador'):
        total += 1
        c = cantidades.get(it.id, 0)
        if it.tipo == 'mejora':
            logrado += min(c, it.maximo) / it.maximo
        elif c >= 1:
            logrado += 1

    progreso_maz = {p.mazmorra_id: p for p in partida.progreso_mazmorras.all()}
    for m in Mazmorra.objects.filter(juego=partida.juego):
        p = progreso_maz.get(m.id)
        if m.tiene_mapa:
            total += 1
            logrado += 1 if p and p.mapa else 0
        if m.tiene_llave_jefe:
            total += 1
            logrado += 1 if p and p.llave_jefe else 0
        if m.llaves_max:
            total += 1
            logrado += (p.llaves / m.llaves_max) if p else 0

    return round(logrado * 100 / total) if total else 0


# Tope de 999 horas para rechazar valores absurdos
MAX_SEGUNDOS = 999 * 3600


def _terminada(partida):
    """Respuesta 409 si la partida ya está terminada (solo lectura); None si se puede editar."""
    if partida.terminada:
        return Response({'error': 'La partida está terminada. Reábrela para editarla.'},
                        status=status.HTTP_409_CONFLICT)
    return None


def _delta(request):
    """+1 si delta > 0, -1 si delta <= 0, None si el valor no es válido."""
    try:
        valor = int(request.data.get('delta', 1))
    except (TypeError, ValueError):
        return None
    return 1 if valor > 0 else -1


class TrackerMixin:
    """Acciones del tracker para PartidaViewSet."""

    @action(detail=True, methods=['get'], url_path='tracker')
    def tracker(self, request, pk=None):
        partida = get_object_or_404(Partida, pk=pk, usuario=request.user)
        cantidades = dict(
            ProgresoPartida.objects.filter(partida=partida).values_list('item_id', 'cantidad')
        )

        categorias = []
        for cat in Categoria.objects.filter(juego=partida.juego).prefetch_related('items__niveles'):
            items = []
            for it in cat.items.all():
                items.append({
                    'id': it.id,
                    'nombre': it.nombre,
                    'tipo': it.tipo,
                    'maximo': it.maximo,
                    'icono': it.icono,
                    'cantidad': cantidades.get(it.id, 0),
                    'niveles': [
                        {'nivel': n.nivel, 'nombre': n.nombre, 'icono': n.icono}
                        for n in it.niveles.all()
                    ],
                })
            categorias.append({'id': cat.id, 'nombre': cat.nombre, 'items': items})

        progreso_maz = {p.mazmorra_id: p for p in partida.progreso_mazmorras.all()}
        mazmorras = []
        for m in Mazmorra.objects.filter(juego=partida.juego):
            p = progreso_maz.get(m.id)
            mazmorras.append({
                'id': m.id,
                'nombre': m.nombre,
                'llaves_max': m.llaves_max,
                'llaves': p.llaves if p else 0,
                'tiene_mapa': m.tiene_mapa,
                'mapa': p.mapa if p else False,
                'tiene_llave_jefe': m.tiene_llave_jefe,
                'llave_jefe': p.llave_jefe if p else False,
                'nombre_llave_jefe': m.nombre_llave_jefe,
                'icono_llave_jefe': m.icono_llave_jefe,
            })

        return Response({
            'porcentaje': calcular_porcentaje(partida),
            'tiempo_segundos': partida.tiempo_segundos,
            'cronometro_pausado': partida.cronometro_pausado,
            'terminada': partida.terminada,
            'fecha_termino': partida.fecha_termino.isoformat() if partida.fecha_termino else None,
            'categorias': categorias,
            'mazmorras': mazmorras,
        })

    @action(detail=True, methods=['post'], url_path=r'items/(?P<item_id>[0-9]+)/ajustar')
    def ajustar_item(self, request, pk=None, item_id=None):
        """Clic izquierdo = delta +1 (siguiente nivel / sumar); clic derecho = delta -1."""
        partida = get_object_or_404(Partida, pk=pk, usuario=request.user)
        if (bloqueo := _terminada(partida)):
            return bloqueo
        item = get_object_or_404(Item, pk=item_id, categoria__juego=partida.juego)
        delta = _delta(request)
        if delta is None:
            return Response({'error': 'delta inválido'}, status=status.HTTP_400_BAD_REQUEST)

        progreso, _ = ProgresoPartida.objects.get_or_create(partida=partida, item=item)
        progreso.cantidad = max(0, min(item.maximo, progreso.cantidad + delta))
        progreso.save()
        partida.save(update_fields=['fecha_actualizacion'])

        return Response({
            'item': item.id,
            'cantidad': progreso.cantidad,
            'porcentaje': calcular_porcentaje(partida),
        })

    @action(detail=True, methods=['post'], url_path=r'mazmorras/(?P<mazmorra_id>[0-9]+)/ajustar')
    def ajustar_mazmorra(self, request, pk=None, mazmorra_id=None):
        """campo: 'llaves' (suma/resta), 'mapa' o 'llave_jefe' (delta > 0 la marca, <= 0 la quita)."""
        partida = get_object_or_404(Partida, pk=pk, usuario=request.user)
        if (bloqueo := _terminada(partida)):
            return bloqueo
        mazmorra = get_object_or_404(Mazmorra, pk=mazmorra_id, juego=partida.juego)
        campo = request.data.get('campo')
        delta = _delta(request)
        if delta is None or campo not in ('llaves', 'mapa', 'llave_jefe'):
            return Response({'error': 'campo o delta inválido'}, status=status.HTTP_400_BAD_REQUEST)
        if (campo == 'mapa' and not mazmorra.tiene_mapa) or \
           (campo == 'llave_jefe' and not mazmorra.tiene_llave_jefe) or \
           (campo == 'llaves' and mazmorra.llaves_max == 0):
            return Response({'error': 'Esa mazmorra no tiene este elemento'},
                            status=status.HTTP_400_BAD_REQUEST)

        p, _ = ProgresoMazmorra.objects.get_or_create(partida=partida, mazmorra=mazmorra)
        if campo == 'llaves':
            p.llaves = max(0, min(mazmorra.llaves_max, p.llaves + delta))
        else:
            setattr(p, campo, delta > 0)
        p.save()
        partida.save(update_fields=['fecha_actualizacion'])

        return Response({
            'mazmorra': mazmorra.id,
            'llaves': p.llaves,
            'mapa': p.mapa,
            'llave_jefe': p.llave_jefe,
            'porcentaje': calcular_porcentaje(partida),
        })

    @action(detail=True, methods=['post'], url_path='tiempo')
    def guardar_tiempo(self, request, pk=None):
        """Guarda el cronómetro: segundos (nunca retroceden) y, opcionalmente, si está en pausa."""
        partida = get_object_or_404(Partida, pk=pk, usuario=request.user)
        if partida.terminada:  # el tiempo final está congelado: se ignora sin error
            return Response({
                'tiempo_segundos': partida.tiempo_segundos,
                'cronometro_pausado': partida.cronometro_pausado,
            })
        try:
            segundos = int(request.data.get('segundos'))
        except (TypeError, ValueError):
            return Response({'error': 'segundos inválido'}, status=status.HTTP_400_BAD_REQUEST)
        if segundos < 0 or segundos > MAX_SEGUNDOS:
            return Response({'error': 'segundos fuera de rango'}, status=status.HTTP_400_BAD_REQUEST)

        pausado = request.data.get('pausado')  # opcional
        if pausado is not None and not isinstance(pausado, bool):
            return Response({'error': 'pausado debe ser true o false'},
                            status=status.HTTP_400_BAD_REQUEST)

        campos = {'tiempo_segundos': max(partida.tiempo_segundos, segundos)}
        if pausado is not None:
            campos['cronometro_pausado'] = pausado
        # update() no toca fecha_actualizacion: el cronómetro no cambia cuál es la "última" partida
        Partida.objects.filter(pk=partida.pk).update(**campos)

        return Response({
            'tiempo_segundos': campos['tiempo_segundos'],
            'cronometro_pausado': campos.get('cronometro_pausado', partida.cronometro_pausado),
        })

    @action(detail=True, methods=['post'], url_path='terminar')
    def terminar(self, request, pk=None):
        """Marca la partida como terminada: congela el tiempo y la deja en solo lectura."""
        partida = get_object_or_404(Partida, pk=pk, usuario=request.user)
        if partida.terminada:  # ya estaba terminada: no se modifica nada
            return Response({
                'terminada': True,
                'fecha_termino': partida.fecha_termino,
                'tiempo_segundos': partida.tiempo_segundos,
            })

        segundos = request.data.get('segundos')  # tiempo final enviado por el cronómetro (opcional)
        if segundos is None:
            segundos = 0
        try:
            segundos = int(segundos)
        except (TypeError, ValueError):
            return Response({'error': 'segundos inválido'}, status=status.HTTP_400_BAD_REQUEST)
        if segundos < 0 or segundos > MAX_SEGUNDOS:
            return Response({'error': 'segundos fuera de rango'}, status=status.HTTP_400_BAD_REQUEST)

        ahora = timezone.now()
        tiempo_final = max(partida.tiempo_segundos, segundos)
        Partida.objects.filter(pk=partida.pk).update(
            terminada=True,
            fecha_termino=ahora,
            tiempo_segundos=tiempo_final,
            cronometro_pausado=True,
            fecha_actualizacion=ahora,
        )
        return Response({
            'terminada': True,
            'fecha_termino': ahora,
            'tiempo_segundos': tiempo_final,
        })

    @action(detail=True, methods=['post'], url_path='reabrir')
    def reabrir(self, request, pk=None):
        """Quita el estado de terminada. El cronómetro queda en pausa hasta que se reanude."""
        partida = get_object_or_404(Partida, pk=pk, usuario=request.user)
        Partida.objects.filter(pk=partida.pk).update(
            terminada=False,
            fecha_termino=None,
            fecha_actualizacion=timezone.now(),
        )
        return Response({'terminada': False, 'fecha_termino': None})