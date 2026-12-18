// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school.school_homeroom_teacher_change_reason_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/school_homeroom_teacher_change_reason/01-create.md
    tour.register(
        "ssi_school_school_homeroom_teacher_change_reason_create",
        {
            test: true,
            url: "/web",
        },
        [
            // Flow 1 -- Open the School > Configuration > Homeroom > Homeroom
            // Teacher Change Reasons menu. "Configuration" is a level-2
            // dropdown toggle; "Homeroom" is a level-3 grouping header with
            // no data-menu-xmlid of its own, so it is not clicked -- the leaf
            // is reachable directly from the open Configuration dropdown.
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the School app",
                trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
            },
            {
                content: "Open the Configuration menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.menu_school_configuration"]',
            },
            {
                content: "Open the Homeroom Teacher Change Reasons menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.school_homeroom_teacher_change_reason_menu"]',
            },
            {
                content: "Homeroom Teacher Change Reasons list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Homeroom Teacher Change Reasons)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only.
                },
            },

            // Flow 2 -- Click the New button. (14.0: "Create")
            {
                content: "Click New",
                trigger: ".o_list_button_add",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open in edit mode",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only.
                },
            },

            // Flow 3 -- Fill in the required fields: Name, Code.
            {
                content: "Fill the Name",
                trigger: ".o_field_widget[name='name']",
                extra_trigger: ".o_form_view.o_form_editable",
                run: "text TOUR HTC New Reason",
            },
            {
                content: "Fill the Code",
                trigger: ".o_field_widget[name='code']",
                run: "text TOURHTCNEW",
            },

            // Flow 5 -- Click Save.
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },

            // Post-Condition -- a new record is created and active.
            {
                content: "Record is saved",
                trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only.
                },
            },
        ]
    );
});
