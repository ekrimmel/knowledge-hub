print("Loading utils")

import copy
import hashlib
import io
import re
from datetime import datetime
from pathlib import Path

import pandas as pd
import yaml
from unidecode import unidecode

from const import BASEPATH, GLOSSARY, IS_GITHUB, TAGS


def autolink(text: str, fmt: str = "markdown", class_: str = None) -> str:
    """Locates and adds anchor tags to external links in text"""
    for url in set(re.findall(r"https?://[^\s]+", text)):
        strip_chars = ",."
        if "(" not in url:
            strip_chars += ")"
        url = url.rstrip(strip_chars)
        if fmt == "html" and class_:
            text = text.replace(url, f'<a href="{url}" class="{class_}">{url}</a>')
        elif fmt == "html":
            text = text.replace(url, f'<a href="{url}">{url}</a>')
        elif fmt == "markdown":
            text = text.replace(url, f"[{url}]({url})")
    return text


def split_path(path: Path) -> list:
    """Splits a path into segments"""
    segments = []
    while path != path.parent:
        segments.insert(0, path.name)
        path = path.parent
    segments.insert(0, str(path))
    return segments


def read_fm(path: Path) -> dict:
    """Parses the Jekyll front matter in a markdown file"""
    with open(path, encoding="utf-8") as f:
        try:
            return yaml.safe_load(f.read().lstrip("---").split("---")[0])
        except Exception as exc:
            raise ValueError(path) from exc


def read_fms(path: Path) -> dict:
    """Read page front_matters, omitting the vendor directory used by GitHub actions"""
    fms = {}
    for path in path.glob("**/*.md"):
        if "vendor" not in split_path(path) and path.name != "README.md":
            fm = read_fm(path)
            fm["path"] = path
            fms[fm["title"]] = fm
    return fms


def to_slug(val: str) -> str:
    """Constructs a Python attribute string from the given value"""
    val = val.replace("/", "")
    val = unidecode(val)
    val = re.sub(r'["\']', "", val)
    val = re.sub(r"[^A-z\d]+", "_", val)
    val = re.sub(r"([A-Z])(?!(?:[A-Za-z_]|$))", r"_\1", val)
    val = re.sub(r"(?<![A-Z_])([A-Z])", r"_\1", val)
    val = re.sub(r"(?<![\d_])([\d])", r"_\1", val)
    val = re.sub(r"_+", "_", val)
    return val.lower().strip("_").replace("_", "-")


def write_fm(fm: dict) -> str:
    """Writes Jekyll front matter to a markdown file"""
    fm = "\n".join(["---", yaml.dump(fm, sort_keys=False).rstrip(), "---", ""])
    fm = re.sub(r": '(\d{4}-\d{2}-\d{2})'", r": \1", fm)
    return fm


def compute_urls(fms: dict) -> dict:
    """Computes the root-relative URL to a page in the Jekyll site

    These URLs can be used in anchors in Jekyll page templates. They must be
    accompanied by the relative_url filter.
    """
    for _, fm in fms.items():

        key = None
        segments = split_path(fm["path"])

        # Collections get their own sidebar
        if "collections" in segments:
            path = segments[segments.index("collections") + 1 :]
            path[0] = path[0].lstrip("_")
            path[-1] = Path(path[-1]).stem
            key = path[0]
            heading = path[-2]
            if path[-1] == "index":
                path = path[:-1]

        # Build paths to non-collection content using the parent attribute
        else:
            path = [fm["path"].stem]
            if path[0] == "index":
                path.insert(0, to_slug(fm["title"]))

            try:
                parent = fms[fm["parent"]]
            except KeyError:
                parent = None

            while parent:
                path.insert(0, to_slug(parent["title"]))
                try:
                    parent = fms[fms["parent"]]
                except KeyError:
                    break

            # Omit site index
            if len(path) == 2 and path[-1] == "index":
                path = path[1:]

            # Omit index
            if path[-1] == "index":
                path = path[:-1]

            # Include direct descendants of home in the main navigation
            heading = None
            if len(path) == 1:
                key = "main"

        # Add navigation info to fm
        fm["key"] = key
        fm["heading"] = heading
        fm["url"] = "/" + "/".join(path)

        # NOTE: If internal links need to be converted to use the link tag (for
        # example, to take advantage of the link checking ability of that tag),
        # use the full path to the original file, including extension and excluding
        # the collections folder for items on that path.

    return fms


