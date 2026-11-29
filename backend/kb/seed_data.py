"""
Initial knowledge-base content — copied verbatim from the Angular pages that
previously hard-coded it. Loaded by migration 0002 and by
`python manage.py seed_kb` (use --reset to overwrite admin edits).
"""

STORE_INFO = [
    # key, label, value
    ('company_name', 'Company name', 'Crumbs Products'),
    ('email', 'Email', 'info@crumbs.in'),
    ('phone', 'Phone', '+91-9123456789'),
    ('phone_e164', 'Phone (international format, used for tel:/WhatsApp links)', '+919123456789'),
    ('whatsapp', 'WhatsApp', '+91-9123456789'),
    ('business_days', 'Working days (short)', 'Mon – Fri'),
    ('business_hours', 'Working hours (short)', '9 am to 5 pm'),
    ('business_hours_long', 'Working hours (long)', 'Monday to Friday, 9 am – 5 pm'),
    ('address', 'Address', '6/B, Complex, Ahmedabad, Gujarat – 380053'),
    ('address_note', 'Address note', 'Certified kitchen facility'),
    ('fssai_license', 'FSSAI License', '10101010101010'),
    ('email_response_time', 'Email response time', 'We reply within 1–2 working days'),
    ('grievance_officer', 'Grievance officer', 'Mr. XYZ'),
]

EMAIL_LINK = '<a href="mailto:info@crumbs.in">info@crumbs.in</a>'

