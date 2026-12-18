"""Builds the draft policy pages (terms, shipping, returns, warranty, privacy) from the NOL draft Terms & Conditions.

Run from the repo root:  python3 tools/policies.py
The legal text is NOL's draft, kept word for word. Edit it here, not in the generated .html files.
Anything in [square brackets] is a placeholder NOL still has to fill, and is highlighted on the page.
"""
import html
import re

# ---------- Content: a list of blocks per section ----------
# ("h", "Title") subheading, ("p", "text"), ("ul", [items]), ("table", [header], [rows])

GENERAL = [
    ("1. General Terms and Scope", [
        ("p", 'These Terms and Conditions ("Terms") govern purchases made through the NOL website and orders accepted through our authorized sales representatives, including orders placed by telephone, email, or chat.'),
        ("p", 'Throughout these Terms, "NOL," "we," "us," and "our" refer to [full registered company name]. "Customer," "you," and "your" refer to the purchaser.'),
        ("p", "By placing an order, you agree to these Terms, subject to applicable consumer protection laws."),
        ("p", "NOL specializes in premium modular outdoor kitchen pods, integrated appliances, outdoor cooking accessories, and related products. Our products are designed primarily for residential outdoor use unless expressly stated otherwise."),
        ("p", "Product availability, specifications, configurations, and pricing may vary. The product description and order confirmation identify the items included in your purchase."),
    ]),
    ("2. Product Information and Specifications", [
        ("h", "2.1 Product Descriptions"),
        ("p", "NOL makes reasonable efforts to provide accurate product descriptions, dimensions, materials, specifications, and images."),
        ("p", "Our outdoor kitchens are offered in different models and configurations, which may include:"),
        ("ul", ["Integrated BBQ grills.", "Refrigerators.", "Sinks and faucets.", "Electrical outlets and lighting.", "Ventilation systems.", "Manual or motorized opening systems.", "Heating, audio, and other accessories."]),
        ("p", "Features vary by model. Only components explicitly included in the relevant product description or order confirmation are included in the purchase."),
        ("h", "2.2 Dimensions and Product Variations"),
        ("p", "Product dimensions are provided for reference and are subject to the manufacturing tolerances specified in the applicable technical documentation. Customers must verify available installation space and required clearances before ordering."),
        ("h", "2.3 Product Images and Illustrations"),
        ("p", "Product photographs, renderings, videos, and illustrations are intended to represent the products as accurately as possible. Minor variations in color, texture, finish, or appearance may occur due to screen settings, lighting, material characteristics, and manufacturing processes."),
        ("p", "Any material differences between the advertised product and the delivered product will be addressed in accordance with applicable law and our product support policies."),
        ("h", "2.4 Product Changes"),
        ("p", "NOL may update or improve product designs over time. We will not make material substitutions that significantly change the functionality, safety, or agreed specifications of a customer's order without appropriate notification and, where required, the customer's consent."),
    ]),
    ("3. Order Placement and Acceptance", [
        ("h", "3.1 Placing an Order"),
        ("p", "Customers may place orders through our website or through an authorized NOL representative. Before completing the purchase, customers should verify the selected model, configuration, accessories, quantity, delivery address, and total price."),
        ("h", "3.2 Order Confirmation"),
        ("p", "After placing an order, customers will receive an electronic acknowledgment containing the order details. An order acknowledgment does not necessarily constitute final acceptance of the order."),
        ("p", "NOL may review orders for payment authorization, availability, shipping eligibility, and suspected errors or fraud."),
        ("p", "Once an order is accepted, the customer will receive confirmation of the applicable order and fulfillment details."),
        ("h", "3.3 Order Errors"),
        ("p", "If NOL identifies a material pricing or product-information error, we will contact the customer and offer the option to accept the corrected order or cancel for a full refund."),
        ("h", "3.4 Order Modifications"),
        ("p", "Requests to modify an order should be submitted as soon as possible. Changes may not be possible once manufacturing, preparation, or shipment has begun. Any additional charges must be disclosed and accepted before the change is processed."),
    ]),
    ("4. Prices, Taxes, and Payments", [
        ("h", "4.1 Pricing"),
        ("p", "All prices displayed on our U.S. website are in U.S. dollars (USD), unless otherwise stated. Prices may change without notice for future orders. Price changes do not affect previously accepted orders unless the customer agrees to a modification."),
        ("h", "4.2 Shipping Charges"),
        ("p", "Standard shipping is [included/not included] in the listed product price for eligible addresses within the 48 contiguous United States. Any additional shipping, access, or special-handling charges will be disclosed before the customer is required to pay."),
        ("h", "4.3 Sales Tax"),
        ("p", "Applicable sales tax will be calculated based on the order and delivery location, subject to relevant state and local tax laws."),
        ("h", "4.4 Payment Methods"),
        ("p", "NOL accepts the payment methods displayed at checkout. Payment processing may be handled by independent payment service providers subject to their applicable terms and privacy policies."),
        ("h", "4.5 Financing"),
        ("p", "Where financing is offered, financing arrangements are provided by independent financing partners. Eligibility, interest rates, repayment terms, and other financing conditions are determined by the relevant provider and disclosed before the customer enters into a financing agreement. NOL does not guarantee financing approval."),
    ]),
]

