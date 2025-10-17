# -*- coding: utf-8 -*-
from odoo import models, fields, api

class HseInspection(models.Model):
    _name = 'hse.inspection'
    _description = 'HSE Inspection'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Nomor Inspeksi', required=True, copy=False, readonly=True, default='Baru')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_progress', 'Berlangsung'),
        ('done', 'Selesai'),
        ('cancelled', 'Dibatalkan'),
    ], string='Status', default='draft', tracking=True)
    
    inspector_ids = fields.Many2many('hr.employee', string='Tim Inspeksi/Petugas')
    date_start = fields.Datetime(string='Waktu Mulai', default=fields.Datetime.now)
    date_end = fields.Datetime(string='Waktu Selesai')
    
    location_id = fields.Many2one('hse.location', string='Lokasi Inspeksi', required=True)
    checklist_template_id = fields.Many2one('hse.checklist.template', string='Template Checklist')
    
    line_ids = fields.One2many('hse.inspection.line', 'inspection_id', string='Hasil Pengecekan')
    
    finding_count = fields.Integer(string='Jumlah Temuan', compute='_compute_finding_count', store=True)

    @api.model
    def create(self, vals):
        if vals.get('name', 'Baru') == 'Baru':
            vals['name'] = self.env['ir.sequence'].next_by_code('hse.inspection') or 'Baru'
        return super(HseInspection, self).create(vals)

    @api.depends('line_ids.result')
    def _compute_finding_count(self):
        for inspection in self:
            inspection.finding_count = len(inspection.line_ids.filtered(lambda r: r.result == 'not_ok'))

    @api.onchange('checklist_template_id')
    def _onchange_checklist_template_id(self):
        if self.checklist_template_id:
            # Hapus baris lama jika ada
            self.line_ids = [(5, 0, 0)]
            
            new_lines = []
            for line in self.checklist_template_id.line_ids:
                new_lines.append((0, 0, {
                    'name': line.name,
                    'sequence': line.sequence,
                    'category_id': line.category_id.id,
                }))
            self.line_ids = new_lines
    def action_view_findings(self):
        """
        Fungsi ini dipanggil saat tombol stat 'Temuan' di klik.
        Fungsi ini akan membuka tree view dari inspection line,
        dengan filter hanya untuk baris yang hasilnya 'Tidak OK'.
        """
        self.ensure_one()
        return {
            'name': 'Temuan Inspeksi',
            'type': 'ir.actions.act_window',
            'res_model': 'hse.inspection.line',
            'view_mode': 'tree,form',
            'domain': [('inspection_id', '=', self.id), ('result', '=', 'not_ok')],
            'context': {'default_inspection_id': self.id}
        }

class HseInspectionLine(models.Model):
    _name = 'hse.inspection.line'
    _description = 'HSE Inspection Line'
    _order = 'sequence, id'

    inspection_id = fields.Many2one('hse.inspection', string='Inspeksi Induk', ondelete='cascade')
    sequence = fields.Integer(string='Urutan')
    name = fields.Char(string='Poin Pertanyaan', readonly=True)
    category_id = fields.Many2one('hse.checklist.category', string='Kategori', readonly=True)
    
    result = fields.Selection([
        ('ok', 'OK'),
        ('not_ok', 'Tidak OK'),
        ('na', 'N/A'),
    ], string='Hasil', default='na')
    
    notes = fields.Text(string='Catatan/Observasi')
    attachment_ids = fields.Many2many('ir.attachment', string='Foto Bukti')
    # corrective_action_id will be added later