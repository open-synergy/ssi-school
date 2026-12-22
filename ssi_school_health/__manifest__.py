# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "School Health",
    "version": "14.0.1.4.2",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "license": "AGPL-3",
    "installable": True,
    "application": True,
    "depends": [
        "ssi_school",
        "ssi_partner_health",
        "web_tour",
    ],
    "data": [
        "security/res_groups/school_student_health.xml",
        "security/ir_model_access/res_partner_student_health.xml",
        "security/ir_model_access/partner_height.xml",
        "security/ir_model_access/partner_weight.xml",
        "security/ir_model_access/partner_head_circumference.xml",
        "security/ir_model_access/partner_allergy.xml",
        "security/ir_model_access/partner_disease_history.xml",
        "security/ir_model_access/partner_medication.xml",
        "security/ir_model_access/partner_health_provider.xml",
        "security/ir_rule/partner_height.xml",
        "security/ir_rule/partner_weight.xml",
        "security/ir_rule/partner_head_circumference.xml",
        "security/ir_rule/partner_allergy.xml",
        "security/ir_rule/partner_disease_history.xml",
        "security/ir_rule/partner_medication.xml",
        "security/ir_rule/partner_health_provider.xml",
        "views/school_student.xml",
        "views/assets.xml",
    ],
    "demo": [],
    "contributors": [
        "Andhitia Rama <andhitia.r@gmail.com>",
    ],
}