DELIVERY = ("5. Delivery Area and Shipping", [
    ("h", "5.1 Delivery Coverage"),
    ("p", "NOL's standard delivery service is intended for eligible addresses within the 48 contiguous United States. Delivery to Alaska, Hawaii, U.S. territories, or international destinations is not included unless separately agreed in writing."),
    ("h", "5.2 Delivery Method"),
    ("p", "NOL outdoor kitchens are typically shipped as flat-packed products in multiple packages. Standard delivery is intended to be a two-person threshold delivery service, subject to final service specifications. The precise delivery location, handling arrangements, and limitations will be communicated during the purchasing process."),
    ("p", "Unless explicitly included in the customer's order, delivery does not include:"),
    ("ul", ["Product assembly.", "Installation or anchoring.", "Gas, water, or electrical connections.", "Removal of existing structures.", "Site preparation or construction work.", "Placement in locations that cannot be accessed safely by the delivery team."]),
    ("h", "5.3 Delivery Access"),
    ("p", "Customers must ensure that the delivery address is accessible and provide accurate information about known obstacles that may affect delivery. Potential access limitations include narrow entrances, stairs, steep driveways, restricted truck access, and other physical barriers."),
    ("p", "Where special arrangements are required, NOL will communicate the available options and any applicable additional costs."),
    ("h", "5.4 Delivery Estimates"),
    ("p", "Estimated shipping and delivery times are displayed during the purchase process or communicated in the order confirmation. These estimates depend on product availability, manufacturing schedules, freight transportation, and delivery location."),
    ("p", "NOL will maintain a reasonable basis for advertised shipment timeframes and comply with applicable requirements concerning shipping delays, customer consent, cancellation, and refunds."),
    ("h", "5.5 Delivery Appointment"),
    ("p", "Where required, our delivery partner will contact the customer to coordinate the delivery. Customers may be required to be present or arrange for an authorized recipient."),
    ("h", "5.6 Failed Delivery Attempts"),
    ("p", "If delivery cannot be completed because of inaccurate information, inaccessible premises, or customer unavailability, additional documented delivery charges may apply where permitted by law and appropriately disclosed."),
])

PREORDER = ("6. Pre-Orders and Made-to-Order Products", [
    ("h", "6.1 Pre-Orders"),
    ("p", "Certain NOL products may be offered for pre-order before inventory becomes available. The estimated shipment timeframe and payment requirements will be disclosed before the customer places the order."),
    ("h", "6.2 Made-to-Order Products"),
    ("p", "Some products or configurations may be prepared specifically for an individual order. Customers will be informed before purchase if an item is designated as made-to-order or custom-configured."),
    ("h", "6.3 Delays"),
    ("p", "If NOL determines that an order cannot be shipped within the promised timeframe, we will notify the customer and provide the options required by applicable law, including the opportunity to agree to an updated shipment date or receive a refund."),
    ("h", "6.4 Custom-Order Cancellations"),
    ("p", "Any restrictions or fees relating to custom-made products must be clearly disclosed before purchase and remain subject to applicable law."),
])

