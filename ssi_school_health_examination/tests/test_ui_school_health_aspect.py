# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolHealthAspect(HttpSavepointCase):
    """Tour tests for the ``school_health_aspect`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the aspects, report type, and prerequisites of the tours.

        ``base.user_admin`` belongs to the ``Health Aspect`` group through
        the group definition, so no extra grant is needed for the menu.
        """
        super().setUpClass()
        aspect = cls.env["school_health_aspect"]
        cls.aspect_edit = aspect.create({"name": "TOUR HA Edit", "code": "TOURHAED"})
        cls.aspect_delete = aspect.create(
            {"name": "TOUR HA Delete", "code": "TOURHADL"}
        )
        cls.aspect_deactivate = aspect.create(
            {"name": "TOUR HA Deactivate", "code": "TOURHADE"}
        )
        cls.aspect_activate = aspect.create(
            {"name": "TOUR HA Activate", "code": "TOURHAAC", "active": False}
        )
        cls.aspect_print = aspect.create({"name": "TOUR HA Print", "code": "TOURHAPR"})
        # Config Pre-Condition of 06-print.md: a report type for the model.
        report = cls.env["ir.actions.report"].create(
            {
                "name": "TOUR Health Aspect Report",
                "model": "school_health_aspect",
                "report_type": "qweb-pdf",
                "report_name": "ssi_school_health_examination.tour_aspect_report",
            }
        )
        cls.env["print_document_type"].create(
            {
                "name": "TOUR HA Print Type",
                "model_id": cls.env["ir.model"]._get_id("school_health_aspect"),
                "report_ids": [(6, 0, [report.id])],
            }
        )

    def test_create(self):
        """Run the create tour for ``school_health_aspect``.

        IK: docs/school_health_aspect/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_aspect_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for ``school_health_aspect``.

        IK: docs/school_health_aspect/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_aspect_edit",
            login="admin",
        )

    def test_delete(self):
        """Run the delete tour for ``school_health_aspect``.

        IK: docs/school_health_aspect/03-delete.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_aspect_delete",
            login="admin",
        )

    def test_deactivate(self):
        """Run the deactivate tour for ``school_health_aspect``.

        IK: docs/school_health_aspect/04-deactivate.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_aspect_deactivate",
            login="admin",
        )

    def test_activate(self):
        """Run the activate tour for ``school_health_aspect``.

        IK: docs/school_health_aspect/05-activate.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_aspect_activate",
            login="admin",
        )

    def test_print(self):
        """Open the Print wizard, then close it, without printing.

        IK: docs/school_health_aspect/06-print.md

        Boundary: the tour only proves the ``Select Report To Print``
        wizard opens, because the resulting report action is an
        ``ir.actions.act_url`` download with no DOM finished signal.
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_aspect_print",
            login="admin",
        )
