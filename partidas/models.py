from django.conf import settings
from django.db import models


class Partida(models.Model):
    # Por ahora solo Skyward Sword. Para agregar juegos después,
    # basta con añadir una tupla más a esta lista.
    JUEGOS = [
        ('ss', 'Skyward Sword'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='partidas',
    )
    nombre = models.CharField(max_length=100)
    juego = models.CharField(max_length=3, choices=JUEGOS, default='ss', editable=False)
    # Tiempo de juego acumulado (cronómetro del tracker). Nunca disminuye.
    tiempo_segundos = models.PositiveIntegerField(default=0)
    # Si el cronómetro quedó en pausa al salir (se restaura al volver a abrir la partida)
    cronometro_pausado = models.BooleanField(default=False)
    # Partida terminada: queda en solo lectura y con el tiempo final congelado
    terminada = models.BooleanField(default=False)
    fecha_termino = models.DateTimeField(null=True, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.nombre} ({self.get_juego_display()})'

    class Meta:
        ordering = ['-fecha_actualizacion']
        verbose_name = 'Partida'
        verbose_name_plural = 'Partidas'


class Categoria(models.Model):
    juego = models.CharField(max_length=3, choices=Partida.JUEGOS, default='ss', editable=False)
    nombre = models.CharField(max_length=100)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['orden']

    def __str__(self):
        return f'{self.get_juego_display()} - {self.nombre}'


class Item(models.Model):
    TIPOS = [
        ('simple', 'Se tiene o no se tiene'),
        ('mejora', 'Mejora por niveles'),
        ('contador', 'Contador'),
    ]

    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name='items')
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    # simple y contador usan este ícono; las mejoras usan el de cada nivel
    icono = models.CharField(max_length=100, blank=True)
    tipo = models.CharField(max_length=10, choices=TIPOS, default='simple')
    # simple: 1 | mejora: número de niveles | contador: tope de la cuenta
    maximo = models.PositiveSmallIntegerField(default=1)
    orden = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['categoria__orden', 'orden']

    def __str__(self):
        return self.nombre


class NivelItem(models.Model):
    """Un nivel de una mejora (ej. Beetle -> Hook Beetle -> Quick Beetle)."""
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='niveles')
    nivel = models.PositiveSmallIntegerField()
    nombre = models.CharField(max_length=150)
    icono = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['nivel']
        unique_together = ('item', 'nivel')

    def __str__(self):
        return f'{self.item.nombre} - nivel {self.nivel}: {self.nombre}'


class ProgresoPartida(models.Model):
    """Estado de un ítem en una partida.
    cantidad = 0/1 (simple), nivel actual (mejora) o cuenta (contador)."""
    partida = models.ForeignKey(Partida, on_delete=models.CASCADE, related_name='progreso')
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    cantidad = models.PositiveSmallIntegerField(default=0)

    class Meta:
        unique_together = ('partida', 'item')


class Mazmorra(models.Model):
    juego = models.CharField(max_length=3, choices=Partida.JUEGOS, default='ss', editable=False)
    nombre = models.CharField(max_length=100)
    orden = models.PositiveIntegerField(default=0)
    llaves_max = models.PositiveSmallIntegerField(default=0)
    tiene_mapa = models.BooleanField(default=True)
    tiene_llave_jefe = models.BooleanField(default=True)
    nombre_llave_jefe = models.CharField(max_length=100, blank=True)
    icono_llave_jefe = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['orden']
        verbose_name_plural = 'mazmorras'

    def __str__(self):
        return self.nombre


class ProgresoMazmorra(models.Model):
    partida = models.ForeignKey(Partida, on_delete=models.CASCADE, related_name='progreso_mazmorras')
    mazmorra = models.ForeignKey(Mazmorra, on_delete=models.CASCADE)
    llaves = models.PositiveSmallIntegerField(default=0)
    mapa = models.BooleanField(default=False)
    llave_jefe = models.BooleanField(default=False)

    class Meta:
        unique_together = ('partida', 'mazmorra')