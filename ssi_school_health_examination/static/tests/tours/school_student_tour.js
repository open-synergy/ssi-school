// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_health_examination.school_student_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // Flow 1 -- Open the School > Students menu. Level-3 grouping menus are dropdown
    // headers without data-menu-xmlid, so they have no step.
    function openStudentList() {
        return [
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the School app",
                trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
            },
            {
                content: "Open the Students menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.school_student_menu"]',
            },
            {
                content: "Students list is displayed",
                trigger: ".o_control_panel .breadcrumb-item.active:contains(Students)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only.
                },
            },
        ];
    }

    // IK: docs/school_student/02-edit.md
    tour.register(
        "ssi_school_health_examination_school_student_edit",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Base Flow 1 -- Open the School > Students menu.
            openStudentList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR STUDENT EXAM EDIT) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click the Edit button",
                    trigger: ".o_form_button_edit",
                },
                {
                    content: "Form is now editable",
                    trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Open the Health tab",
                    trigger: ".o_notebook .nav-link:contains(Health)",
                },
                {
                    content: "Heights list is displayed",
                    trigger: ".o_field_widget[name='height_ids']",
                    run: function () {
                        // Assertion only.
                    },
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
                    content: "Health Examinations list is displayed",
                    trigger: ".o_field_widget[name='health_examination_ids']",
                    run: function () {
                        // Assertion only.
                    },
                },
                // Modified Flow -- open a Health Examinations line. While the
                // dialog is open, triggers are searched inside it.
                {
                    content: "Open the health examination",
                    trigger:
                        ".o_field_widget[name='health_examination_ids'] " +
                        ".o_data_row .o_data_cell:first",
                },
                {
                    content: "Scores are displayed read-only",
                    trigger:
                        ".o_field_widget[name='score_ids']:not(:has(.o_field_x2many_list_row_add)) .o_data_row",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Note is displayed",
                    trigger:
                        ".o_field_widget[name='note']:contains(TOUR SE Examination Note)",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Dialog is read-only, without a Save button",
                    trigger: ".modal-footer:not(:has(.btn-primary))",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Close the dialog",
                    trigger: ".modal-footer .o_form_button_cancel",
                },
                {
                    content: "Student form is displayed again",
                    trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );
});