DAMAGE = ("7. Delivery Inspection and Shipping Damage", [
    ("h", "7.1 Inspection Upon Delivery"),
    ("p", "Customers are encouraged to inspect the packages upon arrival. If visible shipping damage is discovered, customers should photograph the damage, note it with the delivery carrier where possible, and contact NOL Customer Support promptly."),
    ("h", "7.2 Concealed Damage"),
    ("p", "If damage is discovered after unpacking, customers should contact NOL as soon as reasonably possible. For faster resolution, customers are encouraged to provide:"),
    ("ul", ["Order number.", "Photographs of the damaged item.", "Photographs of the packaging.", "A description of the issue.", "Relevant part numbers, where available."]),
    ("h", "7.3 Missing Components"),
    ("p", "Customers should compare the delivered components against the packing list before assembly. If components are missing, NOL will review the report and arrange an appropriate remedy."),
    ("h", "7.4 Customer Rights"),
    ("p", "Failure to report an issue within a recommended inspection period does not eliminate any rights or remedies that cannot lawfully be restricted. NOL will address confirmed damage, missing components, and incorrect deliveries in accordance with applicable law and its published policies."),
])

ASSEMBLY = [
    ("8. Assembly and Installation", [
        ("h", "8.1 Flat-Pack Delivery"),
        ("p", "NOL outdoor kitchen pods are designed to be delivered in components requiring assembly. Customers must review the applicable installation instructions and ensure the installation site meets the stated requirements."),
        ("h", "8.2 Assembly Requirements"),
        ("p", "Assembly may require multiple people, appropriate tools, lifting assistance, and suitable site conditions. Estimated assembly times are provided for guidance and may vary based on experience, location, product configuration, and site conditions."),
        ("h", "8.3 Site Preparation"),
        ("p", "Unless expressly included in the order, the customer is responsible for preparing a suitable installation area. This may include ensuring that the surface is level, sufficiently stable, and capable of supporting the product under its intended use conditions."),
        ("h", "8.4 Utilities and Professional Connections"),
        ("p", "Depending on the product configuration, installation may require:"),
        ("ul", ["Propane or natural gas connections.", "Electrical connections.", "Water supply.", "Wastewater drainage.", "Structural anchoring."]),
        ("p", "Any work that requires a qualified or licensed professional under applicable law must be performed by an appropriately qualified person. Customers must follow all manufacturer safety instructions."),
        ("h", "8.5 Professional Installation Services"),
        ("p", "Where NOL offers professional installation, the applicable scope, pricing, scheduling, and service terms will be provided separately."),
        ("p", "If installation is performed by an independent contractor, the customer's contractual relationship with that contractor and NOL's responsibilities will be identified in the relevant installation agreement."),
        ("h", "8.6 Unauthorized Modifications"),
        ("p", "Customers should not alter structural, electrical, gas, or safety-critical components except as expressly permitted by the manufacturer. Damage caused by unauthorized modifications may be excluded from warranty coverage to the extent permitted by law."),
    ]),
    ("9. Permits, Local Regulations, and HOA Approval", [
        ("p", "Customers are responsible for checking whether the intended installation requires local permits, inspections, zoning approval, homeowners' association approval, or other site-specific authorization. Requirements may differ by state, municipality, and property."),
        ("p", "Unless expressly agreed otherwise, NOL does not obtain permits or approvals on behalf of customers. Customers should verify all applicable requirements before commencing installation."),
        ("p", "Nothing in this section relieves NOL of responsibilities imposed by applicable product safety or consumer protection laws."),
    ]),
    ("10. Product Safety and Intended Use", [
        ("p", "NOL products must be installed and operated according to the applicable instructions and safety warnings. Customers must observe all required clearances, ventilation requirements, load limits, weather restrictions, and operating procedures."),
        ("h", "10.1 Outdoor Cooking Equipment"),
        ("p", "BBQ grills and other cooking appliances must only be used in configurations and locations approved by their manufacturers and applicable safety requirements. Customers must never use outdoor gas appliances in enclosed or inadequately ventilated areas or contrary to the appliance instructions."),
        ("h", "10.2 Gas Safety"),
        ("p", "Gas appliances must be connected and operated using compatible approved components. Propane cylinders must be stored and used in accordance with the applicable instructions and safety requirements."),
        ("h", "10.3 Electrical Safety"),
        ("p", "Electrical equipment must be connected to suitable power supplies and protected as required by applicable electrical codes and product instructions."),
        ("h", "10.4 Weather Conditions"),
        ("p", "Customers must follow all stated restrictions for wind, severe weather, freezing temperatures, and other environmental conditions."),
        ("h", "10.5 Maintenance"),
        ("p", "Routine cleaning, inspection, and maintenance must be performed in accordance with the applicable product and appliance manuals."),
    ]),
]

