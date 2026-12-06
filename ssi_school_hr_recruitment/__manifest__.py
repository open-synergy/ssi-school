# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "School + HR Recruitment",
    "version": "14.0.1.0.2",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "contributors": [
        "Andhitia Rama <andhitia.r@gmail.com>",
    ],
    "license": "AGPL-3",
    "installable": True,
    "application": False,
    "depends": [
        "ssi_school",
        "ssi_hr_recruitment",
        "web_tour",
    ],
    "data": [
        "views/recruitment_reason_duration_views.xml",
        "views/recruitment_vacancy_views.xml",
        "views/assets.xml",
    ],
    "demo": [],
}
