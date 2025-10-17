# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import base64

class HsePortal(http.Controller):

    @http.route('/portal-k3', type='http', auth='public', website=True)
    def hse_portal(self, **kw):
        """Menampilkan halaman utama portal K3."""
        employees = request.env['hr.employee'].search([('birthday', '!=', False)])
        locations = request.env['hse.location'].search([])
        return request.render('hse_management.hse_portal_template', {
            'employees': employees,
            'locations': locations,
        })

    @http.route('/portal-k3/verify', type='json', auth='public', methods=['POST'], website=True)
    def verify_employee(self, employee_id, dob):
        """Memverifikasi tanggal lahir karyawan."""
        if not employee_id or not dob:
            return {'success': False, 'message': 'Data tidak lengkap.'}
        
        try:
            employee = request.env['hr.employee'].browse(int(employee_id))
            if employee.exists() and employee.birthday and employee.birthday.strftime('%d%m%Y') == dob:
                return {'success': True}
        except Exception as e:
            # Tangani error jika ID tidak valid, dll.
            return {'success': False, 'message': 'Verifikasi gagal.'}
            
        return {'success': False, 'message': 'Tanggal lahir salah.'}

    @http.route('/portal-k3/submit', type='http', auth='public', methods=['POST'], website=True, csrf=False)
    def submit_report(self, **kw):
        """Menyimpan laporan dari portal."""
        employee = request.env['hr.employee'].browse(int(kw.get('employee_id')))
        
        attachment_data = kw.get('attachment')
        attachment_base64 = base64.b64encode(attachment_data.read()) if attachment_data else False
        
        request.env['hse.kiosk.report'].sudo().create({
            'employee_name': employee.name,
            'location_id': int(kw.get('location_id')),
            'description': kw.get('description'),
            'attachment': attachment_base64,
            'attachment_name': attachment_data.filename if attachment_data else False,
        })
        return request.render('hse_management.hse_portal_thankyou_template')