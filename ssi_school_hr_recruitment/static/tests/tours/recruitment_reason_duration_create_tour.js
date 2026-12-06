// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_school_hr_recruitment.recruitment_reason_duration_create_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/recruitment_reason_duration/01-create.md
        tour.register(
            "ssi_school_hr_recruitment_recruitment_reason_duration_create",
            {
                test: true,
                url: "/web",
            },
            [
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the Human Resource app",
                    trigger:
                        '.o_app[data-menu-xmlid="ssi_hr.menu_root_human_resource"]',
                },
                {
                    content: "Open the Configuration menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_hr.menu_human_resource_configuration"]',
                },
                {
                    content: "Open the Recruitment Durations menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_hr_recruitment.recruitment_reason_duration_menu"]',
                },
                {
                    content: "Recruitment Durations list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Recruitment Durations)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                {
                    content: "Click Create",
                    trigger: ".o_list_button_add",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Teacher field is displayed on the form",
                    trigger:
                        ".o_form_view.o_form_editable .o_form_label:contains(Teacher)",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                {
                    content: "Select the Reason Category",
                    trigger: ".o_field_many2one[name='reason_category_id'] input",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text TOUR SRR CREATE",
                },
                {
                    content: "Pick the Reason Category from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR SRR CREATE)",
                    in_modal: false,
                },
                {
                    content: "Check Teacher",
                    trigger: ".o_field_boolean[name='is_teacher'] input",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                {
                    content: "Teacher is checked",
                    trigger: ".o_field_boolean[name='is_teacher'] input:checked",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
                {
                    content: "Fill in the Duration",
                    trigger: ".o_field_widget[name='duration']",
                    extra_trigger: ".o_form_view.o_form_editable",
                    run: "text 45",
                },
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                {
                    content: "Record is saved with Teacher checked",
                    trigger:
                        ".o_form_view.o_form_readonly .o_field_boolean[name='is_teacher'] input:checked",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },
            ]
        );
    }
);
