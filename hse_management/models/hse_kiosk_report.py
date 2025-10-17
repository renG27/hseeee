# -*- coding: utf-8 -*-
from odoo import models, fields, api

class HseKioskReport(models.Model):
    _name = 'hse.kiosk.report'
    _description = 'HSE Kiosk Report'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'report_date desc'

    name = fields.Char(string='Referensi Laporan', required=True, copy=False, readonly=True, default='Baru')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('verified', 'Terverifikasi'),
        ('rejected', 'Ditolak'),
    ], string='Status', default='draft', tracking=True)
    
    employee_name = fields.Char(string='Nama Pelapor', readonly=True)
    report_date = fields.Datetime(string='Tanggal Lapor', default=fields.Datetime.now, readonly=True)
    
    location_id = fields.Many2one('hse.location', string='Lokasi', readonly=True)
    description = fields.Text(string='Deskripsi Potensi Bahaya', readonly=True)
    
    attachment = fields.Binary(string='Foto Bukti', readonly=True)
    attachment_name = fields.Char(string='Nama File Foto', readonly=True)
    
    verified_by_id = fields.Many2one('res.users', string='Diverifikasi Oleh', readonly=True)
    verified_date = fields.Datetime(string='Tanggal Verifikasi', readonly=True)
    
    corrective_action_id = fields.Many2one('hse.corrective.action', string='Tindakan Perbaikan', readonly=True)

    @api.model
    def create(self, vals):
        if vals.get('name', 'Baru') == 'Baru':
            vals['name'] = self.env['ir.sequence'].next_by_code('hse.kiosk.report') or 'Baru'
        return super(HseKioskReport, self).create(vals)

    def action_verify_and_create_action(self):
        # Nanti kita akan isi logika untuk membuat Corrective Action di sini
        self.write({
            'state': 'verified',
            'verified_by_id': self.env.user.id,
            'verified_date': fields.Datetime.now(),
        })
        return True

    def action_reject(self):
        self.write({'state': 'rejected'})
        return True