"""
Affiliate feature catalog metadata (label + category + display order).

Mirrors ARC's ``affiliate_access.permissions.FEATURE_DEFINITIONS``. ARC owns the
actual ``auth.Permission`` rows (created by its migration); arc-backend only needs
the codename -> category/order mapping to group and order them for the
Group x Feature matrix UI. Permission id/name come from the DB (source of truth);
this module supplies category + ordering only, so label drift is harmless.
"""

APP_LABEL = 'affiliate_access'

# (codename, label, category) — order defines matrix display order.
FEATURE_CATALOG = [
    ('view_dashboard', 'View affiliate dashboard', 'General'),

    ('view_clients', 'View clients', 'Clients'),
    ('add_client', 'Add / edit clients', 'Clients'),
    ('export_clients', 'Export / download clients', 'Clients'),

    ('view_policies', 'View policies', 'Policies'),
    ('manage_policies', 'Add / edit policies', 'Policies'),
    ('submit_policy_requests', 'Submit policy requests (endorsement, BOR, documents)', 'Policies'),

    ('view_commissions', 'View commissions', 'Financials'),
    ('export_commissions', 'Export commissions', 'Financials'),
    ('view_fees', 'View fees', 'Financials'),
    ('export_fees', 'Export fees', 'Financials'),
    ('view_profit_sharing', 'View profit sharing', 'Financials'),
    ('export_profit_sharing', 'Export profit sharing', 'Financials'),

    ('view_book_of_business', 'View Book of Business', 'Reports'),
    ('view_daily_activities', 'View policy daily activities', 'Reports'),
    ('download_policy_daily', 'Download policy daily documents', 'Reports'),
    ('view_affiliate_referral', 'View affiliate referral report', 'Reports'),
    ('view_unmatched', 'View unmatched policies / corrections', 'Reports'),
    ('view_submission_reports', 'View submission reports', 'Reports'),

    ('submit_cl', 'Submit CL / corporate forms', 'Submissions'),
    ('create_submission_request', 'Create new submission request', 'Submissions'),
    ('submit_requests', 'Submit service requests (concierge, E&O, PL)', 'Submissions'),

    ('view_affiliate_profile', 'View affiliate profile', 'Affiliate'),
    ('manage_affiliate_profile', 'Manage affiliate profile (edit, avatar, contacts)', 'Affiliate'),
    ('view_affiliate_users', 'View affiliate users list', 'Affiliate'),
    ('manage_affiliate_users', 'Manage affiliate users', 'Affiliate'),

    ('view_resources', 'View Panorama resources / apps', 'Resources'),
    ('view_concierge', 'View / request Concierge', 'Resources'),
    ('view_mvr', 'View MVR / driver reports', 'Resources'),
    ('view_contacts', 'View contacts', 'Resources'),
    ('view_university', 'View Panorama University (guides, videos)', 'Resources'),
    ('view_companies_markets', 'View Companies & Markets', 'Resources'),
    ('view_news', 'View News & Events', 'Resources'),
]

CATALOG_CODENAMES = [c for c, _label, _cat in FEATURE_CATALOG]
CATEGORY_BY_CODE = {c: cat for c, _label, cat in FEATURE_CATALOG}
ORDER_BY_CODE = {c: i for i, (c, _label, _cat) in enumerate(FEATURE_CATALOG)}