# Each page: dict(slug, title, intro, notice, include_in_assistant, sections=[...])
PAGES = [
    {
        'slug': 'return-refund',
        'title': 'Return & Refund Policy',
        'intro': 'Your satisfaction is our priority. Please read our return and refund policy carefully '
                 'before placing an order.',
        'include_in_assistant': True,
        'sections': [
            {
                'anchor': 'returns', 'heading': 'Our Return Policy',
                'body': 'Since our products are food items, we follow strict hygiene and safety standards. '
                        'We accept returns only in the following circumstances:',
                'list_style': 'bullet',
                'items': [
                    'The product received is damaged or broken during transit.',
                    'The wrong item was delivered to you.',
                    'The product received is past its expiry date.',
                ],
                'footer': 'Returns must be reported within <strong>48 hours</strong> of delivery with supporting '
                          'photographs sent to our customer support team.',
                'keywords': 'return, damaged, broken, wrong item, expired, 48 hours, photos',
            },
            {
                'anchor': 'non-returnable', 'heading': 'Non-Returnable Items',
                'body': 'Due to the perishable nature of food products, we are unable to accept returns for:',
                'list_style': 'bullet',
                'items': [
                    'Opened or partially consumed products.',
                    'Products returned after 48 hours of delivery.',
                    'Orders where the packaging is intact and product is undamaged.',
                ],
                'keywords': 'opened, consumed, not returnable, change of mind',
            },
            {
                'anchor': 'refunds', 'heading': 'Refund Process',
                'body': 'Once your return request is approved, refunds are processed within '
                        '<strong>5–7 working days</strong> to your original payment method. You will receive an '
                        'email confirmation once the refund has been initiated.',
                'list_style': 'numbered',
                'items': [
                    'Contact us within 48 hours of delivery with your order ID and photos of the issue.',
                    'Our team will review your request and respond within 1–2 working days.',
                    'If approved, the refund will be credited to your original payment method.',
                ],
                'keywords': 'refund, money back, how long, 5-7 days',
            },
            {
                'anchor': 'cancellation', 'heading': 'Cancellation Policy',
                'body': 'Orders can be cancelled within <strong>12 hours</strong> of placement, provided they have '
                        'not yet been dispatched. Once an order is shipped, cancellations are not possible. To '
                        'cancel, contact us immediately via email or phone.',
                'keywords': 'cancel, cancellation, 12 hours, dispatched',
            },
            {
                'anchor': 'contact', 'layout': 'contact', 'heading': 'Reach Out to Us',
                'show_contact_details': True,
                'cta_label': 'Contact Support', 'cta_link': '/contact',
            },
        ],
    },
    {
        'slug': 'track-order',
        'title': 'Track Your Order',
        'intro': "Place your order and we'll take care of the rest. Here's everything you need to know about "
                 'tracking your Crumbs delivery.',
        'include_in_assistant': True,
        'sections': [
            {
                'anchor': 'how-tracking-works', 'layout': 'steps', 'heading': 'How Order Tracking Works',
                'items': [
                    {'title': 'Order Confirmed',
                     'text': "You'll receive a confirmation email immediately after placing your order."},
                    {'title': 'Order Dispatched',
                     'text': 'We typically dispatch orders within 2 working days of confirmation.'},
                    {'title': 'Tracking Details Shared',
                     'text': 'Once shipped, a tracking number will be sent to your registered email or phone number.'},
                    {'title': 'Delivered to Your Door',
                     'text': 'Most orders are delivered within 5–7 working days from dispatch.'},
                ],
                'keywords': 'shipping, delivery time, dispatch, tracking number, where is my order',
            },
            {
                'anchor': 'contact', 'layout': 'contact', 'heading': 'Need Help With Your Order?',
                'body': "If you haven't received your tracking details or have questions about your delivery, "
                        'reach out to us:',
                'show_contact_details': True,
                'cta_label': 'Contact Support', 'cta_link': '/contact',
            },
        ],
    },
    {
        'slug': 'customized-order',
        'title': 'Customized Order',
        'intro': 'Want something extra special? We love creating personalised mouth freshener combos for gifting, '
                 "events, weddings, and corporate occasions. Tell us what you have in mind and we'll make it happen.",
        'include_in_assistant': True,
        'sections': [
            {
                'anchor': 'offerings', 'layout': 'cards',
                'items': [
                    {'icon': 'bi bi-gift', 'title': 'Gift Hampers',
                     'text': 'Curated assortments of your favourite Crumbs products, beautifully packaged for '
                             'gifting occasions.'},
                    {'icon': 'bi bi-people', 'title': 'Bulk & Corporate Orders',
                     'text': 'Special pricing and branding options available for large orders — perfect for '
                             'offices and events.'},
                    {'icon': 'bi bi-stars', 'title': 'Wedding & Celebration Packs',
                     'text': 'Add a delightful touch to your celebration with customised packaging and '
                             'personalised notes.'},
                ],
                'keywords': 'bulk, corporate, wedding, hamper, gifting, custom packaging, events',
            },
            {
                'anchor': 'how-to-order', 'layout': 'contact', 'heading': 'How to Place a Customized Order',
                'list_style': 'numbered',
                'items': [
                    f'Drop us an email at {EMAIL_LINK} with your requirements.',
                    'Our team will get back to you within 1–2 working days with options and pricing.',
                    "Confirm your order and we'll handle everything from there.",
                ],
                'footer': 'You can also reach us directly:',
                'show_contact_details': True,
                'cta_label': 'Get in Touch', 'cta_link': '/contact',
                'keywords': 'bulk order process, quote, pricing',
            },
        ],
    },
    {
        'slug': 'terms',
        'title': 'Terms & Conditions',
        'include_in_assistant': False,
        'sections': [
            {
                'anchor': 'introduction',
                'body': 'The domain name abz is owned by xyz, a company registered under the provisions of the '
                        'Companies Act, 2013, with its registered office located at somewhere.\n\n'
                        'Your use of the Website, services, and tools is subject to the terms and conditions '
                        'outlined here, including applicable policies incorporated by reference. Transactions '
                        'conducted on the Website are governed by the respective policies. By using the Website, '
                        'you are entering into a contract with xyz, bound by these terms and conditions. When '
                        'utilizing any services provided through the Website, you agree to adhere to the rules, '
                        'guidelines, and policies specific to those services. We reserve the right to modify these '
                        'Terms of Use at our discretion without prior notice. Continued use of the Website implies '
                        'acceptance of any revisions. By accessing or using the Site, you agree to comply with '
                        'these Terms of Use and xyz Policies, including the Privacy Policy.',
            },
            {
                'anchor': 'communications', 'heading': 'Communications',
                'body': 'By using the website or sending us emails or any other form of communication, you '
                        'acknowledge that you are communicating with us electronically and consent to receive '
                        'periodic communications from us via electronic means. These communications may be sent '
                        'to you via email or any other electronic mode of communication as deemed necessary.',
            },
            {
                'anchor': 'content', 'heading': 'Contents Posted on Site',
                'body': 'The content of the website, including images, cannot be copied, reproduced, republished, '
                        'uploaded, posted, publicly displayed, encoded, translated, transmitted, or distributed '
                        'without prior written consent from xyz. Product images are for illustrative purposes only '
                        'and may not accurately represent the actual product in terms of color, size, or other '
                        'physical characteristics.',
            },
            {
                'anchor': 'privacy', 'heading': 'Privacy',
                'body': 'We consider safeguarding your privacy as a crucial principle. Recognizing that you and '
                        'your personal information are among our most valuable assets, we take measures to store '
                        'and process your information, including any sensitive financial data, on secure '
                        'computers. These systems may be safeguarded by both physical and reasonable technological '
                        'security measures and protocols.',
            },
            {
                'anchor': 'payments', 'heading': 'Payments',
                'body': 'When using any of the payment methods provided on the website, we shall not be held '
                        'responsible or liable for any loss or damage incurred by you, whether directly or '
                        'indirectly, due to:',
                'list_style': 'numbered',
                'items': [
                    'Failure to obtain authorization for any transaction/s or',
                    'Exceeding the mutually agreed limit between you and the bank or',
                    'Payment issues arising from the transaction/s or',
                    'Decline of transaction due to any other reason.',
                ],
                'keywords': 'payment failed, declined, bank',
            },
            {
                'anchor': 'shipping', 'heading': 'Ship and Delivery Policy',
                'body': 'We typically ship the product within 2 working days of receiving the order and aim to '
                        'deliver them within a week. our online transactions on abz are secure. We ensure the '
                        'safety of all credit card and debit card payments by processing them through trusted and '
                        'secure payment gateways managed by leading banks.',
                'keywords': 'shipping, delivery, secure payment',
            },
        ],
    },
    {
        'slug': 'privacy',
        'title': 'Privacy Policy',
        'intro': "We take your privacy seriously. Here's how we protect and use your information.",
        'notice': 'Our privacy policy may change without prior notice. Please review it periodically. By using '
                  'this website, you agree to the terms outlined below.',
        'include_in_assistant': False,
        'sections': [
            {
                'anchor': 'collection', 'icon': 'bi bi-person-vcard-fill',
                'heading': 'Collection of Personal Information',
                'body': 'When you use our website, we gather and store your personal information provided by you '
                        'to enhance your experience. Our aim is to offer you a secure, efficient, and tailored '
                        'browsing journey. While collecting this information, we prioritize data necessary for '
                        'improving your interaction with our platform.\n\n'
                        'While you can explore the website anonymously, providing personal details makes you '
                        'identifiable to us. We clearly indicate mandatory and optional fields. We utilize tools '
                        'like cookies to analyze web traffic, assess promotional campaigns, and bolster security '
                        'and trust.',
            },
            {
                'anchor': 'demographic-data', 'icon': 'bi bi-bar-chart-fill',
                'heading': 'Use of Demographic & Profile Data',
                'body': 'We utilize personal information to fulfill your requested services and provide opt-out '
                        'options for marketing communications. This data assists in resolving disputes, ensuring a '
                        'safe environment, and customizing your experience. Additionally, we collect demographic '
                        'data to enhance our product offerings and analyze user activity.\n\n'
                        'IP addresses are used for server diagnostics and to gather general demographic insights. '
                        'Periodically, we may request optional survey participation to tailor content and better '
                        'understand user preferences.',
            },
            {
                'anchor': 'sharing', 'icon': 'bi bi-share-fill',
                'heading': 'Sharing of Personal Information',
                'body': 'We share your personal details, including name, address, and contact number, with our '
                        'shipping, logistics, and courier partners to facilitate the delivery of your ordered '
                        'products. However, we cannot be held responsible for any use of this information by the '
                        'shipping partner beyond delivery.',
            },
            {
                'anchor': 'security', 'icon': 'bi bi-shield-lock-fill',
                'heading': 'Data Security & Privacy',
                'body': 'We consider safeguarding your privacy as a crucial principle. We take measures to store and '
                        'process your information, including sensitive financial data, on secure computers. These '
                        'systems are safeguarded by both physical and reasonable technological security measures '
                        'and protocols.',
            },
            {
                'anchor': 'consent', 'icon': 'bi bi-check-circle-fill',
                'heading': 'Your Consent',
                'body': 'By using the Website or providing your information, you agree to the collection and use of '
                        'information as outlined in this Privacy Policy, including your consent for sharing your '
                        'information as described. If any changes are made, they will be posted on this page so '
                        'you are always informed.',
            },
            {
                'anchor': 'grievance-officer', 'layout': 'contact', 'icon': 'bi bi-person-badge-fill',
                'heading': 'Grievance Officer',
                'show_contact_details': True,
            },
            {
                'anchor': 'questions', 'layout': 'contact', 'icon': 'bi bi-question-circle-fill',
                'heading': 'Questions?',
                'body': 'For any inquiries related to Crumbs, its products, or any other related matters, feel free '
                        "to reach out to us directly. We're happy to help.",
                'cta_label': 'Contact Us', 'cta_link': '/contact',
            },
        ],
    },
]

