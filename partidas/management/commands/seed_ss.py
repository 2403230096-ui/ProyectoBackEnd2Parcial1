"""
Carga el catálogo de Skyward Sword.
Uso: python manage.py seed_ss   (se puede ejecutar varias veces)

Formatos:
  MEJORAS:     (línea, [(nivel 1, archivo), (nivel 2, archivo), ...])
  SIMPLES:     (nombre, archivo)
  CONTADORES:  (nombre, archivo)
  MAZMORRAS:   (nombre, llaves pequeñas, nombre llave del jefe, archivo llave del jefe)

Las imágenes deben estar en public/items/ (incluidas las de Dungeons/).
"""
from django.core.management.base import BaseCommand

from partidas.models import Categoria, Item, Mazmorra, NivelItem

# Orden en que se muestran las categorías
ORDEN_CATEGORIAS = [
    'Equipo', 'Objetos', 'Mejoras de capacidad', 'Canciones',
    'Objetos de misión', 'Insectos', 'Tesoros',
]

# Clic izquierdo = siguiente nivel, clic derecho = nivel anterior
MEJORAS = {
    'Equipo': [
        ('Sword', [
            ('Practice Sword', 'SS_Practice_Sword_Icon.png'),
            ('Goddess Sword', 'SS_Goddess_Sword_Icon.png'),
            ('Goddess Longsword', 'SS_Goddess_Longsword_Icon.png'),
            ('Goddess White Sword', 'SS_Goddess_White_Sword_Icon.png'),
            ('Master Sword', 'SS_Master_Sword_Icon.png'),
            ('True Master Sword', 'SS_True_Master_Sword_Icon.png'),
        ]),
        ('Wooden Shield', [
            ('Wooden Shield', 'SS_Wooden_Shield_Icon.png'),
            ('Banded Shield', 'SS_Banded_Shield_Icon.png'),
            ('Braced Shield', 'SS_Braced_Shield_Icon.png'),
        ]),
        ('Iron Shield', [
            ('Iron Shield', 'SS_Iron_Shield_Icon.png'),
            ('Reinforced Shield', 'SS_Reinforced_Shield_Icon.png'),
            ('Fortified Shield', 'SS_Fortified_Shield_Icon.png'),
        ]),
        ('Sacred Shield', [
            ('Sacred Shield', 'SS_Sacred_Shield_Icon.png'),
            ('Divine Shield', 'SS_Divine_Shield_Icon.png'),
            ('Goddess Shield', 'SS_Goddess_Shield_Icon.png'),
        ]),
        ('Beetle', [
            ('Beetle', 'SS_Beetle_Icon.png'),
            ('Hook Beetle', 'SS_Hook_Beetle_Icon.png'),
            ('Quick Beetle', 'SS_Quick_Beetle_Icon.png'),
            ('Tough Beetle', 'SS_Tough_Beetle_Icon.png'),
        ]),
        ('Bug Net', [
            ('Bug Net', 'SS_Bug_Net_Icon.png'),
            ('Big Bug Net', 'SS_Big_Bug_Net_Icon.png'),
        ]),
        ('Slingshot', [
            ('Slingshot', 'SS_Slingshot_Icon.png'),
            ('Scattershot', 'SS_Scattershot_Icon.png'),
        ]),
        ('Bow', [
            ('Bow', 'SS_Bow_Icon.png'),
            ('Iron Bow', 'SS_Iron_Bow_Icon.png'),
            ('Sacred Bow', 'SS_Sacred_Bow_Icon.png'),
        ]),
        ('Mitts', [
            ('Digging Mitts', 'SS_Digging_Mitts_Icon.png'),
            ('Mogma Mitts', 'SS_Mogma_Mitts_Icon.png'),
        ]),
    ],
    'Mejoras de capacidad': [
        ('Wallet', [
            ('Small Wallet', 'SS_Small_Wallet_Icon.png'),
            ('Medium Wallet', 'SS_Medium_Wallet_Icon.png'),
            ('Big Wallet', 'SS_Big_Wallet_Icon.png'),
            ('Giant Wallet', 'SS_Giant_Wallet_Icon.png'),
            ('Tycoon Wallet', 'SS_Tycoon_Wallet_Icon.png'),
        ]),
        ('Bomb Bag', [
            ('Small Bomb Bag', 'SS_Small_Bomb_Bag_Icon.png'),
            ('Medium Bomb Bag', 'SS_Medium_Bomb_Bag_Icon.png'),
            ('Large Bomb Bag', 'SS_Large_Bomb_Bag_Icon.png'),
        ]),
        ('Quiver', [
            ('Small Quiver', 'SS_Small_Quiver_Icon.png'),
            ('Medium Quiver', 'SS_Medium_Quiver_Icon.png'),
            ('Large Quiver', 'SS_Large_Quiver_Icon.png'),
        ]),
        ('Seed Satchel', [
            ('Small Seed Satchel', 'SS_Small_Seed_Satchel_Icon.png'),
            ('Medium Seed Satchel', 'SS_Medium_Seed_Satchel_Icon.png'),
            ('Large Seed Satchel', 'SS_Large_Seed_Satchel_Icon.png'),
        ]),
    ],
}