WARRANTY = ("11. Warranty", [
    ("h", "11.1 Limited Warranty"),
    ("p", "NOL offers a limited product warranty subject to the terms of the applicable written warranty document. The proposed warranty structure is:"),
    ("table", ["Component", "Proposed coverage"], [["Structural components", "10 years"], ["Powder-coated finishes", "3 years, limited"], ["Integrated appliances", "3 years, limited, subject to final terms"], ["Electrical components", "1 year"]]),
    ("p", "These periods are provisional and must be confirmed before publication."),
    ("h", "11.2 Warranty Start Date"),
    ("p", "The warranty commencement date will be specified in NOL's written Limited Warranty."),
    ("h", "11.3 Warranty Exclusions"),
    ("p", "Warranty coverage may be subject to exclusions concerning improper installation, misuse, unauthorized modifications, failure to maintain the product, ordinary wear, or environmental conditions exceeding documented product limitations, as detailed in the applicable written warranty and subject to law."),
    ("h", "11.4 Warranty Claims"),
    ("p", "Customers may submit warranty claims through [support email or customer portal]. NOL may request relevant photographs, product information, and proof of purchase to investigate the claim."),
    ("h", "11.5 Remedies"),
    ("p", "For an eligible warranty claim, available remedies may include repair, replacement parts, replacement of the affected product, or another remedy specified in the written warranty or required by law."),
    ("h", "11.6 Statutory Rights"),
    ("p", "The limited warranty does not restrict consumer rights or remedies that cannot be excluded under applicable law. The complete written Limited Warranty will be made available to customers before purchase."),
])

RETURNS = ("12. Returns and Refunds", [
    ("h", "12.1 Standard Return Period"),
    ("p", "Subject to the conditions below, customers may request a voluntary return within [14 calendar days] after delivery."),
    ("p", "The final period must be approved and displayed consistently across the website and checkout."),
    ("h", "12.2 Return Eligibility"),
    ("p", "To qualify under NOL's voluntary return policy, products may be required to be unused, unassembled, complete, and returned with their original packaging, subject to the published policy and applicable law. These conditions do not restrict remedies for defective, damaged, or incorrectly supplied products."),
    ("h", "12.3 Return Authorization"),
    ("p", "Customers should contact NOL Customer Support before returning large or freight-shipped products. NOL will provide return instructions and available shipping arrangements."),
    ("h", "12.4 Return Shipping"),
    ("p", "For voluntary returns, return freight and special-handling costs may be the customer's responsibility if clearly disclosed and agreed to before purchase. Different rules apply to defective goods, incorrect products, or other circumstances where NOL is legally responsible for providing a remedy."),
    ("h", "12.5 Restocking Fee"),
    ("p", "A proposed restocking fee of [$500] may apply to qualifying voluntary returns, subject to final approval, clear pre-purchase disclosure, and applicable law."),
    ("h", "12.6 Return Inspection"),
    ("p", "Returned products may be inspected to verify condition and completeness. Any permitted adjustment to a voluntary return refund must be based on the published policy, the condition of the returned goods, and applicable law."),
    ("h", "12.7 Refund Processing"),
    ("p", "Approved refunds will be issued to the original payment method where reasonably possible, within the timeframe required by applicable law. NOL will communicate the refund status to the customer."),
])

CANCEL = ("13. Order Cancellation", [
    ("h", "13.1 Cancellation Within 24 Hours"),
    ("p", "Under the proposed NOL cancellation policy, customers may cancel an order within 24 hours of placement without a cancellation fee, provided the cancellation is received and processed in accordance with the policy."),
    ("h", "13.2 Cancellation After 24 Hours"),
    ("p", "A proposed cancellation fee of [10% of the order value] may apply to eligible customer-requested cancellations after the initial cancellation period. This provision requires legal review and appropriate pre-purchase disclosure."),
    ("h", "13.3 Orders Already Shipped"),
    ("p", "If an order has already shipped, cancellation may need to be handled through the return process. Permitted freight, recall, or restocking charges will be disclosed in advance where applicable."),
    ("h", "13.4 Cancellation by NOL"),
    ("p", "If NOL cancels an order due to inability to supply the product or another issue for which the customer is entitled to a refund, NOL will provide the appropriate refund in accordance with applicable law."),
])

PARTS = ("14. Replacement Parts and Product Support", [
    ("p", "NOL aims to provide access to appropriate replacement components for its outdoor kitchen systems. Customers requesting parts should provide the product model, serial number where applicable, and a description of the component. Availability and pricing of replacement parts may vary."),
    ("p", "Replacement parts supplied under an approved warranty claim will be handled in accordance with the applicable warranty."),
])