def index_tags(fms: dict, key: str = "tags", tagged: list = None) -> dict:
    """Indexes front matter tags"""

    if tagged is None:
        tagged = []

    valid_tags = {t[key.rstrip("s")] for t in TAGS}

    # Get tags from front matter of pages
    for fm in fms.values():
        tags = fm.get(key, [])
        if tags:
            if not isinstance(tags, list):
                tags = [tags]
            invalid = set(tags) - valid_tags
            if invalid:
                print(f" {fm['path']}: Omitted invalid tags {invalid}")
                tags = sorted(set(tags) & valid_tags)
            if tags and fm.get("status") == "published":
                tagged.append(
                    {
                        "title": fm["title"],
                        "kind": fm["heading"].replace("-", " ").rstrip("s"),
                        "annotation": fm.get("description", ""),
                        "url": fm["url"],
                        "tags": tags,
                    }
                )

    # Get tags from resources
    for path in (BASEPATH / "_data" / "resources-updated").glob("*.yml"):
        with open(path, encoding="utf-8") as f:
            resource = yaml.safe_load(f)
            resource["kind"] = "resource"
            resource["annoutation"] = resource.get("annotation", "")
            resource["url"] = (
                resource["access_url"] if resource["access_url"] else resource["doi"]
            )
            resource["tags"] = resource[key]
            tagged.append(
                {
                    k: v
                    for k, v in resource.items()
                    if k in {"title", "kind", "annotation", "url", "tags"}
                }
            )

    tagged.sort(key=lambda t: t["title"])
    with open(BASEPATH / "_data" / f"indexed.yml", "w", encoding="utf-8") as f:
        yaml.safe_dump(tagged, f, sort_keys=False)

    return tags


def build_nav(
    fms: dict,
    headers: dict = None,
    include_main: list = None,
    exclude_main: list = None,
    exclude_sidebar: list = None,
) -> None:
    """Builds a navigation sidebar"""
    if headers is None:
        headers = {}

    nav = {}

    # Order front matter based on top-level pages
    parents = {}
    for title, fm in fms.items():
        if fm["path"]:
            parents.setdefault(fm["path"].parent, []).append(fm)
    main = parents[sorted(parents, key=lambda p: len(str(p)))[0]]
    main.sort(key=lambda p: p.get("nav_order", 100000))

    for fm in main:
        if fm["path"].name not in {"index.md", "test.md"}:

            # Build topbar navigation
            if (
                not (include_main or exclude_main)
                or (include_main and fm["path"].name in include_main)
                or (exclude_main and fm["path"].name not in exclude_main)
            ):
                nav.setdefault("main", []).append(
                    {"title": fm["title"], "url": fm["url"]}
                )

            # Build sidebar navigation
            if not exclude_sidebar or fm["path"].name not in exclude_sidebar:
                nav.setdefault("sidebar", []).append(
                    {"title": fm["title"], "url": fm["url"]}
                )

    fms = dict(
        sorted(
            fms.items(),
            key=lambda kv: (kv[1].get("nav_order", 100), kv[1]["title"].lower()),
        )
    )

    # Add top-level pages from collections to navigation
    children = {}
    for title, fm in fms.items():
        if (
            not fm.get("nav_exclude")
            and fm.get("status") == "published"
            and fm["key"]
            and fm["heading"]
        ):
            try:
                heading = headers[fm["heading"]]
            except KeyError:
                heading = " ".join(fm["heading"].split("-")).title()
            page = {"title": fm.get("display_title", title), "url": fm["url"]}

            # Only top-level pages should be pulled in at this point
            try:
                group = [g for g in nav.get("sidebar", []) if g["title"] == heading][0]
            except IndexError:
                pass
            else:
                group.setdefault("children", []).append(page)
                children[title] = page

    # Add pages that specify a parent to navigation
    while True:
        last = len(fms)
        for title, fm in fms.items():
            if (
                title not in children
                and not fm.get("nav_exclude")
                and fm.get("parent") in children
            ):
                page = {"title": fm.get("display_title", title), "url": fm["url"]}
                children[fm.get("parent")].setdefault("children", []).append(page)
                children[title] = page
        fms = {k: v for k, v in fms.items() if k not in children}
        if len(fms) == last:
            break

    fpath = BASEPATH / "_data" / "navigation.yml"
    with open(fpath, "w", encoding="utf-8") as f:
        yaml.dump(nav, f, sort_keys=False)


