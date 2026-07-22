import csv
import tempfile
import unittest
from pathlib import Path

from job_tracker.models import Application
from job_tracker.services import (
    add_application,
    delete_application,
    export_csv,
    get_application,
    list_applications,
    statistics,
    update_application,
)


class ServicesTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_add_and_get_application(self):
        application_id = add_application(
            Application("Empresa A", "Estágio Python", "Passo Fundo"), self.db_path
        )
        saved = get_application(application_id, self.db_path)
        self.assertIsNotNone(saved)
        self.assertEqual(saved["empresa"], "Empresa A")
        self.assertEqual(saved["status"], "encontrada")

    def test_validation_requires_company_and_role(self):
        with self.assertRaises(ValueError):
            add_application(Application("", ""), self.db_path)

    def test_filter_and_search(self):
        add_application(Application("Alpha", "Suporte", status="aplicada"), self.db_path)
        add_application(Application("Beta", "Desenvolvimento"), self.db_path)
        filtered = list_applications(self.db_path, status="aplicada")
        searched = list_applications(self.db_path, search="Desenvolvimento")
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["empresa"], "Alpha")
        self.assertEqual(searched[0]["empresa"], "Beta")

    def test_update_and_statistics(self):
        application_id = add_application(Application("Alpha", "QA"), self.db_path)
        changed = update_application(application_id, self.db_path, status="entrevista")
        values = statistics(self.db_path)
        self.assertTrue(changed)
        self.assertEqual(values["entrevista"], 1)
        self.assertEqual(values["total"], 1)

    def test_delete(self):
        application_id = add_application(Application("Alpha", "QA"), self.db_path)
        self.assertTrue(delete_application(application_id, self.db_path))
        self.assertIsNone(get_application(application_id, self.db_path))

    def test_export_csv(self):
        add_application(Application("Alpha", "QA"), self.db_path)
        output = Path(self.temp_dir.name) / "candidaturas.csv"
        total = export_csv(output, self.db_path)
        self.assertEqual(total, 1)
        with output.open(encoding="utf-8-sig") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(rows[0]["empresa"], "Alpha")


if __name__ == "__main__":
    unittest.main()
