# -*- coding: utf-8 -*-
from odoo import models, fields

class HseLocation(models.Model):
    _name = 'hse.location'
    _description = 'HSE Work Location or Area'
    _order = 'name'

    name = fields.Char(
        string='Nama Lokasi',
        required=True,
    )
    parent_id = fields.Many2one(
        comodel_name='hse.location',
        string='Lokasi Induk',
        index=True,
        ondelete='cascade',
    )
    child_ids = fields.One2many(
        comodel_name='hse.location',
        inverse_name='parent_id',
        string='Sub-Lokasi',
    )
    pic_id = fields.Many2one(
        comodel_name='hr.employee',
        string='Penanggung Jawab (PIC)',
    )
    active = fields.Boolean(
        string='Aktif',
        default=True,
        help="Non-aktifkan untuk menyembunyikan Lokasi tanpa menghapusnya.",
    )