REGISTER = ("15. Product Registration", [
    ("p", "NOL may provide optional online product registration to support warranty administration, product identification, and customer service. Registration requirements will be explained in the applicable warranty documentation. Failure to register a product will not invalidate warranty rights where registration cannot lawfully be required."),
])

RISK = ("16. Risk of Loss and Ownership", [
    ("p", "Responsibility for loss or damage during transportation will be allocated according to applicable law and the relevant delivery arrangements. Any transfer of risk and ownership will be subject to applicable law, payment status, and the terms of the sale."),
    ("p", "Customers should promptly report delivery issues so that NOL can investigate and coordinate appropriate remedies."),
])

TAIL = [
    ("17. Liability", [
        ("p", "To the extent permitted by applicable law, NOL shall not be liable for indirect, incidental, special, or consequential damages arising from the purchase or use of its products, except where such limitations are prohibited."),
        ("p", "Nothing in these Terms excludes or limits liability for personal injury, product liability, fraud, intentional misconduct, or other matters where exclusion or limitation is not permitted by law. Any contractual limitation of liability is subject to mandatory consumer protection requirements."),
    ]),
    ("18. Events Beyond Reasonable Control", [
        ("p", "NOL will not be responsible for a failure or delay in performance to the extent caused by events beyond its reasonable control, subject to applicable law. Such events may include natural disasters, major transportation disruptions, governmental restrictions, or widespread supply-chain interruptions."),
        ("p", "NOL will communicate material impacts on customer orders and provide cancellation, refund, or delay options where legally required."),
    ]),
    ("19. Customer Service and Complaints", [
        ("p", "Customers may contact NOL regarding orders, delivery, installation, product defects, warranty matters, or other concerns."),
        ("dl", [["Customer Support Email", "[Insert]"], ["Telephone", "[Insert]"], ["Support Hours", "[Insert]"], ["Customer Support Portal", "[Insert]"]]),
        ("p", "Customers should include their order number when contacting support. NOL will make reasonable efforts to respond promptly and resolve concerns fairly."),
    ]),
    ("20. Promotions, Discount Codes, and Special Offers", [
        ("p", "Promotions are subject to the eligibility requirements, duration, and conditions communicated with each offer."),
        ("p", "Discounts may not be combined unless expressly stated."),
        ("p", "NOL may correct genuine technical or pricing errors and will honor applicable consumer protection laws. Any referral, loyalty, or customer incentive program will be governed by separately published program terms."),
    ]),
    ("21. Website Use and Intellectual Property", [
        ("p", "All NOL website content, including trademarks, product descriptions, photographs, illustrations, videos, and design materials, is owned by NOL or its licensors unless otherwise indicated."),
        ("p", "Customers may use the website for lawful personal and purchasing purposes. Unauthorized commercial reproduction or distribution of protected content is prohibited."),
    ]),
]

PRIVACY_22 = ("22. Privacy and Electronic Communications", [
    ("p", "Customer information is collected and processed in accordance with NOL's Privacy Policy and applicable privacy laws."),
    ("p", "Transactional communications may include order confirmation, payment status, shipment updates, delivery coordination, and warranty information."),
    ("p", "Marketing communications will be sent in accordance with applicable consent and unsubscribe requirements."),
])

END = [
    ("23. Governing Law and Dispute Resolution", [
        ("p", "These Terms shall be governed by the laws of [insert applicable U.S. state], without limiting non-waivable consumer rights under applicable law."),
        ("p", "The parties agree that disputes will be handled according to [insert approved dispute resolution and venue provisions]."),
        ("p", "Any arbitration, class-action waiver, or other dispute resolution provision must be reviewed and approved by qualified U.S. legal counsel before inclusion."),
    ]),
    ("24. Changes to These Terms", [
        ("p", "NOL may update these Terms from time to time. The updated version will be posted on the website with its effective date. Unless otherwise agreed or legally permitted, changes will not retroactively alter the terms of previously accepted purchases."),
    ]),
    ("25. Severability and Entire Agreement", [
        ("p", "If any provision of these Terms is found invalid or unenforceable, the remaining provisions will continue in effect to the extent permitted by law."),
        ("p", "These Terms, together with the applicable product description, accepted order, and incorporated policies, form the agreement between NOL and the customer regarding the purchase. Nothing in this agreement excludes rights or obligations that cannot lawfully be waived."),
    ]),
    ("26. Contact Information", [
        ("dl", [["Company", "NOL, Nordic Outdoor Living"], ["Legal Entity", "[Full registered company name]"], ["Address", "[Registered business address]"], ["Email", "[Customer support email]"], ["Telephone", "[Customer support phone number]"], ["Website", "[Website URL]"]]),
    ]),
]