# FAQs are used by the chatbot (and available at /api/kb/faqs/ for a future
# FAQ page). Every answer restates facts already published on the site.
FAQS = [
    ('shipping', 'How long does delivery take?',
     'We typically dispatch orders within 2 working days of confirmation, and most orders are delivered within '
     '5–7 working days from dispatch.', 'delivery time, shipping time, when will i get', 'track-order'),
    ('shipping', 'How do I track my order?',
     'Once shipped, a tracking number is sent to your registered email or phone number. Logged-in customers can '
     'also ask the assistant or check “My Account” for the current order status.',
     'tracking, track, where is my order, status', 'track-order'),
    ('returns', 'Can I cancel my order?',
     'Orders can be cancelled within 12 hours of placement, provided they have not yet been dispatched. Once an '
     'order is shipped, cancellations are not possible.', 'cancel, cancellation', 'return-refund'),
    ('returns', 'Can I return a product?',
     'As our products are food items, returns are accepted only if the product arrived damaged, the wrong item '
     'was delivered, or it is past its expiry date — reported within 48 hours of delivery with photographs.',
     'return, damaged, wrong item, expired', 'return-refund'),
    ('returns', 'When will I get my refund?',
     'Once your return request is approved, refunds are processed within 5–7 working days to your original '
     'payment method.', 'refund, money back', 'return-refund'),
    ('payments', 'Which payment methods do you accept?',
     'Credit / Debit Card, UPI / QR, Wallets, Net Banking (processed securely via Razorpay) and Cash on Delivery.',
     'payment, cod, upi, card, razorpay, cash on delivery', None),
    ('bulk', 'Do you take bulk, corporate or wedding orders?',
     'Yes! We create gift hampers, bulk & corporate orders with special pricing and branding options, and '
     'customised wedding & celebration packs. Share your requirements and our team gets back within 1–2 working '
     'days with options and pricing.', 'bulk, corporate, wedding, hamper, return gift, custom', 'customized-order'),
    ('general', 'What are your working hours?',
     'Our team is available Monday to Friday, 9 am – 5 pm, by phone, WhatsApp and email.',
     'hours, timing, open, contact', None),
    ('general', 'Are your products FSSAI certified?',
     'Yes — our products are made in a certified kitchen facility. FSSAI License: 10101010101010.',
     'fssai, license, certified, hygiene', None),
    ('account', 'I forgot my password. What do I do?',
     'Use “Forgot password” on the login page (/account/forgot-password) and we will email you a reset link.',
     'password, reset, login problem', None),
]


