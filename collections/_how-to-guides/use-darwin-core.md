---
title: Use Darwin Core
description: This page contains detailed information about how to use the Darwin Core standard for paleo data, and also aggregates links to additional resources with more information.
topics: [darwin core, data standard]
status: published
contributors: []
last_modified_at: 2026-12-17
---

Darwin Core is a [data standard]({{ "/explanations/data-standard" | relative_url }}) commonly used by natural history collections to exchange biodiversity data, and data aggregators such as the Global Biodiversity Information Facility publish Darwin Core data. Paleo collections commonly use DwC, and this guide is designed to provide domain-specific context for doing so. The list of terms below is fetched regularly from the Darwin Core terms maintained by [TDWG](https://dwc.tdwg.org/terms/), and presented here alongside guidance for how to interpret each term for fossil specimens.

## DwC paleo implementation guide

Terms are grouped by class, in the same order as TDWG's {% include resource_link filename='dwc-qrg.yml' %}. Select a class to see its terms, then select a term to see its guidance. The information presented as `Identifier`, `Definition`, `Notes`, and `Examples` comes directly from TDWG. This guide tags each term with a paleo status:

{% include vocabulary_list vocab='paleo-status' %}

{: .notice--warning }
This list intentionally leaves out classes that do not apply to fossil specimens, or that are not needed to describe them: _{% include dwc_guide_excluded %}_. See TDWG for the [complete list of Darwin Core terms](https://dwc.tdwg.org/terms/).

{% include dwc_guide %}

{% include resource_list topics='darwin core' %}
