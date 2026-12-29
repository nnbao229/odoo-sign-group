{
    'name': 'ERP Sign Student',
    'version': '19.0.1.0.0',
    'category': 'Tools',
    'summary': 'Quy trình ký duyệt nội bộ và tích hợp AI offline (Đồ án CNPM)',
    'license': 'LGPL-3',
    'depends': ['base', 'mail'],
    'data': [
        'security/groups.xml',
        'security/ir.model.access.csv',
        'security/rules.xml',
        'views/student_views.xml',
    ],
    'demo': [
        'demo/student_demo.xml',
    ],
    'installable': True,
    'application': True,
}
