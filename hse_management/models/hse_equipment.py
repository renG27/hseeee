# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta

class HseEquipmentType(models.Model):
    _name = 'hse.equipment.type'
    _description = 'HSE Equipment Type'
    _order = 'name'

    name = fields.Char(string='Nama Jenis Peralatan', required=True)

class HseEquipment(models.Model):
    _name = 'hse.equipment'
    _description = 'HSE Equipment'
    _order = 'code'

    name = fields.Char(string='Nama Peralatan', compute='_compute_name', store=True)
    code = fields.Char(string='Kode Unik Aset', required=True, copy=False)
    equipment_type_id = fields.Many2one(
        comodel_name='hse.equipment.type',
        string='Jenis Peralatan',
        required=True
    )
    location_id = fields.Many2one(
        comodel_name='hse.location',
        string='Lokasi Area',
        required=True
    )
    location_detail = fields.Char(string='Detail Lokasi')
    pic_id = fields.Many2one(comodel_name='hr.employee', string='Penanggung Jawab (PIC)')
    purchase_date = fields.Date(string='Tanggal Pembelian')
    expiry_date = fields.Date(string='Tanggal Kadaluarsa')
    
    inspection_interval = fields.Integer(string='Interval Inspeksi', default=1)
    inspection_unit = fields.Selection(
        [('months', 'Bulan'), ('years', 'Tahun')],
        string='Satuan Interval',
        default='months',
        required=True
    )
    last_inspection_date = fields.Date(string='Tgl. Inspeksi Terakhir')
    next_inspection_date = fields.Date(
        string='Tgl. Inspeksi Berikutnya',
        compute='_compute_next_inspection_date',
        store=True
    )
    active = fields.Boolean(string='Aktif', default=True)

    _sql_constraints = [
        ('code_uniq', 'unique (code)', "Kode unik aset sudah ada!"),
    ]

    @api.depends('code', 'equipment_type_id.name')
    def _compute_name(self):
        for rec in self:
            rec.name = f"[{rec.code}] {rec.equipment_type_id.name or ''}"

    @api.depends('last_inspection_date', 'inspection_interval', 'inspection_unit')
    def _compute_next_inspection_date(self):
        for rec in self:
            if rec.last_inspection_date:
                if rec.inspection_unit == 'months':
                    rec.next_inspection_date = rec.last_inspection_date + relativedelta(months=rec.inspection_interval)
                else:
                    rec.next_inspection_date = rec.last_inspection_date + relativedelta(years=rec.inspection_interval)
            else:
                rec.next_inspection_date = False