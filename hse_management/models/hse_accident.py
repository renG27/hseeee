# -*- coding: utf-8 -*-
from odoo import models, fields, api

class HseInjuryType(models.Model):
    _name = 'hse.injury.type'
    _description = 'HSE Injury Type'
    _order = 'name'
    name = fields.Char(string='Nama Jenis Cedera', required=True)

class HseBodyPart(models.Model):
    _name = 'hse.body.part'
    _description = 'HSE Body Part'
    _order = 'name'
    name = fields.Char(string='Nama Bagian Tubuh', required=True)

class HseAccident(models.Model):
    _name = 'hse.accident'
    _description = 'HSE Incident Report'
    _order = 'incident_date desc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Nomor Laporan', required=True, copy=False, readonly=True, default='Baru')
    incident_type = fields.Selection([
        ('near_miss', 'Near Miss'),
        ('first_aid', 'Pertolongan Pertama'),
        ('lti', 'Kecelakaan (LTI)'),
    ], string='Jenis Insiden', required=True, default='near_miss', tracking=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('investigation', 'Investigasi'),
        ('done', 'Selesai'),
        ('cancelled', 'Dibatalkan'),
    ], string='Status', default='draft', tracking=True)
    
    reporter_id = fields.Many2one('hr.employee', string='Pelapor', default=lambda self: self.env.user.employee_id)
    report_date = fields.Datetime(string='Tanggal Lapor', default=fields.Datetime.now, readonly=True)
    incident_date = fields.Datetime(string='Tanggal & Waktu Kejadian', required=True, default=fields.Datetime.now)
    
    location_id = fields.Many2one('hse.location', string='Lokasi Area', required=True)
    location_detail = fields.Char(string='Detail Lokasi')
    
    description = fields.Html(string='Kronologi Kejadian')
    immediate_action = fields.Text(string='Tindakan Langsung')
    
    injury_type_id = fields.Many2one('hse.injury.type', string='Jenis Cedera')
    body_part_id = fields.Many2one('hse.body.part', string='Bagian Tubuh Cedera')
    lost_work_days = fields.Integer(string='Jumlah Hari Kerja Hilang')
    
    involved_employee_ids = fields.Many2many('hr.employee', 'hse_accident_employee_rel', 'accident_id', 'employee_id', string='Karyawan Terlibat')
    witness_ids = fields.Many2many('hr.employee', 'hse_accident_witness_rel', 'accident_id', 'employee_id', string='Saksi Mata')
    
    root_cause_analysis = fields.Html(string='Analisa Akar Masalah')
    # corrective_action_ids will be added in Phase 2

    @api.model
    def create(self, vals):
        if vals.get('name', 'Baru') == 'Baru':
            vals['name'] = self.env['ir.sequence'].next_by_code('hse.accident') or 'Baru'
        return super(HseAccident, self).create(vals)