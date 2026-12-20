// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_health_examination.res_partner_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/res_partner/01-create.md (E1 delta -- Additional Fields)
    tour.register(
        "ssi_school_health_examination_res_partner_create",
        {
            test: true,
            url: "/web",
        },
        [
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the Contacts app",
                trigger: '.o_app[data-menu-xmlid="contacts.menu_contacts"]',
            },
            {
                content: "Contacts kanban view is displayed",
                trigger: ".o_control_panel .breadcrumb-item.active:contains(Contacts)",
                extra_trigger: ".o_kanban_view",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Click Create",
                trigger: ".o-kanban-button-new",
                extra_trigger: ".o_kanban_view",
            },
            {
                content: "Form is open in edit mode",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Select Individual contact type",
                trigger:
                    ".o_field_widget[name='company_type'] .o_radio_item:contains(Individual) input",
                extra_trigger: ".o_form_view.o_form_editable",
            },
            {
                content: "Open the Body Measurements tab",
                trigger: ".o_notebook .nav-link:contains(Body Measurements)",
            },
            {
                content: "height_ids list is read-only",
                trigger:
                    ".o_field_widget[name='height_ids']:not(:has(.o_field_x2many_list_row_add))",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "weight_ids list is read-only",
                trigger:
                    ".o_field_widget[name='weight_ids']:not(:has(.o_field_x2many_list_row_add))",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "head_circumference_ids list is read-only",
                trigger:
                    ".o_field_widget[name='head_circumference_ids']:not(:has(.o_field_x2many_list_row_add))",
                run: function () {
                    // Assertion only.
                },
            },
            {
                content: "Allergies list still has its Add a line control",
                trigger:
                    ".o_field_widget[name='allergy_ids'] .o_field_x2many_list_row_add a",
                run: function () {
                    // Assertion only.
                },
            },
        ]
    );
});