def seed(apps=None, reset=False):
    """Create the seed content. Safe to re-run: existing rows are kept unless reset=True."""
    if apps is None:
        from kb.models import FAQ, PolicyPage, PolicySection, StoreInfo
    else:  # inside a migration
        StoreInfo = apps.get_model('kb', 'StoreInfo')
        PolicyPage = apps.get_model('kb', 'PolicyPage')
        PolicySection = apps.get_model('kb', 'PolicySection')
        FAQ = apps.get_model('kb', 'FAQ')

    for order, (key, label, value) in enumerate(STORE_INFO):
        defaults = {'label': label, 'value': value, 'display_order': order}
        if reset:
            StoreInfo.objects.update_or_create(key=key, defaults=defaults)
        else:
            StoreInfo.objects.get_or_create(key=key, defaults=defaults)

    for page_order, page_data in enumerate(PAGES):
        page_fields = {
            'title': page_data['title'],
            'intro': page_data.get('intro', ''),
            'notice': page_data.get('notice', ''),
            'include_in_assistant': page_data.get('include_in_assistant', True),
            'display_order': page_order,
            'is_published': True,
        }
        page = PolicyPage.objects.filter(slug=page_data['slug']).first()
        if page and not reset:
            continue
        if page:
            for k, v in page_fields.items():
                setattr(page, k, v)
            page.save()
            page.sections.all().delete()
        else:
            page = PolicyPage.objects.create(slug=page_data['slug'], **page_fields)

        for order, s in enumerate(page_data['sections']):
            PolicySection.objects.create(
                page=page,
                order=order,
                anchor=s.get('anchor', ''),
                layout=s.get('layout', 'section'),
                heading=s.get('heading', ''),
                icon=s.get('icon', ''),
                body=s.get('body', ''),
                list_style=s.get('list_style', ''),
                items=s.get('items', []),
                footer=s.get('footer', ''),
                show_contact_details=s.get('show_contact_details', False),
                cta_label=s.get('cta_label', ''),
                cta_link=s.get('cta_link', ''),
                keywords=s.get('keywords', ''),
            )

    if reset:
        FAQ.objects.all().delete()
    if not FAQ.objects.exists():
        for order, (category, question, answer, keywords, page_slug) in enumerate(FAQS):
            FAQ.objects.create(
                category=category, question=question, answer=answer, keywords=keywords,
                related_page=PolicyPage.objects.filter(slug=page_slug).first() if page_slug else None,
                display_order=order,
            )
