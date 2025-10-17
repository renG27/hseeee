# -*- coding: utf-8 -*-
from odoo import models, fields

class HseChecklistCategory(models.Model):
    _name = 'hse.checklist.category'
    _description = 'HSE Checklist Category'
    _order = 'name'

    name = fields.Char(string='Nama Kategori', required=True)

class HseChecklistTemplate(models.Model):
    _name = 'hse.checklist.template'
    _description = 'HSE Checklist Template'
    _order = 'name'

    name = fields.Char(string='Nama Template Checklist', required=True)
    active = fields.Boolean(string='Aktif', default=True)
    line_ids = fields.One2many(
        comodel_name='hse.checklist.template.line',
        inverse_name='template_id',
        string='Poin-Poin Pertanyaan',
    )

class HseChecklistTemplateLine(models.Model):
    _name = 'hse.checklist.template.line'
    _description = 'HSE Checklist Template Line'
    _order = 'sequence, id'

    template_id = fields.Many2one(
        comodel_name='hse.checklist.template',
        string='Template Induk',
        required=True,
        ondelete='cascade',
    )
    sequence = fields.Integer(string='Urutan', default=10)
    name = fields.Char(
        string='Poin Pertanyaan / Pengecekan',
        required=True,
    )
    category_id = fields.Many2one(
        comodel_name='hse.checklist.category',
        string='Kategori',
    )