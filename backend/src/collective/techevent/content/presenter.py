from collective.techevent import _
from datetime import datetime
from plone import api
from plone.autoform import directives
from plone.dexterity.content import Container
from plone.schema.email import Email
from typing import Any
from zope import schema
from zope.interface import implementer
from zope.interface import Interface


PERMISSION = "cmf.ModifyPortalContent"


ACTIVITIES_TO_LABELS = {
    "Keynote": "keynote-speaker",
    "Talk": "speaker",
    "Training": "instructor",
}


class IPresenter(Interface):
    """A Presenter in the event."""

    title = schema.TextLine(title=_("label_name", default="Name"), required=True)

    description = schema.Text(
        title=_("label_biography", default="Short Biography"),
        description=_(
            "help_description", default="Used in item listings and search results."
        ),
        required=False,
        missing_value="",
    )
    directives.order_before(description="*")
    directives.order_before(title="*")

    email = Email(
        title=_("Email address"),
        description=_("Presenteral e-mail address"),
    )

    categories = schema.List(
        title=_("Categories"),
        value_type=schema.Choice(
            vocabulary="collective.techevent.vocabularies.presenter_labels",
        ),
        default=[],
        required=False,
    )
    directives.read_permission(email=PERMISSION)
    directives.write_permission(categories=PERMISSION, email=PERMISSION)


@implementer(IPresenter)
class Presenter(Container):
    """Convenience subclass for ``Presenter`` portal type."""

    @property
    def activities(self) -> list[Any]:
        """Return a list of activities connected to this presenter.

        :returns: List of activities connected to this presenter, sorted by
        start date descending (latest first).
        """
        activities = [
            rel.from_object
            for rel in api.relation.get(
                target=self, unrestricted=True, relationship="presenters"
            )
        ]
        # Only show approved activities
        approved = [
            activity
            for activity in activities
            if api.content.get_state(activity, default="_") == "published"
        ]
        # Sort by start date descending (latest first), activities without a
        # start date fall to the end
        return sorted(
            approved,
            # (has_start, start): never compares a datetime with None
            key=lambda a: (
                getattr(a, "start", None) is not None,
                getattr(a, "start", None) or datetime.min,
            ),
            reverse=True,
        )

    @property
    def labels(self) -> list[dict]:
        """Return a list of labels to be applied to this presenter.

        :returns: List of labels.
        """
        labels = set()
        categories = self.categories
        activities = self.activities
        for category in categories:
            labels.add(category)
        for activity in activities:
            portal_type = activity.portal_type
            if portal_type in ACTIVITIES_TO_LABELS:
                labels.add(ACTIVITIES_TO_LABELS[portal_type])

        return list(labels)