def add_tooltips(path, glossary=None, exclude=(".github", "README.md", "vendor")):
    """Adds definitions as tooltips"""

    try:
        with open(BASEPATH / "_data" / "test.txt") as f:
            test_files = f.read().strip().splitlines()
    except FileNotFoundError:
        test_files = ["test.md"]
    else:
        print("Test files:", test_files)

    if glossary is None:
        glossary = GLOSSARY

    # Build pattern to find elements that should not include tooltips
    subpatterns = (
        r"#.*?\n",  # markdown headers
        r"\[.*?\]\(.*?\)",  # markdown links
        r"\|.*\|",  # markdown tables
        r"{%.*?%}",  # Jekyll includes
        r"{{.*?}}",  # Jekyll tags
        r"<a .*?>.*?</a>",  # HTML anchor tags
        r"https?:\/\/(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&//=]*)",  # URLs (modified from https://stackoverflow.com/a/3809435)
    )
    pattern = f"({'|'.join(subpatterns)})"

    for path in path.glob("**/*.md"):

        # This function modifies the markdown files. The modified files should not
        # be committed, so it only runs on test.md if run locally.
        if not IS_GITHUB and path.name not in test_files:
            continue

        # Skip files including any of the exclude keywords
        if any((s in str(path).split("/") for s in exclude)):
            print(f" {path}: Skipped tooltip check")
            continue

        # Create a copy of the glossary. Terms are removed as they are found so that
        # only the first occurrence in each document has the tooltip.
        glossary_ = glossary.copy()
        found = {}

        with open(path, encoding="utf-8") as f:
            try:
                _, fm, content = f.read().split("---", 2)
            except Exception as exc:
                raise ValueError(f"No YAML header: {path}") from exc
            else:
                fm_ = yaml.safe_load(fm)
            parts = re.split(pattern, content)
            for i, part in enumerate(parts):
                if not re.match(pattern, part):
                    for key in sorted(glossary_, key=len):
                        # Find the first match for the term in the part
                        match = re.search(rf"\b{key}s?\b", part, flags=re.I)
                        if match is not None:
                            # Use the matched term so that case is preserved
                            term = match.group()
                            try:
                                namespace, term = term.split(":")
                            except ValueError:
                                namespace = ""
                            if fm_.get("highlight_all_terms") or not found.get(key):
                                parts[i] = re.sub(
                                    rf"\b{match.group()}\b",
                                    f'{{% include glossary term="{term}" namespace="{namespace}" %}}',
                                    parts[i],
                                    count=1,
                                )
                            part = parts[i]
                            found[key] = True
            content_ = "---" + fm + "---" + "".join(parts)

            num_includes = content_.count("% include glossary")
            if num_includes:
                print(f" {path}: Added {num_includes} tooltips")

        # Do not mess with the file unless it has been changed
        if content != content_:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content_)


# Fields in _data/glossaries/dwc.yml that people write by hand
PALEO_FIELDS = {
    "paleoStatus": "not yet reviewed",
    "paleoUsage": "",
    "paleoExamples": [],
}

# Namespaces included in the Darwin Core implementation guide by default. Other
# terms join the guide if someone adds a paleoStatus to them in dwc.yml.
GUIDE_NAMESPACES = {"dwc", "dc", "chrono", "chronoiri"}

# Terms in those namespaces to leave out by default. dcterms:language takes an IRI, so it
# is the equivalent of a dwciri term. The guide includes dc:language instead.
GUIDE_EXCLUDED = {"http://purl.org/dc/terms/language"}

