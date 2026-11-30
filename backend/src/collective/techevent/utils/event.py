from Acquisition import aq_parent
from collective.techevent.content.sponsors.sponsor_level import SponsorLevel
from collective.techevent.content.sponsors.sponsors_db import SponsorsDB
from collective.techevent.interfaces import IEventRoot
from plone import api
from plone.app.layout.navigation.interfaces import INavigationRoot
from plone.dexterity.content import DexterityContent


def find_event_root(context: DexterityContent) -> DexterityContent | None:
    """Find nearest event root.

    Walks up from ``context``. When it reaches the navigation root without
    finding one (e.g. Volto asks for a vocabulary from the site root), it
    falls back to the first Tech Event in the current site. Only real
    ``Tech Event`` items count: plain Events wrongly indexed with IEventRoot
    are ignored.

    :param context: Object to start the search from.
    :returns: The nearest object providing IEventRoot, or None.
    """
    if IEventRoot.providedBy(context):
        return context
    if INavigationRoot.providedBy(context):
        results = api.content.find(
            context=api.portal.get(),
            object_provides=IEventRoot.__identifier__,
            portal_type="Tech Event",
        )
        return results[0].getObject() if results else None
    parent = aq_parent(context)
    if parent is None or parent is context:
        return None
    return find_event_root(parent)


def find_sponsors_db(context: DexterityContent) -> SponsorsDB | None:
    """Find nearest sponsors db.

    :param context: Object to start the search from.
    :returns: The SponsorsDB inside the nearest event root, or None.
    """
    event_root = find_event_root(context)
    if event_root is None:
        return None
    brains = api.content.find(event_root, portal_type="SponsorsDB")
    if brains:
        sponsors_db = next(iter(brains)).getObject()
        return sponsors_db
    return None


def sponsor_levels(context: DexterityContent) -> list[tuple[SponsorLevel, dict]]:
    """Return the sponsor levels with their image scales.

    :param context: Object used to locate the SponsorsDB.
    :returns: List of (SponsorLevel, image scales) tuples.
    """
    items = []

    if sponsors_db := find_sponsors_db(context):
        brains = api.content.find(
            sponsors_db, portal_type="SponsorLevel", sort_on="getObjPositionInParent"
        )
        for brain in brains:
            level = brain.getObject()
            level_images = brain.image_scales
            items.append((level, level_images))
    return items


def get_sponsorship_benefits(context: DexterityContent) -> list[dict[str, str]]:
    """Return a list of sponsorship benefits."""
    benefits = []
    if sponsors_db := find_sponsors_db(context):
        benefits = sponsors_db.benefits
    return benefits
