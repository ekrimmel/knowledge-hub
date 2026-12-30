---
title: Use Darwin Core
description: This page contains detailed information about how to use the Darwin Core standard for paleo data, and also aggregates links to additional resources with more information.
topics: [darwin core, data standard]
status: published
contributors: ["Erica Krimmel", "Holly Little", "Lindsay Walker", "Talia Karim"]
last_modified_at: 2026-12-30
---

Darwin Core is a [data standard]({{ "/explanations/data-standard" | relative_url }}) commonly used by natural history collections to share geo- and bio-diversity data, and used by data aggregators (e.g. Global Biodiversity Information Facility) to publish such data. Paleo collections commonly use DwC, and this guide is designed to provide domain-specific context for doing so. The list of terms below is fetched regularly from the DwC terms maintained by [TDWG](https://dwc.tdwg.org/terms/), and presented here alongside guidance for how to interpret each term for fossil specimens.

## DwC paleo implementation guide

Terms are grouped by class, in the same order as TDWG's {% include resource_link filename='dwc-qrg.yml' %}. Select a class to see its terms, then select a term to see its guidance. The information presented as `Identifier`, `Definition`, `Notes`, and `Examples` comes directly from TDWG. This guide tags each term with a paleo status:

{% include vocabulary_list vocab='paleo-status' %}

Terms with a second tag, **paleo-specific guidance**, have paleo usage text that adds to TDWG's definition. This tag can appear alongside any status.

{: .notice--warning }
This list intentionally leaves out classes that do not apply to fossil specimens or are functionally retired (even though some may sound relevant): _{% include dwc_guide_excluded %}_. See TDWG for the [complete list of Darwin Core terms](https://dwc.tdwg.org/terms/).

{% include dwc_guide %}

{% include resource_list topics='darwin core' %}