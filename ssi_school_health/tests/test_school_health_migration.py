# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import importlib.util
import os

from odoo_yaml_test import YamlTransactionCase

from odoo.modules import get_module_path
from odoo.tests import tagged

MODULE = "ssi_school_health"
VERSION = "14.0.1.4.1"


@tagged("post_install", "-at_install")
class TestSchoolHealthMigration(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the post-migrate script that resyncs student measurements.

    The script of version ``14.0.1.4.1`` copies height, weight and head
    circumference of the linked contact to every student whose stored
    copy differs, and leaves students that are already correct alone.
    """

    def setUp(self):
        """Create the contacts and students used by the tests."""
        super().setUp()
        grade_type = self.env["school_grade_type"].create(
            {"name": "MIG Health Grade Type", "code": "MIGHGT", "sequence": 10}
        )
        self.school = self.env["school"].create(
            {
                "name": "MIG Health School",
                "code": "MIGHSCH",
                "grade_type_id": grade_type.id,
            }
        )
        self.contact = self._create_contact("MIG Health Contact", 150.0)
        self.student = self._create_student("MIGHST1", self.contact)
        self.archived = self._create_student("MIGHST2", self.contact)
        self.archived.write({"active": False})
        self.ok_contact = self._create_contact("MIG Health OK Contact", 120.0)
        self.ok_student = self._create_student("MIGHST3", self.ok_contact)

    def _create_contact(self, name, height):
        """Create a contact with one measurement of each kind.

        :param name: name of the contact
        :param height: height recorded; weight and head circumference
            are derived from it
        :return: the created ``res.partner`` record
        """
        return self.env["res.partner"].create(
            {
                "name": name,
                "height_ids": [(0, 0, {"date": "2026-01-01", "value": height})],
                "weight_ids": [
                    (0, 0, {"date": "2026-01-01", "value": height / 4.0}),
                ],
                "head_circumference_ids": [
                    (0, 0, {"date": "2026-01-01", "value": height / 3.0}),
                ],
            }
        )

    def _create_student(self, code, contact):
        """Create a student linked to ``contact``.

        :param code: student code
        :param contact: the linked contact
        :return: the created ``school_student`` record
        """
        return self.env["school_student"].create(
            {
                "name": "Student %s" % code,
                "code": code,
                "contact_id": contact.id,
                "school_id": self.school.id,
            }
        )

    def _load_script(self):
        """Load ``post-migrate.py`` of the target version from disk.

        :return: the loaded script module exposing ``migrate``
        """
        path = os.path.join(
            get_module_path(MODULE),
            "migrations",
            VERSION,
            "post-migrate.py",
        )
        spec = importlib.util.spec_from_file_location("post_migrate_health", path)
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        return script

    def _plant(self, student, values):
        """Write wrong copies straight to the database.

        :param student: the student to corrupt
        :param values: tuple ``(height, weight, head_circumference)``
        :return: None
        """
        self.env["res.partner"].flush()
        self.env["school_student"].flush()
        self.env.cr.execute(
            "UPDATE school_student SET height = %s, weight = %s, "
            "head_circumference = %s WHERE id = %s",
            values + (student.id,),
        )
        self.env["school_student"].invalidate_cache()

    def _read(self, student):
        """Read the stored copies straight from the database.

        :param student: the student to read
        :return: tuple ``(height, weight, head_circumference)``
        """
        self.env.cr.execute(
            "SELECT height, weight, head_circumference FROM school_student "
            "WHERE id = %s",
            (student.id,),
        )
        return self.env.cr.fetchone()

    def _read_write_date(self, student):
        """Read ``write_date`` of a student straight from the database.

        :param student: the student to read
        :return: the stored ``write_date``
        """
        self.env.cr.execute(
            "SELECT write_date FROM school_student WHERE id = %s",
            (student.id,),
        )
        return self.env.cr.fetchone()[0]

    def test_post_migrate_resyncs_students(self):
        """Resync wrong copies, idempotently, and keep correct rows.

        Pure Python test (``P10``, ``L-11``): the migration script has to
        be imported from its file, which ``EVAL:`` cannot do, and the
        wrong values must be planted with SQL because the ORM would
        immediately correct them.
        """
        expected = (150.0, 37.5, 50.0)
        self._plant(self.student, (140.0, 30.5, 48.5))
        self._plant(self.archived, (1.0, 2.0, 3.0))
        ok_before = self._read(self.ok_student)
        ok_write_date = self._read_write_date(self.ok_student)
        self.assertEqual(ok_before, (120.0, 30.0, 40.0))
        script = self._load_script()

        script.migrate(self.env.cr, VERSION)
        self.assertEqual(self._read(self.student), expected)
        self.assertEqual(self._read(self.archived), expected)
        self.assertEqual(self._read(self.ok_student), ok_before)
        self.assertEqual(self._read_write_date(self.ok_student), ok_write_date)

        script.migrate(self.env.cr, VERSION)
        self.assertEqual(self._read(self.student), expected)
        self.assertEqual(self._read(self.archived), expected)
        self.assertEqual(self._read(self.ok_student), ok_before)

    def test_contact_change_still_propagates(self):
        """Keep new measurements flowing to the student after migration.

        Pure Python test (``P10``, ``L-11``): runs after the script,
        which is loaded from its file.
        """
        self._plant(self.student, (140.0, 30.5, 48.5))
        script = self._load_script()
        script.migrate(self.env.cr, VERSION)
        self.contact.write(
            {"height_ids": [(0, 0, {"date": "2026-06-01", "value": 160.0})]}
        )
        self.assertEqual(self._read_after_flush(self.student)[0], 160.0)

    def _read_after_flush(self, student):
        """Flush pending writes, then read the stored copies.

        :param student: the student to read
        :return: tuple ``(height, weight, head_circumference)``
        """
        self.env["res.partner"].flush()
        self.env["school_student"].flush()
        return self._read(student)
