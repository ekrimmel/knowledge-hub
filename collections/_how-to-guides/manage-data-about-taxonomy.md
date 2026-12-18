---
title: Manage data about taxonomy
description: This page contains general information about community practices for managing data about taxonomy, and also aggregates links to additional resources with more specific information.
topics: [taxonomy]
status: draft
contributors: ["Erica Krimmel", "Holly Little"]
last_modified_at: 2026-12-16
---

## Content to expand on

Taxonomic data are stored differently in different [Collections Management Systems](https://paleo-data.github.io/knowledge-hub/how-to-guides). Options include:
- Multiple flat hierarchical trees for each taxon (Arctos, Symbiota)
- Hierarchy through parent-child relationships, with stepchildren / synonyms (MS SQLServer, Specify)
- Hierarchy through parent-child relationships (EMu, Specify)
- Fields for each rank that are not connected - flat structure (MCZbase, Access)
- Pseudo-hierarchy - not explicitly linked across entries in tree (EMu - NMNH)

Taxonomic authorities are a critical resource for collections management because they provide information about valid and invalid names curated by taxonomic experts. Different general strategies for using taxonomic authorities include:
- For a given species identification in the collection, use the taxonomic authority to get information about higher taxonomy, e.g. family level and above.
- Look up synonymous names in the taxonomic authority.
- Create a custom taxonomic dictionary on other existing taxonomy authorities.
- Track opinions from taxonomic authority as a way to provide more information about the validity (or lack thereof) of specimen identifications.
- Include links to identifiers maintained by a taxonomic authority (e.g. AphiaIDs from WoRMS) for taxon concepts

Including scientific authorship alongside the taxonomy for species-level identifications is a common practice in paleo collections, and an important way to disambiguate homonyms across the broader landscape of neontological and fossil taxonomy.

Across paleo collections, we lack a good method for dealing with higher classification for taxa where this is unknown, e.g. for many ichnofossils. The most common strategy is to leave fields related to higher classification blank, although some collections prefer to record "incertae sedis, "or "indet."/"indeterminate" in these fields. The ICZN (1999) recognizes "incertae sedis" but recommends attaching the highest known taxonomic level, e.g. "Cephalopoda incertae sedis." 

Unranked clades also pose a challenges in fossil taxonomy. Not only are many databases unable to handle the data structure of unranked clades, but it can also be hard to determine how many clades a specimen belongs to. Furthermore, clades intersect with Linnean taxonomy in varied and often inconsistent ways. Currently, many paleo collections are managing data about unranked clades eitey by shoehorning them into fields designed for Linnean taxonomy or into a notes field. Both of these options limit discoverability.

Identification qualifiers–such as "cf.", "aff.", "sp. A," "sp. etxc.", etc.– are especially important in paleo collections. Figure 1 in [Sigovini et al. 2016](../_data/resources/sigovini-et-al-2016.yml) offers a good framework for how to use qualifiers in taxonomy.

## Nomenclatural codes

Nomenclatural codes set the rules for publishing scientific names and fixing them to type specimens. They don't decide which classification is correct. Two codes cover most fossils:

| Code | Covers | Current edition |
| - | - | - |
| International Code of Zoological Nomenclature (ICZN) | Animals, including fossil animals and trace fossils (ichnotaxa) | Fourth edition, in effect since 2000, with later amendments |
| International Code of Nomenclature for algae, fungi, and plants (ICN or ICNafp) | Algae, fungi, and plants, including fossils | Madrid Code, published 2025 |

Some protists have been treated under both codes, so check which one applies to a name.

Codes matter for collections data because:
- **The same idea has different terms.** A currently used name is "valid" under the ICZN and "accepted" or "correct" under the ICN. Record the code in {% include glossary term="nomenclaturalCode" namespace="dwc" %} when a collection spans both.
- **Kinds of types differ.** For example, only the ICN recognizes epitypes. Use terms from the relevant code in {% include glossary term="typeStatus" namespace="dwc" %}.
- **Type data need to be findable.** For new fossil-species published from 1 January 2026, the Madrid Code (Art. 40.8) requires authors to state where the holotype sits within the rock, sediment, or preparation. Keep this information, such as slide coordinates, with the specimen record.
- **Part and counterpart are one specimen.** The Madrid Code (Art. 8) treats the two halves of a split rock as the same specimen. Make sure catalog records link them.

{% include resource_card filename='iczn-1999.yml' %}
{% include resource_card filename='madrid-code.yml' %}
{% include resource_card filename='iop-fossil-plant-nomenclature.yml' %}
{% include resource_card filename='iop-madrid-code-holotypes.yml' %}

## Resources for taxonomy

{% include taxonomic_resource_overview %}

### Higher taxonomy across fossil taxonomic groups

{% include resource_card filename='worms.yml' %}
{% include resource_card filename='irmng.yml' %}
{% include resource_card filename='col.yml' %}
{% include resource_card filename='pbdb.yml' %}
{% include resource_card filename='itis.yml' %}
{% include resource_card filename='bugguide.yml' %}

### Micropaleontology
See Paleobotany (below) for pollen and spores.

{% include resource_card filename='foraminifera.yml' %}
{% include resource_card filename='worms.yml' %}
{% include resource_card filename='irmng.yml' %}
{% include resource_card filename='col.yml' %}
{% include resource_card filename='pbdb.yml' %}

### Ichnology/Trace fossils

{% include resource_card filename='carpenter-et-al-1994.yml' %}
{% include resource_card filename='lockley-peterson-2003.yml' %}
{% include resource_card filename='irmng.yml' %}
{% include resource_card filename='pbdb.yml' %}

### Invertebrate paleontology

{% include resource_card filename='treatise-ip.yml' %}
{% include resource_card filename='bouchet-et-al-2010.yml' %}
{% include resource_card filename='bouchet-et-al-2017.yml' %}
{% include resource_card filename='carter-et-al-2011.yml' %}
{% include resource_card filename='coan-et-al-2000.yml' %}
{% include resource_card filename='coan-scott-2012.yml' %}
{% include resource_card filename='texas-cretaceous.yml' %}
{% include resource_card filename='blake-lissner-1996.yml' %}
{% include resource_card filename='ponder-et-al-2020.yml' %}
{% include resource_card filename='worms.yml' %}
{% include resource_card filename='irmng.yml' %}
{% include resource_card filename='col.yml' %}
{% include resource_card filename='pbdb.yml' %}

### Paleobotany
Including palynology.

{% include resource_card filename='ifpni.yml' %}
{% include resource_card filename='ipni.yml' %}
{% include resource_card filename='index-fossil-plants-1.yml' %}
{% include resource_card filename='index-fossil-plants-2.yml' %}
{% include resource_card filename='index-fossil-plants-3.yml' %}
{% include resource_card filename='index-fossil-plants-4.yml' %}
{% include resource_card filename='genera-fossil-spores.yml' %}
{% include resource_card filename='algaebase.yml' %}
{% include resource_card filename='bryonames.yml' %}
{% include resource_card filename='species-fungorum.yml' %}
{% include resource_card filename='pteridoportal.yml' %}
{% include resource_card filename='bhl.yml' %}
{% include resource_card filename='worms.yml' %}
{% include resource_card filename='irmng.yml' %}
{% include resource_card filename='col.yml' %}
{% include resource_card filename='pbdb.yml' %}
{% include resource_card filename='itis.yml' %}

### Vertebrates

{% include resource_card filename='mckenna-bell-1997.yml' %}
{% include resource_card filename='carroll-1988.yml' %}
{% include resource_card filename='sues-2019.yml' %}
{% include resource_card filename='benton-2015.yml' %}
{% include resource_card filename='kemp-2004.yml' %}
{% include resource_card filename='kammerer-et-al-2011.yml' %}
{% include resource_card filename='kielan-et-al-2004.yml' %}
{% include resource_card filename='nelson-et-al-2016.yml' %}
{% include resource_card filename='mikko-phylogeny.yml' %}
{% include resource_card filename='cretaceous-madagascar.yml' %}
{% include resource_card filename='eol.yml' %}
{% include resource_card filename='worms.yml' %}
{% include resource_card filename='irmng.yml' %}
{% include resource_card filename='col.yml' %}
{% include resource_card filename='pbdb.yml' %}

{% include resource_list topics='taxonomy' %}
