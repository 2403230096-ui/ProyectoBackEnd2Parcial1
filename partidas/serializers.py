from rest_framework import serializers

from .models import Partida
from .tracker_mixin import calcular_porcentaje


class PartidaSerializer(serializers.ModelSerializer):
    porcentaje = serializers.SerializerMethodField()

    class Meta:
        model = Partida
        fields = [
            'id', 'nombre', 'juego', 'terminada', 'fecha_termino',
            'tiempo_segundos', 'porcentaje', 'fecha_creacion', 'fecha_actualizacion',
        ]
        # Solo el nombre se escribe desde fuera; lo demás lo controlan las acciones del tracker
        read_only_fields = [
            'juego', 'terminada', 'fecha_termino', 'tiempo_segundos',
            'fecha_creacion', 'fecha_actualizacion',
        ]

    def get_porcentaje(self, obj):
        return calcular_porcentaje(obj)