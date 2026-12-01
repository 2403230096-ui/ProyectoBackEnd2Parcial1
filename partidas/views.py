from rest_framework import viewsets, permissions

from .models import Partida
from .serializers import PartidaSerializer
from .tracker_mixin import TrackerMixin


class PartidaViewSet(TrackerMixin, viewsets.ModelViewSet):
    serializer_class = PartidaSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Partida.objects.filter(usuario=self.request.user)

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)