# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest.mock import patch

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolRecordNames(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover display names and the deduction hooks of payment terms."""

    def setUp(self):
        """Create a draft enrollment with one payment term and detail."""
        super().setUp()
        grade_type = self.env["school_grade_type"].create(
            {"name": "NMS Grade Type", "code": "NMSGT"}
        )
        year = self.env["school_academic_year"].create(
            {
                "name": "NMS Year",
                "code": "NMSAY",
                "date_start": "2033-07-01",
                "date_end": "2034-06-30",
            }
        )
        term = self.env["school_academic_term"].create(
            {
                "name": "NMS Semester",
                "code": "NMSSM",
                "date_start": "2033-07-01",
                "date_end": "2034-06-30",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        school = self.env["school"].create(
            {"name": "NMS School", "code": "NMSSC", "grade_type_id": grade_type.id}
        )
        grade = self.env["school_grade"].create(
            {"name": "NMS Grade", "code": "NMSG", "type_id": grade_type.id}
        )
        grade_class = self.env["school_grade_class"].create(
            {
                "name": "NMS Class",
                "code": "NMSCL",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        contact = self.env["res.partner"].create({"name": "NMS Contact"})
        student = self.env["school_student"].create(
            {
                "name": "NMS Student",
                "code": "NMSST",
                "contact_id": contact.id,
                "school_id": school.id,
            }
        )
        self.enrollment = self.env["school_enrollment"].create(
            {
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
                "student_id": student.id,
                "currency_id": self.env.company.currency_id.id,
            }
        )
        self.payment_term = self.env["school_enrollment_payment_term"].create(
            {"enrollment_id": self.enrollment.id, "name": "NMS Term Alpha"}
        )
        revenue = self.env.ref("account.data_account_type_revenue")
        account = self.env["account.account"].create(
            {"name": "NMS Income", "code": "NMSINC", "user_type_id": revenue.id}
        )
        self.product = self.env["product.product"].create(
            {"name": "NMS Tuition Product", "type": "service"}
        )
        self.env["school_enrollment_payment_term_detail"].create(
            {
                "term_id": self.payment_term.id,
                "product_id": self.product.id,
                "name": "NMS Fee",
                "account_id": account.id,
                "uom_quantity": 1.0,
                "uom_id": self.env.ref("uom.product_uom_unit").id,
                "price_unit": 500000.0,
            }
        )
        employee = self.env["hr.employee"].create({"name": "NMS Teacher Person"})
        self.teacher = self.env["school_teacher"].create(
            {"name": "NMS Teacher", "code": "NMSTC", "employee_id": employee.id}
        )
        homeroom = self.env["school_homeroom"].create(
            {
                "date": "2033-07-01",
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
            }
        )
        self.history = self.env["school_homeroom_teacher_history"].create(
            {
                "homeroom_id": homeroom.id,
                "teacher_id": self.teacher.id,
                "date_start": "2033-07-01",
            }
        )
        self.env["base"].flush()

    def test_name_search(self):
        """Find the three records by their display name.

        P1 (L-01): the scenario needs the value returned by
        ``name_search``, which ``action: call`` discards.
        """
        summary = self.enrollment.product_summary_ids
        analysis = self.env["school_enrollment_fee_analysis"].search(
            [("term_id", "=", self.payment_term.id)]
        )
        cases = (
            (summary, "NMS Tuition"),
            (analysis, "NMS Term Al"),
            (self.history, "NMS Teach"),
        )
        for record, text in cases:
            model = self.env[record._name]
            found = [item[0] for item in model.name_search(text)]
            self.assertIn(record.id, found)
            self.assertEqual(model.name_search("ZZZ no match"), [])

    def test_enrollment_has_no_deduction_hook(self):
        """Keep the deduction hooks on the payment term only.

        P1 (L-01): the assertion targets the class of a model, which
        no YAML action can inspect.
        """
        enrollment = self.env["school_enrollment"]
        self.assertFalse(hasattr(enrollment, "_get_amount_deduction"))
        self.assertFalse(hasattr(enrollment, "_get_amount_deducted"))

    def test_header_sums_patched_term_hooks(self):
        """Sum the deduction of the term hooks into the enrollment.

        P6 (L-15): the scenario patches the extension hooks of
        ``school_enrollment_payment_term``.
        """
        second = self.env["school_enrollment_payment_term"].create(
            {"enrollment_id": self.enrollment.id, "name": "NMS Term Beta"}
        )
        terms = self.payment_term | second
        term_class = type(terms)
        with patch.object(
            term_class, "_get_amount_deduction", lambda record: 100.0
        ), patch.object(term_class, "_get_amount_deducted", lambda record: 40.0):
            self.env.add_to_compute(terms._fields["amount_deduction"], terms)
            terms.flush()
            self.env.add_to_compute(
                self.enrollment._fields["amount_deduction"], self.enrollment
            )
            self.enrollment.flush()
        self.assertEqual(self.enrollment.amount_deduction, 200.0)
        self.assertEqual(self.enrollment.amount_deducted, 80.0)
        self.assertEqual(self.enrollment.amount_deduction_pending, 120.0)
        self.assertEqual(
            self.enrollment.amount_net, self.enrollment.amount_total - 200.0
        )
