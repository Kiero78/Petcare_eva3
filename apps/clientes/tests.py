from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from apps.clientes.management.commands.seed_data import Command
from apps.clientes.models import Mascota, Raza


class SeedDataPhotoTests(SimpleTestCase):
    def test_asigna_foto_usando_slug_de_la_raza(self):
        with TemporaryDirectory() as temporary_directory:
            base_dir = Path(temporary_directory)
            image_path = base_dir / 'media' / 'mascotas' / 'razas' / 'pastor-aleman.jpg'
            image_path.parent.mkdir(parents=True)
            image_path.write_bytes(b'test image')

            with override_settings(BASE_DIR=base_dir):
                mascota = Mascota(raza=Raza(nombre='Pastor Alemán'))
                with patch(
                    'apps.clientes.management.commands.seed_data.default_storage'
                ) as storage, patch.object(Mascota, 'save') as save:
                    storage.exists.return_value = True

                    self.assertTrue(Command()._asignar_foto_por_raza(mascota))

            self.assertEqual(mascota.foto.name, 'mascotas/razas/pastor-aleman.jpg')
            save.assert_called_once_with(update_fields=['foto'])
