# -*- coding: utf-8 -*-
from odoo import models, api, fields

class HseManagerialDashboard(models.TransientModel):
    _name = 'hse.managerial.dashboard'
    _description = 'HSE Managerial Dashboard (Simple)'

    # Field untuk menampung data KPI
    kpi_safe_man_hours = fields.Char(string="Jam Kerja Aman", readonly=True)
    kpi_ltifr = fields.Float(string="LTIFR", readonly=True, digits=(10, 2))
    kpi_severity_rate = fields.Float(string="Severity Rate", readonly=True, digits=(10, 2))

    @api.model
    def open_dashboard(self):
        # 1. Lakukan perhitungan
        total_employees = self.env['hr.employee'].search_count([])
        safe_man_hours = total_employees * 8 * 22 
        start_date = fields.Date.today().replace(day=1)
        lti_incidents = self.env['hse.accident'].search([('incident_type', '=', 'lti'), ('incident_date', '>=', start_date)])
        lti_count = len(lti_incidents)
        total_lost_days = sum(lti_incidents.mapped('lost_work_days'))
        ltifr = (lti_count * 1000000) / safe_man_hours if safe_man_hours else 0
        severity_rate = (total_lost_days * 1000000) / safe_man_hours if safe_man_hours else 0

        # 2. Buat record transient baru
        dashboard = self.create({
            'kpi_safe_man_hours': f"{safe_man_hours:,}",
            'kpi_ltifr': round(ltifr, 2),
            'kpi_severity_rate': round(severity_rate, 2),
        })

        # 3. Kembalikan action untuk menampilkan record tersebut
        return {
            'type': 'ir.actions.act_window',
            'name': 'Dashboard Manajerial',
            'view_mode': 'form',
            'res_model': 'hse.managerial.dashboard',
            'res_id': dashboard.id,
            'target': 'main',
            'view_id': self.env.ref('hse_management.hse_managerial_dashboard_view_form').id,
        }