DWC_HEADER = """\
# Glossary of Darwin Core terms, with guidance for paleo data
#
# Terms are grouped by class, in the same order as the Darwin Core Quick Reference Guide
# (https://dwc.tdwg.org/terms/).
#
# scripts/precommit.py rebuilds this file from the TDWG term list. It overwrites every
# field except these three, which are written by hand:
#
#   paleoStatus    a term from _data/vocabularies/paleo-status.yml. Never blank; new terms
#                  from TDWG start as "not yet reviewed"
#   paleoUsage     how to interpret the term for paleo data (Markdown). Terms with this
#                  text are tagged "paleo-specific guidance" on the site. Required if
#                  paleoStatus is "use another term"; otherwise optional
#   paleoExamples  a list of example values for paleo data (Markdown)
#
# Terms that have a paleoStatus field appear in the implementation guide on
# how-to-guides/use-darwin-core. To add another term to the guide, such as a dwciri term,
# add the three fields to it. To leave a class and all of its terms out of the guide, set
# paleoStatus on the class itself to "not applicable".
# Comments added below this line are lost when the file is rebuilt.

"""


def add_dwc_terms(session):
    """Updates the glossary with terms from Darwin Core

    Definitions, comments, examples, classes, and the order of terms come from TDWG.
    The fields in PALEO_FIELDS are written by hand, so they carry over from the
    existing file.
    """

    def assign_namespace(val):
        for pattern, namespace in (
            ("/dwc/terms", "dwc"),
            ("/dwc/iri", "dwciri"),
            ("dublincore", "dc"),
            ("/chrono/terms", "chrono"),
            ("/chrono/iri", "chronoiri"),
            ("/eco/terms", "eco"),
            ("/eco/iri", "ecoiri"),
            ("rs.tdwg.org/ac", "ac"),
        ):
            if pattern in val:
                return namespace
        print(f" Skipped term with unknown namespace: {val}")
        return ""

    def fetch(path):
        resp = session.get(
            f"https://raw.githubusercontent.com/tdwg/dwc/refs/heads/master/{path}"
        )
        resp.raise_for_status()
        return resp.text

    source = "Darwin Core"
    df = pd.read_csv(
        io.StringIO(fetch("vocabulary/term_versions.csv")),
        dtype=str,
        keep_default_na=False,
    )

    # Restrict to recommended terms
    df = df[df["status"] == "recommended"].copy()
    df["namespace"] = df["iri"].apply(assign_namespace)
    df["organized_in"] = df["organized_in"].str.rstrip("/").str.split("/").str[-1]

    # Follow the order of the Darwin Core Quick Reference Guide, which lists each class
    # followed by its properties. Properties listed before the first class apply to the
    # record as a whole. The guide ends with classes that have no properties, followed by
    # leftovers, so use the class from the term list there instead.
    rows = {row["term_iri"]: row for _, row in df.iterrows()}
    has_properties = {"Record-level", *df["organized_in"]}
    classes = {}
    order = {}
    current = "Record-level"
    for i, iri in enumerate(fetch("build/qrg-template/qrg-list.csv").split()[1:]):
        row = rows.get(iri)
        if row is None or row["namespace"].endswith("iri"):
            continue
        if row["rdf_type"].endswith("Class"):
            current = row["term_localName"]
        elif current not in has_properties:
            continue
        classes[iri] = current
        order[iri] = i

    # Add terms that the guide does not place
    literals = {}
    for iri, row in rows.items():
        if row["namespace"].endswith("iri"):
            continue
        if iri not in classes:
            if row["rdf_type"].endswith("Class"):
                classes[iri] = row["term_localName"]
            elif row["organized_in"] in ("", "terms", "1.1"):
                classes[iri] = "Record-level"
            else:
                classes[iri] = row["organized_in"]
            order[iri] = len(rows)
        literals[(row["namespace"], row["term_localName"])] = iri

    # Put each term that takes an IRI after the literal term of the same name, if any
    for iri, row in rows.items():
        if row["namespace"].endswith("iri"):
            key = (row["namespace"].removesuffix("iri"), row["term_localName"])
            twin = literals.get(key)
            classes[iri] = classes[twin] if twin else "UseWithIRI"
            order[iri] = order[twin] + 0.5 if twin else len(rows) + 1

    # Leave out the Humboldt Extension (eco), which covers ecological surveys
    df = df[~df["namespace"].isin(["", "eco", "ecoiri"])]

    # Read the hand-written fields from the existing file. Match on URL because Dublin
    # Core has two versions of some terms, such as language.
    path = BASEPATH / "_data" / "glossaries" / "dwc.yml"
    with open(path, encoding="utf-8") as f:
        existing = {t["url"]: t for t in yaml.safe_load(f) or []}

    dwc_terms = []
    positions = {}
    for _, row in df.iterrows():
        term = row["term_localName"]
        namespace = row["namespace"]
        entry = {
            "term": term,
            "definition": row["definition"],
            "namespace": namespace,
            "source": source,
            # Terms from outside the dwc namespace link to their own IRI
            "url": (
                f"https://dwc.tdwg.org/terms/#dwc:{term}"
                if namespace == "dwc"
                else row["term_iri"]
            ),
            "class": classes[row["term_iri"]],
            "comments": row["comments"],
            "examples": row["examples"],
        }
        old = existing.pop(entry["url"], {})
        for key, default in PALEO_FIELDS.items():
            if key in old:
                # Copy so that YAML writes shared lists in full, not as aliases
                entry[key] = copy.copy(old[key] or default)
            elif namespace in GUIDE_NAMESPACES and entry["url"] not in GUIDE_EXCLUDED:
                entry[key] = copy.copy(default)
        dwc_terms.append(entry)
        positions[entry["url"]] = order[row["term_iri"]]

    # Keep terms that TDWG no longer recommends if they have paleo guidance
    for old in existing.values():
        if any(old.get(k) and old[k] != v for k, v in PALEO_FIELDS.items()):
            name = f"{old['namespace']}:{old['term']}"
            print(f" {name} is no longer recommended by TDWG. Please review")
            old["retired"] = True
            dwc_terms.append(old)

    # Sort by class, then by position within the class. Retired terms go last.
    last = len(rows) + 2
    class_positions = {}
    for entry in dwc_terms:
        position = positions.get(entry["url"], last)
        name = entry.get("class", "")
        class_positions[name] = min(position, class_positions.get(name, last))
    dwc_terms.sort(
        key=lambda t: (
            class_positions[t.get("class", "")],
            t.get("class", ""),
            positions.get(t["url"], last),
            t["term"].lower(),
        )
    )

    with open(path, "w", encoding="utf-8") as f:
        f.write(DWC_HEADER)
        yaml.safe_dump(dwc_terms, f, allow_unicode=True, sort_keys=False)

    for key in [k for k, t in GLOSSARY.items() if t.get("source") == source]:
        del GLOSSARY[key]
    GLOSSARY.update({f"{t['namespace']}:{t['term'].lower()}": t for t in dwc_terms})
    return GLOSSARY


def autodate(path, last_modified_at=None):
    """Assign last_modified_at based on file content"""

    if last_modified_at is None:
        last_modified_at = datetime.now().strftime("%Y-%m-%d")

    with open(path, encoding="utf-8") as f:
        content = f.read()
        # Simplistic check for front matter
        if not content.startswith("---"):
            return {}
        _, fm, content = content.split("---", 2)
    fm = yaml.safe_load(fm)

    # Normalize content so that minor formatting changes do not update the mod date
    norm_content = re.sub(r"\s", "", content).lower()

    hash_new = hashlib.md5()
    hash_new.update(norm_content.encode("utf-8"))
    hash_new = hash_new.hexdigest()

    hash_old = fm.pop("hash", None)
    if hash_new != hash_old:
        if hash_old:
            fm["last_modified_at"] = last_modified_at
        else:
            fm.setdefault("last_modified_at", last_modified_at)
        fm["hash"] = hash_new
        with open(path, "w", encoding="utf-8") as f:
            f.write(write_fm(fm) + content)

    return fm