SIMPLES = {
    'Equipo': [
        ('Hylian Shield', 'SS_Hylian_Shield_Icon.png'),
    ],
    'Objetos': [
        ('Gust Bellows', 'SS_Gust_Bellows_Icon.png'),
        ('Whip', 'SS_Whip_Icon.png'),
        ('Clawshots', 'SS_Clawshots_Icon.png'),
        ("Goddess's Harp", "SS_Goddess's_Harp_Icon.png"),
        ('Sailcloth', 'SS_Sailcloth_Icon.png'),
        ('Bomb', 'SS_Bomb_Icon.png'),
        ("Water Dragon's Scale", "SS_Water_Dragon's_Scale_Icon.png"),
        ('Fireshield Earrings', 'SS_Fireshield_Earrings_Icon.png'),
    ],
    'Canciones': [
        ('Ballad of the Goddess', 'SS_Ballad_of_the_Goddess_Sprite.png'),
        ("Farore's Courage", "SS_Farore's_Courage_Sprite.png"),
        ("Nayru's Wisdom", "SS_Nayru's_Wisdom_Sprite.png"),
        ("Din's Power", "SS_Din's_Power_Sprite.png"),
        ('Song of the Hero', 'SS_Song_of_the_Hero_Sprite.png'),
    ],
    'Objetos de misión': [
        ('Ancient Tablet', 'SS_Ancient_Tablet_Icon.png'),
        ('Stone of Trials', 'SS_Stone_of_Trials_Icon.png'),
        ('Triforce Piece', 'SS_Triforce_Piece_Icon.png'),
    ],
}

# Se muestran como tabla con contador (tope de 99)
CONTADORES = {
    'Insectos': [
        ('Deku Hornet', 'SS_Deku_Hornet_Icon.png'),
        ('Skyloft Mantis', 'SS_Skyloft_Mantis_Icon.png'),
        ('Woodland Rhino Beetle', 'SS_Woodland_Rhino_Beetle_Icon.png'),
        ('Sand Cicada', 'SS_Sand_Cicada_Icon.png'),
        ('Volcanic Ladybug', 'SS_Volcanic_Ladybug_Icon.png'),
        ('Blessed Butterfly', 'SS_Blessed_Butterfly_Icon.png'),
        ('Lanayru Ant', 'SS_Lanayru_Ant_Icon.png'),
        ('Eldin Roller', 'SS_Eldin_Roller_Icon.png'),
        ('Gerudo Dragonfly', 'SS_Gerudo_Dragonfly_Icon.png'),
        ('Faron Grasshopper', 'SS_Faron_Grasshopper_Icon.png'),
        ('Sky Stag Beetle', 'SS_Sky_Stag_Beetle_Icon.png'),
        ('Starry Firefly', 'SS_Starry_Firefly_Icon.png'),
    ],
    'Tesoros': [
        ('Amber Relic', 'SS_Amber_Relic_Icon.png'),
        ('Ancient Flower', 'SS_Ancient_Flower_Icon.png'),
        ('Bird Feather', 'SS_Bird_Feather_Icon.png'),
        ('Blue Bird Feather', 'SS_Blue_Bird_Feather_Icon.png'),
        ('Dusk Relic', 'SS_Dusk_Relic_Icon.png'),
        ('Eldin Ore', 'SS_Eldin_Ore_Icon.png'),
        ('Evil Crystal', 'SS_Evil_Crystal_Icon.png'),
        ('Golden Skull', 'SS_Golden_Skull_Icon.png'),
        ('Goddess Plume', 'SS_Goddess_Plume_Icon.png'),
        ('Hornet Larvae', 'SS_Hornet_Larvae_Icon.png'),
        ('Jelly Blob', 'SS_Jelly_Blob_Icon.png'),
        ('Lizard Tail', 'SS_Lizard_Tail_Icon.png'),
        ('Monster Claw', 'SS_Monster_Claw_Icon.png'),
        ('Monster Horn', 'SS_Monster_Horn_Icon.png'),
        ('Ornamental Skull', 'SS_Ornamental_Skull_Icon.png'),
        ('Tumbleweed', 'SS_Tumbleweed_Icon.png'),
    ],
}