CONTACT_SHORT = ("Contact", [
    ("p", "Questions about this policy? Email [Customer support email] and include your order number if you have one."),
])

PRIVACY_PENDING = [(t, [("p", "[Privacy Policy text to be supplied by NOL and reviewed by U.S. legal counsel.]")]) for t in
                   ["Information we collect", "How we use your information", "Cookies and tracking", "Sharing with service providers", "Your choices and rights", "Data retention and security", "Children's privacy", "Changes to this policy"]]


def strip_num(sec):
    """Section reused on a standalone page: drop the T&C numbering so the page reads on its own."""
    t, blocks = sec
    t = re.sub(r"^\d+\.\s+", "", t)
    out = []
    for b in blocks:
        if b[0] == "h":
            out.append(("h", re.sub(r"^\d+\.\d+\s+", "", b[1])))
        else:
            out.append(b)
    return (t, out)


PAGES = [
    {"file": "terms.html", "short": "Terms & Conditions", "title": "Terms & Conditions",
     "lede": "The terms that apply when you order from NOL.",
     "sections": GENERAL + [DELIVERY, PREORDER, DAMAGE] + ASSEMBLY + [WARRANTY, RETURNS, CANCEL, PARTS, REGISTER, RISK] + TAIL + [PRIVACY_22] + END,
     "src": None, "toc": True},
    {"file": "shipping.html", "short": "Shipping & Delivery", "title": "Shipping & Delivery",
     "lede": "Where we deliver, how your POD arrives and what to check when it does.",
     "sections": [strip_num(s) for s in [DELIVERY, DAMAGE, RISK]] + [CONTACT_SHORT],
     "src": "sections 5, 7 and 16", "toc": False},
    {"file": "returns.html", "short": "Returns & Refunds", "title": "Returns & Refunds",
     "lede": "How returns, refunds and cancellations work.",
     "sections": [strip_num(s) for s in [RETURNS, CANCEL]] + [CONTACT_SHORT],
     "src": "sections 12 and 13", "toc": False},
    {"file": "warranty.html", "short": "Limited Warranty", "title": "Limited Warranty",
     "lede": "What the NOL Limited Warranty covers and how to make a claim.",
     "sections": [strip_num(s) for s in [WARRANTY, PARTS, REGISTER]] + [CONTACT_SHORT],
     "src": "sections 11, 14 and 15", "toc": False},
    {"file": "privacy.html", "short": "Privacy Policy", "title": "Privacy Policy",
     "lede": "How NOL collects, uses and protects your information.",
     "sections": [strip_num(PRIVACY_22)] + PRIVACY_PENDING + [CONTACT_SHORT],
     "src": "section 22", "toc": False},
]


# ---------- Rendering ----------
def text(s):
    s = html.escape(s, quote=False)
    return re.sub(r"\[([^\]]+)\]", r'<mark class="ph">[\1]</mark>', s)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def render_blocks(blocks):
    out = []
    for b in blocks:
        k = b[0]
        if k == "h":
            out.append("<h3>%s</h3>" % text(b[1]))
        elif k == "p":
            out.append("<p>%s</p>" % text(b[1]))
        elif k == "ul":
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % text(i) for i in b[1]))
        elif k == "dl":
            out.append('<dl class="pol-dl">%s</dl>' % "".join("<dt>%s</dt><dd>%s</dd>" % (text(a), text(v)) for a, v in b[1]))
        elif k == "table":
            head = "".join('<th scope="col">%s</th>' % text(h) for h in b[1])
            rows = "".join("<tr><th scope=\"row\">%s</th><td>%s</td></tr>" % (text(r[0]), text(r[1])) for r in b[2])
            out.append('<div class="pol-table"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (head, rows))
    return "\n        ".join(out)


HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title} | Nordic Outdoor Living</title>
<meta name="description" content="{lede}">
<!-- Prototype hosted for review: keep it out of search results. Remove on the live store. -->
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#f3f3f0">
<link rel="icon" type="image/png" href="assets/brand/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:opsz,wght@6..144,300..700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/store.css">
</head>
<body class="pol-page">
<!-- Generated by tools/policies.py from NOL's draft Terms & Conditions. Edit the script, not this file. -->

