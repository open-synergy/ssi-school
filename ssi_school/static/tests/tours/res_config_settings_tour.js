// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school.res_config_settings_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/res_config_settings/01-configure-teacher-job-families.md
    //
    // The tour picks one teacher job family and saves. Saving reloads the
    // page; the last step asserts the chosen job family is still shown.
    tour.register(
        "ssi_school_res_config_settings_configure_teacher_job_families",
        {
            test: true,
            url: "/web",
        },
        [
            // -- Flow 1 -- Open the School > Configuration > Settings menu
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
                content: "Open the Settings menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.res_config_settings_menu"]',
            },

            // -- Flow 2 -- The General Settings screen opens on the School
            //              section
            {
                content: "School settings section is displayed",
                trigger: ".app_settings_block[data-key='ssi_school']",
                extra_trigger: ".o_form_view",
                run: function () {
                    // Assertion only.
                },
            },

            // -- Flow 3 -- Select a teacher job family
            {
                content: "Type the teacher job family",
                trigger: ".o_field_many2manytags[name='teacher_job_family_ids'] input",
                run: "text TOUR Teacher Family",
            },
            {
                content: "Pick the teacher job family from the dropdown",
                trigger:
                    ".ui-autocomplete:visible .ui-menu-item a:contains(TOUR Teacher Family)",
            },
            {
                content: "The teacher job family tag is shown",
                trigger:
                    ".o_field_many2manytags[name='teacher_job_family_ids'] .badge:contains(TOUR Teacher Family)",
                run: function () {
                    // Assertion only.
                },
            },

            // -- Flow 4 -- Click Save
            {
                content: "Click Save",
                trigger: ".o_form_button_save",
            },

            // -- Post-Condition -- The page reloads and keeps the job family
            {
                content: "The saved teacher job family is shown after reload",
                trigger:
                    ".o_field_many2manytags[name='teacher_job_family_ids'] .badge:contains(TOUR Teacher Family)",
                extra_trigger: ".app_settings_block[data-key='ssi_school']",
                run: function () {
                    // Assertion only.
                },
            },
        ]
    );
});