# Llave del jefe: en Skyward Sword es una escultura distinta por mazmorra.
# Sky Keep no tiene llave del jefe (None).
# Llaves pequeñas: confirmadas Skyview 2, Lanayru Mining Facility 1,
# Ancient Cistern 2 y Earth Temple 0; verifica Sandship, Fire Sanctuary y Sky Keep.
MAZMORRAS = [
    ('Skyview Temple', 2, 'Golden Carving', 'SS_Golden_Carving_Icon.png'),
    ('Earth Temple', 0, 'Dragon Sculpture', 'SS_Dragon_Sculpture_Icon.png'),
    ('Lanayru Mining Facility', 1, 'Ancient Circuit', 'SS_Ancient_Circuit_Icon.png'),
    ('Ancient Cistern', 2, 'Blessed Idol', 'SS_Blessed_Idol_Icon.png'),
    ('Sandship', 2, 'Squid Carving', 'SS_Squid_Carving_Icon.png'),
    ('Fire Sanctuary', 2, 'Mysterious Crystals', 'SS_Mysterious_Crystals_Icon.png'),
    ('Sky Keep', 1, None, None),
]


class Command(BaseCommand):
    help = 'Carga el catálogo de Skyward Sword (mejoras, objetos, contadores y mazmorras)'

    def handle(self, *args, **options):
        validos = set()  # (categoría, nombre) que deben existir

        def categoria(nombre):
            cat, _ = Categoria.objects.update_or_create(
                nombre=nombre, defaults={'orden': ORDEN_CATEGORIAS.index(nombre) + 1}
            )
            return cat

        contador_orden = {}

        def siguiente_orden(nombre_cat):
            contador_orden[nombre_cat] = contador_orden.get(nombre_cat, 0) + 1
            return contador_orden[nombre_cat]

        # 1. Mejoras por niveles
        for nombre_cat, lineas in MEJORAS.items():
            cat = categoria(nombre_cat)
            for linea, niveles in lineas:
                item, _ = Item.objects.update_or_create(
                    categoria=cat, nombre=linea,
                    defaults={'tipo': 'mejora', 'maximo': len(niveles), 'icono': '',
                              'orden': siguiente_orden(nombre_cat)},
                )
                for n, (nombre_nivel, icono) in enumerate(niveles, start=1):
                    NivelItem.objects.update_or_create(
                        item=item, nivel=n,
                        defaults={'nombre': nombre_nivel, 'icono': icono},
                    )
                item.niveles.filter(nivel__gt=len(niveles)).delete()
                validos.add((nombre_cat, linea))

        # 2. Objetos simples
        for nombre_cat, items in SIMPLES.items():
            cat = categoria(nombre_cat)
            for nombre, icono in items:
                Item.objects.update_or_create(
                    categoria=cat, nombre=nombre,
                    defaults={'tipo': 'simple', 'maximo': 1, 'icono': icono,
                              'orden': siguiente_orden(nombre_cat)},
                )
                validos.add((nombre_cat, nombre))

        # 3. Contadores (insectos y tesoros)
        for nombre_cat, items in CONTADORES.items():
            cat = categoria(nombre_cat)
            for nombre, icono in items:
                Item.objects.update_or_create(
                    categoria=cat, nombre=nombre,
                    defaults={'tipo': 'contador', 'maximo': 99, 'icono': icono,
                              'orden': siguiente_orden(nombre_cat)},
                )
                validos.add((nombre_cat, nombre))

        # 4. Limpiar ítems que ya no están en el catálogo (borra también su progreso)
        for item in Item.objects.select_related('categoria'):
            if (item.categoria.nombre, item.nombre) not in validos:
                item.delete()
        Categoria.objects.filter(items__isnull=True).delete()

        # 5. Mazmorras
        nombres_maz = []
        for orden, (nombre, llaves, nombre_jefe, icono_jefe) in enumerate(MAZMORRAS, start=1):
            Mazmorra.objects.update_or_create(
                nombre=nombre,
                defaults={
                    'orden': orden,
                    'llaves_max': llaves,
                    'tiene_mapa': True,
                    'tiene_llave_jefe': nombre_jefe is not None,
                    'nombre_llave_jefe': nombre_jefe or '',
                    'icono_llave_jefe': icono_jefe or '',
                },
            )
            nombres_maz.append(nombre)
        Mazmorra.objects.exclude(nombre__in=nombres_maz).delete()

        self.stdout.write(self.style.SUCCESS(
            f'Catálogo cargado: {Categoria.objects.count()} categorías, '
            f'{Item.objects.count()} ítems, {Mazmorra.objects.count()} mazmorras.'
        ))