<header class="hd" id="hd">
  <div class="hd-in">
    <a class="mark" href="index.html" aria-label="Nordic Outdoor Living home"><span class="lockup" aria-hidden="true"></span></a>
    <nav class="hd-nav" aria-label="Main">
      <a href="index.html#pod">The POD</a>
      <a href="index.html#closer">Up close</a>
      <a href="index.html#delivery">Delivery</a>
      <a href="index.html#faq">Help</a>
    </nav>
    <a class="pill pill-dark" href="product.html" data-cta="header_reserve">Order now · <span data-price></span></a>
  </div>
</header>

<main id="top" class="pol">
  <div class="wrap pol-grid">
    <aside class="pol-side" aria-label="Policies">
      <p class="eyebrow">Policies</p>
      <nav class="pol-nav">
{nav}
      </nav>
    </aside>
    <article class="pol-body">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span aria-current="page">{short}</span></nav>
      <h1>{title}</h1>
      <p class="pol-lede">{lede}</p>
      <div class="pol-draft" role="note"><b>Draft, pending legal review.</b> This text is NOL's working draft and is not for publication until NOL approves it. Highlighted items in brackets are still to be confirmed.</div>
      <dl class="pol-meta"><div><dt>Effective date</dt><dd><mark class="ph">[Insert date]</mark></dd></div><div><dt>Last updated</dt><dd><mark class="ph">[Insert date]</mark></dd></div>{src}</dl>
{toc}
{body}
      <p class="pol-end">End of draft. Subject to legal review and commercial approval.</p>
    </article>
  </div>
</main>

<footer class="ft">
  <div class="wrap">
    <div class="ft-grid">
      <form class="ft-news" id="newsForm" novalidate>
        <b>News from NOL</b>
        <label class="sr-only" for="newsEmail">Email</label>
        <input id="newsEmail" type="email" placeholder="Your email" autocomplete="email">
        <button class="pill pill-dark" type="submit">Subscribe</button>
        <p class="msg" aria-live="polite"></p>
      </form>
      <div><h4>Shop</h4><a href="product.html">NOL POD</a><a href="index.html#closer">Features</a><a href="product.html#specs">Specifications</a></div>
      <div><h4>Support</h4><a href="index.html#faq">FAQ</a><a href="index.html#callback">Contact us</a><a href="index.html#delivery">Delivery</a><a href="mailto:support@nolshop.com">support@nolshop.com</a></div>
      <div><h4>Policies</h4>{footpol}</div>
    </div>
    <p class="ft-word" aria-hidden="true"><span class="lockup"></span></p>
    <div class="ft-base"><span>© 2026 Nordic Outdoor Living</span><span>Cook, store and gather in one landscape centerpiece.</span></div>
  </div>
</footer>

<script src="assets/js/store.js" defer></script>
</body>
</html>
"""


def build(pg):
    nav = "\n".join('        <a href="%s"%s>%s</a>' % (p["file"], ' aria-current="page"' if p is pg else "", html.escape(p["short"])) for p in PAGES)
    footpol = "".join('<a href="%s">%s</a>' % (p["file"], html.escape(p["short"])) for p in PAGES)
    src = ""
    if pg["src"]:
        src = '<div><dt>Source</dt><dd>Draft Terms &amp; Conditions, %s. <a href="terms.html">Read the full terms</a></dd></div>' % pg["src"]
    toc = ""
    if pg["toc"]:
        items = "".join('<li><a href="#%s">%s</a></li>' % (slug(t), text(t)) for t, _ in pg["sections"])
        toc = '      <details class="pol-toc"><summary>Contents</summary><ol>%s</ol></details>' % items
    body = "\n".join('      <section class="pol-sec" id="%s">\n        <h2>%s</h2>\n        %s\n      </section>' % (slug(t), text(t), render_blocks(b)) for t, b in pg["sections"])
    return HEAD.format(title=html.escape(pg["title"]), short=html.escape(pg["short"]), lede=html.escape(pg["lede"]),
                       nav=nav, footpol=footpol, src=src, toc=toc, body=body)


if __name__ == "__main__":
    for pg in PAGES:
        open(pg["file"], "w").write(build(pg))
        print("wrote", pg["file"])
