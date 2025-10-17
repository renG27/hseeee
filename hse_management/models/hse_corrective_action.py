# -*- coding: utf-8 -*-
from odoo import models, fields, api

# Class HseCorrectiveActionCostLine tidak berubah
class HseCorrectiveActionCostLine(models.Model):
    _name = 'hse.corrective.action.cost.line'
    _description = 'HSE Corrective Action Cost Line'

    corrective_action_id = fields.Many2one('hse.corrective.action', string='Tindakan Perbaikan Induk', ondelete='cascade')
    cost_type = fields.Selection([('labour', 'Tenaga Kerja'), ('sparepart', 'Suku Cadang'), ('external', 'Jasa Eksternal'), ('other', 'Lain-lain')], string='Jenis Biaya', required=True, default='other')
    product_id = fields.Many2one('product.product', string='Produk / Suku Cadang', domain="[('type', '=', 'product')]")
    qty = fields.Float(string='Kuantitas', default=1.0)
    description = fields.Char(string='Deskripsi', required=True)
    amount = fields.Monetary(string='Jumlah Biaya (Rp)', required=True)
    currency_id = fields.Many2one('res.currency', string='Mata Uang', related='corrective_action_id.currency_id')

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.description = self.product_id.display_name
            self.amount = self.product_id.standard_price * self.qty

    @api.onchange('qty')
    def _onchange_qty(self):
        if self.product_id:
            self.amount = self.product_id.standard_price * self.qty

# Class HseCorrectiveAction yang sudah dibersihkan
class HseCorrectiveAction(models.Model):
    _name = 'hse.corrective.action'
    _description = 'HSE Corrective Action'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name desc'

    # === CORE FIELDS ===
    name = fields.Char(string='Nomor Tindakan', required=True, copy=False, readonly=True, default='Baru')
    state = fields.Selection([('new', 'Baru'), ('in_progress', 'Dikerjakan'), ('done', 'Selesai'), ('cancelled', 'Dibatalkan')], string='Status', default='new', tracking=True)
    description = fields.Text(string='Deskripsi Tindakan', required=True)
    risk_level = fields.Selection([('low', 'Rendah'), ('medium', 'Sedang'), ('high', 'Tinggi')], string='Tingkat Risiko', default='low')
    pic_id = fields.Many2one('hr.employee', string='Penanggung Jawab (PIC)', tracking=True)
    date_deadline = fields.Date(string='Batas Waktu', tracking=True)
    date_closed = fields.Date(string='Tanggal Selesai', readonly=True)
    location_id = fields.Many2one('hse.location', string='Lokasi')
    repair_type = fields.Selection([('internal', 'Internal'), ('external', 'Eksternal')], string='Jenis Perbaikan', default='internal', required=True)
    partner_id = fields.Many2one('res.partner', string='Vendor / Pihak Ketiga')
    external_type = fields.Selection([('warranty', 'Garansi'), ('paid', 'Pembiayaan')], string='Tipe Eksternal')
    cost_line_ids = fields.One2many('hse.corrective.action.cost.line', 'corrective_action_id', string='Rincian Biaya')
    currency_id = fields.Many2one('res.currency', string='Mata Uang', default=lambda self: self.env.company.currency_id)
    total_cost = fields.Monetary(string='Total Biaya', compute='_compute_total_cost', store=True)
    res_model = fields.Char(string='Sumber Dokumen', readonly=True)
    res_id = fields.Integer(string='ID Sumber Dokumen', readonly=True)

    # === OPERATIONAL DASHBOARD FIELDS ===
    kpi_kiosk_reports_count = fields.Integer(compute='_compute_operational_dashboard_data')
    kpi_open_actions_count = fields.Integer(compute='_compute_operational_dashboard_data')
    kpi_overdue_actions_count = fields.Integer(compute='_compute_operational_dashboard_data')

    # === STANDARD METHODS ===
    @api.model
    def create(self, vals):
        if vals.get('name', 'Baru') == 'Baru' and vals.get('name') != 'HSE_DASHBOARD_RECORD':
            vals['name'] = self.env['ir.sequence'].next_by_code('hse.corrective.action') or 'Baru'
        return super(HseCorrectiveAction, self).create(vals)

    def write(self, vals):
        if vals.get('state') == 'done' and not self.date_closed:
            vals['date_closed'] = fields.Date.today()
        return super(HseCorrectiveAction, self).write(vals)

    # === COMPUTE METHODS ===
    @api.depends('cost_line_ids.amount')
    def _compute_total_cost(self):
        for action in self:
            action.total_cost = sum(line.amount for line in action.cost_line_ids)

    def _compute_operational_dashboard_data(self):
        kiosk_reports_count = self.env['hse.kiosk.report'].search_count([('state', '=', 'draft')])
        open_actions_count = self.env['hse.corrective.action'].search_count([('state', 'in', ['new', 'in_progress'])])
        overdue_actions_count = self.env['hse.corrective.action'].search_count([('state', 'in', ['new', 'in_progress']), ('date_deadline', '<', fields.Date.today())])
        for record in self:
            record.kpi_kiosk_reports_count = kiosk_reports_count
            record.kpi_open_actions_count = open_actions_count
            record.kpi_overdue_actions_count = overdue_actions_count
            
    # === DASHBOARD & ACTION METHODS ===
    @api.model
    def get_or_create_dashboard(self):
        dashboard = self.search([('name', '=', 'HSE_DASHBOARD_RECORD')], limit=1)
        if not dashboard:
            dashboard = self.create({'name': 'HSE_DASHBOARD_RECORD', 'description': 'Do not delete. Placeholder for HSE dashboards.'})
        return dashboard, not dashboard

    def action_open_hse_dashboard(self):
        dashboard, created = self.get_or_create_dashboard()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Dashboard Operasional',
            'view_mode': 'form',
            'res_model': 'hse.corrective.action',
            'res_id': dashboard.id,
            'target': 'main',
            'view_id': self.env.ref('hse_management.hse_dashboard_view_form').id,
        }

    def action_open_kiosk_reports(self):
        return {'type': 'ir.actions.act_window', 'name': 'Laporan Kios Perlu Verifikasi', 'res_model': 'hse.kiosk.report', 'view_mode': 'tree,form', 'domain': [('state', '=', 'draft')]}

    def action_open_open_actions(self):
        return {'type': 'ir.actions.act_window', 'name': 'Tindakan Perbaikan Terbuka', 'res_model': self._name, 'view_mode': 'kanban,tree,form', 'domain': [('state', 'in', ['new', 'in_progress'])]}

    def action_open_overdue_actions(self):
        return {'type': 'ir.actions.act_window', 'name': 'Tindakan Perbaikan Terlambat', 'res_model': self._name, 'view_mode': 'kanban,tree,form', 'domain': [('state', 'in', ['new', 'in_progress']), ('date_deadline', '<', fields.Date.today())]}